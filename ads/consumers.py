from channels.generic.websocket import AsyncJsonWebsocketConsumer


class AdsConsumer(AsyncJsonWebsocketConsumer):
    group = "ads"

    async def connect(self):
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group, self.channel_name)

    async def new_ad(self, event):
        await self.send_json({"event": "new_ad", "data": event.get("data")})