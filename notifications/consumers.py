"""
WebSocket consumers for notifications
"""

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Notification

User = get_user_model()


class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user_id = self.scope['user'].id
        self.room_group_name = f'notifications_{self.user_id}'
        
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
    
    # Receive message from WebSocket
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message_type = text_data_json.get('type')
        
        if message_type == 'mark_read':
            await self.handle_mark_read(text_data_json)
        elif message_type == 'mark_all_read':
            await self.handle_mark_all_read(text_data_json)
        elif message_type == 'get_notifications':
            await self.handle_get_notifications(text_data_json)
    
    async def handle_mark_read(self, data):
        """Handle marking a notification as read"""
        notification_id = data.get('notification_id')
        if notification_id:
            await self.mark_notification_read(notification_id)
    
    async def handle_mark_all_read(self, data):
        """Handle marking all notifications as read"""
        await self.mark_all_notifications_read()
    
    async def handle_get_notifications(self, data):
        """Handle getting user notifications"""
        page = data.get('page', 1)
        limit = data.get('limit', 20)
        
        notifications = await self.get_user_notifications(page, limit)
        await self.send(text_data=json.dumps({
            'type': 'notifications_list',
            'notifications': notifications
        }))
    
    # Receive message from room group
    async def notification_broadcast(self, event):
        """Broadcast notification to user"""
        await self.send(text_data=json.dumps({
            'type': 'new_notification',
            'notification': event['notification']
        }))
    
    @database_sync_to_async
    def mark_notification_read(self, notification_id):
        """Mark a specific notification as read"""
        try:
            notification = Notification.objects.get(
                id=notification_id,
                user_id=self.user_id
            )
            notification.mark_as_read()
        except Notification.DoesNotExist:
            pass
    
    @database_sync_to_async
    def mark_all_notifications_read(self):
        """Mark all user notifications as read"""
        Notification.objects.filter(
            user_id=self.user_id,
            is_read=False
        ).update(is_read=True)
    
    @database_sync_to_async
    def get_user_notifications(self, page, limit):
        """Get user notifications with pagination"""
        offset = (page - 1) * limit
        notifications = Notification.objects.filter(
            user_id=self.user_id
        ).order_by('-created_at')[offset:offset + limit]
        
        return [self.serialize_notification(notification) for notification in notifications]
    
    def serialize_notification(self, notification):
        """Serialize notification for JSON response"""
        return {
            'id': notification.id,
            'type': notification.notification_type,
            'title': notification.title,
            'message': notification.message,
            'is_read': notification.is_read,
            'from_user': {
                'id': notification.from_user.id,
                'username': notification.from_user.username,
                'avatar': notification.from_user.profile.avatar.url if notification.from_user.profile.avatar else None,
            } if notification.from_user else None,
            'post_id': notification.post.id if notification.post else None,
            'comment_id': notification.comment.id if notification.comment else None,
            'created_at': notification.created_at.isoformat(),
        }