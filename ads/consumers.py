import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Ad, AdCache


class AdConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        
        if not self.user.is_authenticated:
            await self.close()
            return
        
        self.room_group_name = 'ads'
        
        # Join ads group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        # Leave ads group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type')
        
        if message_type == 'get_ads':
            ads = await self.get_user_ads()
            await self.send(text_data=json.dumps({
                'type': 'ads_data',
                'ads': ads
            }))
        
        elif message_type == 'record_impression':
            ad_id = data.get('ad_id')
            if ad_id:
                await self.record_ad_impression(ad_id)
        
        elif message_type == 'record_click':
            ad_id = data.get('ad_id')
            ip_address = data.get('ip_address')
            if ad_id and ip_address:
                success = await self.record_ad_click(ad_id, ip_address)
                await self.send(text_data=json.dumps({
                    'type': 'click_result',
                    'success': success,
                    'ad_id': ad_id
                }))
    
    async def new_ad(self, event):
        # Send new ad to all connected clients
        await self.send(text_data=json.dumps(event))
    
    async def ad_update(self, event):
        # Send ad updates
        await self.send(text_data=json.dumps(event))
    
    @database_sync_to_async
    def get_user_ads(self):
        # Get or create ad cache for user
        ad_cache, created = AdCache.objects.get_or_create(user=self.user)
        
        if created or ad_cache.is_expired():
            ad_cache.refresh_cache()
        
        return ad_cache.get_ads()
    
    @database_sync_to_async
    def record_ad_impression(self, ad_id):
        try:
            from .models import Ad, AdImpression
            ad = Ad.objects.get(id=ad_id, is_active=True)
            
            # Create impression record
            AdImpression.objects.create(ad=ad, user=self.user)
            return True
        except Ad.DoesNotExist:
            return False
    
    @database_sync_to_async
    def record_ad_click(self, ad_id, ip_address):
        try:
            from .models import Ad, AdClick
            ad = Ad.objects.get(id=ad_id, is_active=True)
            
            # Create click record (will check 12-hour limit)
            AdClick.objects.create(
                ad=ad,
                user=self.user,
                ip_address=ip_address
            )
            return True
        except (Ad.DoesNotExist, ValueError):
            return False