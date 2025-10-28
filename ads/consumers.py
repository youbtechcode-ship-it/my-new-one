from channels.generic.websocket import AsyncJsonWebsocketConsumer


class AdsConsumer(AsyncJsonWebsocketConsumer):
    group_name = 'ads'

    async def connect(self):
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def new_ad(self, event):
        await self.send_json({'type': 'new_ad', 'id': event.get('id')})
