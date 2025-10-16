from channels.generic.websocket import AsyncJsonWebsocketConsumer


class XPConsumer(AsyncJsonWebsocketConsumer):
    group_name = 'xp'

    async def connect(self):
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def xp_update(self, event):
        await self.send_json({'type': 'xp_update', 'user_id': event['user_id'], 'xp': event['xp'], 'level': event['level']})


class LeaderboardConsumer(AsyncJsonWebsocketConsumer):
    group_name = 'leaderboard'

    async def connect(self):
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def leaderboard_update(self, event):
        # Client should refetch leaderboard via REST when this arrives
        await self.send_json({'type': 'leaderboard_update'})
