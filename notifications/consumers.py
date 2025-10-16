import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Notification


class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        
        if not self.user.is_authenticated:
            await self.close()
            return
        
        self.room_group_name = f'notifications_{self.user.id}'
        
        # Join notification group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Send unread count on connect
        unread_count = await self.get_unread_count()
        await self.send(text_data=json.dumps({
            'type': 'unread_count',
            'count': unread_count
        }))
    
    async def disconnect(self, close_code):
        # Leave notification group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type')
        
        if message_type == 'mark_as_read':
            notification_id = data.get('notification_id')
            if notification_id:
                await self.mark_notification_as_read(notification_id)
        
        elif message_type == 'mark_all_as_read':
            await self.mark_all_notifications_as_read()
        
        elif message_type == 'get_notifications':
            notifications = await self.get_notifications()
            await self.send(text_data=json.dumps({
                'type': 'notifications_list',
                'notifications': notifications
            }))
    
    async def new_notification(self, event):
        # Send notification to WebSocket
        await self.send(text_data=json.dumps(event))
        
        # Send updated unread count
        unread_count = await self.get_unread_count()
        await self.send(text_data=json.dumps({
            'type': 'unread_count',
            'count': unread_count
        }))
    
    @database_sync_to_async
    def get_unread_count(self):
        return Notification.get_unread_count(self.user)
    
    @database_sync_to_async
    def mark_notification_as_read(self, notification_id):
        try:
            notification = Notification.objects.get(id=notification_id, user=self.user)
            notification.mark_as_read()
            return True
        except Notification.DoesNotExist:
            return False
    
    @database_sync_to_async
    def mark_all_notifications_as_read(self):
        Notification.mark_all_as_read(self.user)
        return True
    
    @database_sync_to_async
    def get_notifications(self):
        notifications = Notification.objects.filter(user=self.user)[:20]
        
        notification_list = []
        for notif in notifications:
            notification_data = {
                'id': notif.id,
                'type': notif.type,
                'message': notif.message,
                'is_read': notif.is_read,
                'created_at': notif.created_at.isoformat(),
                'related_user': {
                    'id': notif.related_user.id,
                    'username': notif.related_user.username,
                    'avatar': notif.related_user.profile.avatar.url if notif.related_user and notif.related_user.profile.avatar else None
                } if notif.related_user else None,
                'related_post': {
                    'id': notif.related_post.id,
                    'text': notif.related_post.text[:50] + '...' if len(notif.related_post.text) > 50 else notif.related_post.text
                } if notif.related_post else None
            }
            notification_list.append(notification_data)
        
        return notification_list