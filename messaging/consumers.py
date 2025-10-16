import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Conversation, Message, TypingIndicator

User = get_user_model()


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        self.other_user_id = self.scope['url_route']['kwargs']['user_id']
        
        if not self.user.is_authenticated:
            await self.close()
            return
        
        # Create conversation room name
        user_ids = sorted([self.user.id, self.other_user_id])
        self.room_name = f"chat_{user_ids[0]}_{user_ids[1]}"
        self.room_group_name = f"chat_{self.room_name}"
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Get or create conversation
        self.conversation = await self.get_or_create_conversation()
    
    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        
        # Clear typing indicator
        if hasattr(self, 'conversation'):
            await self.set_typing_indicator(False)
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type')
        
        if message_type == 'send_message':
            message_text = data.get('message', '').strip()
            if message_text:
                # Save message to database
                message = await self.save_message(message_text)
                
                # Send message to room group
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'chat_message',
                        'message': message_text,
                        'sender_id': self.user.id,
                        'sender_username': self.user.username,
                        'message_id': message.id,
                        'created_at': message.created_at.isoformat()
                    }
                )
        
        elif message_type == 'typing':
            is_typing = data.get('is_typing', False)
            await self.set_typing_indicator(is_typing)
            
            # Send typing indicator to room group
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'typing_indicator',
                    'user_id': self.user.id,
                    'username': self.user.username,
                    'is_typing': is_typing
                }
            )
        
        elif message_type == 'mark_as_read':
            message_id = data.get('message_id')
            if message_id:
                await self.mark_message_as_read(message_id)
    
    async def chat_message(self, event):
        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'message',
            'message': event['message'],
            'sender_id': event['sender_id'],
            'sender_username': event['sender_username'],
            'message_id': event['message_id'],
            'created_at': event['created_at']
        }))
    
    async def typing_indicator(self, event):
        # Don't send typing indicator to the sender
        if event['user_id'] != self.user.id:
            await self.send(text_data=json.dumps({
                'type': 'typing',
                'user_id': event['user_id'],
                'username': event['username'],
                'is_typing': event['is_typing']
            }))
    
    @database_sync_to_async
    def get_or_create_conversation(self):
        try:
            other_user = User.objects.get(id=self.other_user_id)
        except User.DoesNotExist:
            return None
        
        # Find existing conversation between these users
        conversation = Conversation.objects.filter(
            participants=self.user
        ).filter(
            participants=other_user
        ).first()
        
        if not conversation:
            # Create new conversation
            conversation = Conversation.objects.create()
            conversation.participants.add(self.user, other_user)
        
        return conversation
    
    @database_sync_to_async
    def save_message(self, message_text):
        if not self.conversation:
            return None
        
        message = Message.objects.create(
            conversation=self.conversation,
            sender=self.user,
            text=message_text
        )
        return message
    
    @database_sync_to_async
    def set_typing_indicator(self, is_typing):
        if not self.conversation:
            return
        
        typing_indicator, created = TypingIndicator.objects.get_or_create(
            conversation=self.conversation,
            user=self.user,
            defaults={'is_typing': is_typing}
        )
        
        if not created:
            typing_indicator.is_typing = is_typing
            typing_indicator.save()
    
    @database_sync_to_async
    def mark_message_as_read(self, message_id):
        try:
            message = Message.objects.get(id=message_id, conversation=self.conversation)
            message.mark_as_read(self.user)
        except Message.DoesNotExist:
            pass