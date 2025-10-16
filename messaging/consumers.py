"""
WebSocket consumers for messaging
"""

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Chat, Message, TypingIndicator
from notifications.models import Notification

User = get_user_model()


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user_id = self.scope['url_route']['kwargs']['user_id']
        self.chat_id = None
        
        # Get or create chat between current user and target user
        self.chat_id = await self.get_or_create_chat(self.user_id)
        
        if self.chat_id:
            self.room_group_name = f'chat_{self.chat_id}'
            
            # Join room group
            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )
            
            await self.accept()
        else:
            await self.close()
    
    async def disconnect(self, close_code):
        if self.chat_id:
            # Leave room group
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
    
    # Receive message from WebSocket
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message_type = text_data_json.get('type')
        
        if message_type == 'send_message':
            await self.handle_send_message(text_data_json)
        elif message_type == 'typing':
            await self.handle_typing(text_data_json)
        elif message_type == 'stop_typing':
            await self.handle_stop_typing(text_data_json)
        elif message_type == 'mark_read':
            await self.handle_mark_read(text_data_json)
    
    async def handle_send_message(self, data):
        """Handle sending a new message"""
        text = data.get('text')
        sender_id = data.get('sender_id')
        
        if text and sender_id and self.chat_id:
            message = await self.create_message(text, sender_id)
            if message:
                # Send to room group
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'message_broadcast',
                        'message': await self.serialize_message(message)
                    }
                )
    
    async def handle_typing(self, data):
        """Handle typing indicator"""
        user_id = data.get('user_id')
        if user_id and self.chat_id:
            await self.set_typing(user_id, True)
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'typing_broadcast',
                    'user_id': user_id,
                    'is_typing': True
                }
            )
    
    async def handle_stop_typing(self, data):
        """Handle stop typing indicator"""
        user_id = data.get('user_id')
        if user_id and self.chat_id:
            await self.set_typing(user_id, False)
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'typing_broadcast',
                    'user_id': user_id,
                    'is_typing': False
                }
            )
    
    async def handle_mark_read(self, data):
        """Handle marking messages as read"""
        user_id = data.get('user_id')
        message_ids = data.get('message_ids', [])
        
        if user_id and message_ids:
            await self.mark_messages_read(user_id, message_ids)
    
    # Receive message from room group
    async def message_broadcast(self, event):
        """Broadcast message to all connected clients"""
        await self.send(text_data=json.dumps({
            'type': 'new_message',
            'message': event['message']
        }))
    
    async def typing_broadcast(self, event):
        """Broadcast typing indicator"""
        await self.send(text_data=json.dumps({
            'type': 'typing',
            'user_id': event['user_id'],
            'is_typing': event['is_typing']
        }))
    
    @database_sync_to_async
    def get_or_create_chat(self, user_id):
        """Get or create chat between current user and target user"""
        try:
            current_user = User.objects.get(id=self.scope['user'].id)
            target_user = User.objects.get(id=user_id)
            
            # Check if chat already exists
            chat = Chat.objects.filter(
                participants=current_user
            ).filter(
                participants=target_user
            ).first()
            
            if not chat:
                # Create new chat
                chat = Chat.objects.create()
                chat.participants.add(current_user, target_user)
            
            return chat.id
        except User.DoesNotExist:
            return None
    
    @database_sync_to_async
    def create_message(self, text, sender_id):
        """Create a new message"""
        try:
            chat = Chat.objects.get(id=self.chat_id)
            sender = User.objects.get(id=sender_id)
            
            message = Message.objects.create(
                chat=chat,
                sender=sender,
                text=text
            )
            
            # Create notification for other participant
            other_participant = chat.get_other_participant(sender)
            if other_participant:
                Notification.create_message_notification(message)
            
            return message
        except (Chat.DoesNotExist, User.DoesNotExist):
            return None
    
    @database_sync_to_async
    def set_typing(self, user_id, is_typing):
        """Set typing indicator"""
        try:
            chat = Chat.objects.get(id=self.chat_id)
            user = User.objects.get(id=user_id)
            
            typing_indicator, created = TypingIndicator.objects.get_or_create(
                chat=chat,
                user=user,
                defaults={'is_typing': is_typing}
            )
            
            if not created:
                typing_indicator.is_typing = is_typing
                typing_indicator.save()
        except (Chat.DoesNotExist, User.DoesNotExist):
            pass
    
    @database_sync_to_async
    def mark_messages_read(self, user_id, message_ids):
        """Mark messages as read"""
        try:
            user = User.objects.get(id=user_id)
            messages = Message.objects.filter(
                id__in=message_ids,
                chat_id=self.chat_id
            ).exclude(sender=user)
            
            for message in messages:
                message.mark_as_read()
        except User.DoesNotExist:
            pass
    
    @database_sync_to_async
    def serialize_message(self, message):
        """Serialize message for JSON response"""
        return {
            'id': message.id,
            'sender': {
                'id': message.sender.id,
                'username': message.sender.username,
                'avatar': message.sender.profile.avatar.url if message.sender.profile.avatar else None,
            },
            'text': message.text,
            'is_read': message.is_read,
            'is_delivered': message.is_delivered,
            'created_at': message.created_at.isoformat(),
        }