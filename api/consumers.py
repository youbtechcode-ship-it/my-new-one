import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Post, Message, Notification, Ad
from .serializers import PostSerializer, MessageSerializer, NotificationSerializer, AdSerializer, UserSerializer

User = get_user_model()


class FeedConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for live feed updates"""
    
    async def connect(self):
        self.room_group_name = 'feed'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        pass
    
    async def new_post(self, event):
        """Send new post to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'new_post',
            'post': event['post']
        }))


class ChatConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for private chat"""
    
    async def connect(self):
        self.user_id = self.scope['url_route']['kwargs']['user_id']
        self.room_group_name = f'chat_{self.user_id}'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Receive message from WebSocket"""
        data = json.loads(text_data)
        message_type = data.get('type')
        
        if message_type == 'send_message':
            # Broadcast message to receiver
            receiver_id = data.get('receiver_id')
            await self.channel_layer.group_send(
                f'chat_{receiver_id}',
                {
                    'type': 'new_message',
                    'message': data.get('message')
                }
            )
        elif message_type == 'typing':
            # Broadcast typing indicator
            receiver_id = data.get('receiver_id')
            await self.channel_layer.group_send(
                f'chat_{receiver_id}',
                {
                    'type': 'typing_indicator',
                    'user_id': self.user_id,
                    'is_typing': data.get('is_typing', True)
                }
            )
        elif message_type == 'seen_message':
            # Mark message as seen
            message_id = data.get('message_id')
            await self.mark_message_seen(message_id)
    
    async def new_message(self, event):
        """Send new message to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'new_message',
            'message': event['message']
        }))
    
    async def typing_indicator(self, event):
        """Send typing indicator to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'typing',
            'user_id': event['user_id'],
            'is_typing': event['is_typing']
        }))
    
    @database_sync_to_async
    def mark_message_seen(self, message_id):
        """Mark message as seen in database"""
        try:
            message = Message.objects.get(id=message_id)
            message.is_seen = True
            message.save()
        except Message.DoesNotExist:
            pass


class NotificationConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for notifications"""
    
    async def connect(self):
        self.user_id = self.scope['user'].id if self.scope['user'].is_authenticated else None
        
        if not self.user_id:
            await self.close()
            return
        
        self.room_group_name = f'notifications_{self.user_id}'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
    
    async def new_notification(self, event):
        """Send new notification to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'new_notification',
            'notification': event['notification']
        }))


class XPConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for XP updates"""
    
    async def connect(self):
        self.user_id = self.scope['user'].id if self.scope['user'].is_authenticated else None
        
        if not self.user_id:
            await self.close()
            return
        
        self.room_group_name = f'xp_{self.user_id}'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
    
    async def xp_update(self, event):
        """Send XP update to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'xp_update',
            'xp': event['xp'],
            'level': event['level'],
            'xp_gained': event['xp_gained']
        }))


class AdConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for dynamic ads"""
    
    async def connect(self):
        self.room_group_name = 'ads'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def new_ad(self, event):
        """Send new ad to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'new_ad',
            'ad': event['ad']
        }))


class LeaderboardConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for leaderboard updates"""
    
    async def connect(self):
        self.room_group_name = 'leaderboard'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Send initial leaderboard
        leaderboard = await self.get_leaderboard()
        await self.send(text_data=json.dumps({
            'type': 'leaderboard',
            'users': leaderboard
        }))
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def leaderboard_update(self, event):
        """Send leaderboard update to WebSocket"""
        await self.send(text_data=json.dumps({
            'type': 'leaderboard_update',
            'users': event['users']
        }))
    
    @database_sync_to_async
    def get_leaderboard(self):
        """Get top 50 users by XP"""
        users = User.objects.order_by('-xp')[:50]
        return [UserSerializer(user).data for user in users]
