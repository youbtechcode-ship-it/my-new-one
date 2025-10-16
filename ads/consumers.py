"""
WebSocket consumers for ads
"""

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Ad, AdClick

class AdConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'ad_updates'
        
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
        
        if message_type == 'get_ads':
            await self.handle_get_ads(text_data_json)
        elif message_type == 'ad_impression':
            await self.handle_ad_impression(text_data_json)
        elif message_type == 'ad_click':
            await self.handle_ad_click(text_data_json)
    
    async def handle_get_ads(self, data):
        """Handle getting available ads"""
        ads = await self.get_active_ads()
        await self.send(text_data=json.dumps({
            'type': 'ads_list',
            'ads': ads
        }))
    
    async def handle_ad_impression(self, data):
        """Handle ad impression"""
        ad_id = data.get('ad_id')
        if ad_id:
            await self.record_impression(ad_id)
    
    async def handle_ad_click(self, data):
        """Handle ad click"""
        ad_id = data.get('ad_id')
        user_id = data.get('user_id')
        ip_address = data.get('ip_address')
        
        if ad_id and user_id and ip_address:
            result = await self.record_click(ad_id, user_id, ip_address)
            if result:
                await self.send(text_data=json.dumps({
                    'type': 'ad_clicked',
                    'ad_id': ad_id,
                    'success': True
                }))
            else:
                await self.send(text_data=json.dumps({
                    'type': 'ad_clicked',
                    'ad_id': ad_id,
                    'success': False,
                    'message': 'Click cooldown active'
                }))
    
    # Receive message from room group
    async def ad_update_broadcast(self, event):
        """Broadcast ad update"""
        await self.send(text_data=json.dumps({
            'type': 'ad_update',
            'ad': event['ad']
        }))
    
    @database_sync_to_async
    def get_active_ads(self):
        """Get all active ads"""
        ads = Ad.get_active_ads()
        return [self.serialize_ad(ad) for ad in ads]
    
    @database_sync_to_async
    def record_impression(self, ad_id):
        """Record ad impression"""
        try:
            ad = Ad.objects.get(id=ad_id)
            ad.record_impression()
        except Ad.DoesNotExist:
            pass
    
    @database_sync_to_async
    def record_click(self, ad_id, user_id, ip_address):
        """Record ad click"""
        try:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            
            ad = Ad.objects.get(id=ad_id)
            user = User.objects.get(id=user_id)
            
            return AdClick.record_click(user, ad, ip_address)
        except (Ad.DoesNotExist, User.DoesNotExist):
            return None
    
    def serialize_ad(self, ad):
        """Serialize ad for JSON response"""
        return {
            'id': ad.id,
            'title': ad.title,
            'caption': ad.caption,
            'image': ad.image.url if ad.image else None,
            'link': ad.link,
            'impressions': ad.impressions,
            'clicks': ad.clicks,
        }
    
    @classmethod
    async def broadcast_ad_update(cls, channel_layer, ad_data):
        """Broadcast ad update to all users"""
        await channel_layer.group_send(
            'ad_updates',
            {
                'type': 'ad_update_broadcast',
                'ad': ad_data
            }
        )