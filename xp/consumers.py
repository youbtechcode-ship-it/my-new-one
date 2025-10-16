from channels.generic.websocket import AsyncJsonWebsocketConsumer


class XPConsumer(AsyncJsonWebsocketConsumer):
    group = "xp"

    async def connect(self):
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group, self.channel_name)

    async def xp_update(self, event):
        await self.send_json({"event": "xp_update", "data": event.get("data")})


class LeaderboardConsumer(AsyncJsonWebsocketConsumer):
    group = "leaderboard"

    async def connect(self):
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group, self.channel_name)

    async def leaderboard_update(self, event):
        await self.send_json({"event": "leaderboard_update", "data": event.get("data")})