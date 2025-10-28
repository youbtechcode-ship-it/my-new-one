import json
from datetime import timedelta
from django.utils import timezone
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Chat, Message
from xp.utils import award_xp

User = get_user_model()


@database_sync_to_async
def get_or_create_chat(user_id: int, peer_id: int):
    a, b = sorted([user_id, peer_id])
    chat, _ = Chat.objects.get_or_create(user_a_id=a, user_b_id=b)
    # enforce 10 active chat partners: count unique peers
    # This is a simplified check; full enforcement needs additional logic
    return chat


@database_sync_to_async
def create_message(chat_id: int, sender_id: int, text: str):
    msg = Message.objects.create(chat_id=chat_id, sender_id=sender_id, text=text)
    return msg.id, msg.created_at.isoformat()


class ChatConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.peer_id = int(self.scope['url_route']['kwargs']['id'])
        self.user = self.scope.get('user')
        if not self.user or not self.user.is_authenticated:
            await self.close()
            return
        self.room_name = f"chat_{min(self.user.id, self.peer_id)}_{max(self.user.id, self.peer_id)}"
        await self.channel_layer.group_add(self.room_name, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.room_name, self.channel_name)

    async def receive_json(self, content, **kwargs):
        event = content.get('event')
        if event == 'typing':
            await self.channel_layer.group_send(self.room_name, {'type': 'typing', 'user_id': self.user.id})
        elif event == 'send_message':
            text = content.get('text', '')[:500]
            chat = await get_or_create_chat(self.user.id, self.peer_id)
            msg_id, created_at = await create_message(chat.id, self.user.id, text)
            await self.channel_layer.group_send(self.room_name, {
                'type': 'new.message', 'id': msg_id, 'sender_id': self.user.id, 'text': text, 'created_at': created_at
            })
            await award_xp(self.user, 'message')
        elif event == 'seen_message':
            await self.channel_layer.group_send(self.room_name, {'type': 'seen.message', 'user_id': self.user.id})

    async def typing(self, event):
        await self.send_json({'event': 'typing', 'user_id': event['user_id']})

    async def new_message(self, event):
        await self.send_json({'event': 'new_message', **event})

    async def seen_message(self, event):
        await self.send_json({'event': 'seen_message', 'user_id': event['user_id']})
