"""
WebSocket consumers for XP system and leaderboard
"""

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import XPLog, XPLeaderboard

User = get_user_model()


class XPConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user_id = self.scope['user'].id
        self.room_group_name = f'xp_{self.user_id}'
        self.leaderboard_group = 'leaderboard_updates'
        
        # Join user-specific XP room
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        # Join leaderboard room
        await self.channel_layer.group_add(
            self.leaderboard_group,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        # Leave room groups
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        await self.channel_layer.group_discard(
            self.leaderboard_group,
            self.channel_name
        )
    
    # Receive message from WebSocket
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message_type = text_data_json.get('type')
        
        if message_type == 'get_xp_history':
            await self.handle_get_xp_history(text_data_json)
        elif message_type == 'get_leaderboard':
            await self.handle_get_leaderboard(text_data_json)
        elif message_type == 'get_weekly_xp':
            await self.handle_get_weekly_xp(text_data_json)
    
    async def handle_get_xp_history(self, data):
        """Handle getting user XP history"""
        page = data.get('page', 1)
        limit = data.get('limit', 20)
        
        xp_logs = await self.get_user_xp_history(page, limit)
        await self.send(text_data=json.dumps({
            'type': 'xp_history',
            'logs': xp_logs
        }))
    
    async def handle_get_leaderboard(self, data):
        """Handle getting current leaderboard"""
        leaderboard = await self.get_current_leaderboard()
        await self.send(text_data=json.dumps({
            'type': 'leaderboard',
            'data': leaderboard
        }))
    
    async def handle_get_weekly_xp(self, data):
        """Handle getting weekly XP data"""
        weekly_data = await self.get_weekly_xp_data()
        await self.send(text_data=json.dumps({
            'type': 'weekly_xp',
            'data': weekly_data
        }))
    
    # Receive message from room group
    async def xp_update_broadcast(self, event):
        """Broadcast XP update to user"""
        await self.send(text_data=json.dumps({
            'type': 'xp_update',
            'xp_gained': event['xp_gained'],
            'new_total': event['new_total'],
            'new_level': event['new_level'],
            'leveled_up': event['leveled_up'],
            'action': event['action']
        }))
    
    async def leaderboard_update_broadcast(self, event):
        """Broadcast leaderboard update"""
        await self.send(text_data=json.dumps({
            'type': 'leaderboard_update',
            'leaderboard': event['leaderboard']
        }))
    
    @database_sync_to_async
    def get_user_xp_history(self, page, limit):
        """Get user XP history with pagination"""
        offset = (page - 1) * limit
        logs = XPLog.objects.filter(
            user_id=self.user_id
        ).order_by('-created_at')[offset:offset + limit]
        
        return [self.serialize_xp_log(log) for log in logs]
    
    @database_sync_to_async
    def get_current_leaderboard(self):
        """Get current week's leaderboard"""
        leaderboard = XPLeaderboard.get_current_leaderboard()
        return leaderboard.leaderboard_data
    
    @database_sync_to_async
    def get_weekly_xp_data(self):
        """Get user's weekly XP data"""
        try:
            user = User.objects.get(id=self.user_id)
            return user.profile.weekly_xp
        except User.DoesNotExist:
            return []
    
    def serialize_xp_log(self, log):
        """Serialize XP log for JSON response"""
        return {
            'id': log.id,
            'action': log.action,
            'xp_amount': log.xp_amount,
            'description': log.description,
            'created_at': log.created_at.isoformat(),
        }
    
    @classmethod
    async def broadcast_xp_update(cls, channel_layer, user_id, xp_gained, new_total, new_level, leveled_up, action):
        """Broadcast XP update to user"""
        await channel_layer.group_send(
            f'xp_{user_id}',
            {
                'type': 'xp_update_broadcast',
                'xp_gained': xp_gained,
                'new_total': new_total,
                'new_level': new_level,
                'leveled_up': leveled_up,
                'action': action
            }
        )
    
    @classmethod
    async def broadcast_leaderboard_update(cls, channel_layer, leaderboard_data):
        """Broadcast leaderboard update to all users"""
        await channel_layer.group_send(
            'leaderboard_updates',
            {
                'type': 'leaderboard_update_broadcast',
                'leaderboard': leaderboard_data
            }
        )