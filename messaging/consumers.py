import json
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.contrib.auth.models import AnonymousUser
from django.utils import timezone
from django.db import IntegrityError
from .models import Chat, Message


def chat_group_name(user_a_id: int, user_b_id: int) -> str:
    a, b = sorted([user_a_id, user_b_id])
    return f"chat.{a}.{b}"


class ChatConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        user = self.scope.get("user")
        other_id = int(self.scope["url_route"]["kwargs"]["user_id"])  # target user id
        if not user or isinstance(user, AnonymousUser) or not user.is_authenticated:
            await self.close()
            return
        self.user_id = user.id
        self.other_id = other_id
        self.group = chat_group_name(self.user_id, self.other_id)
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        if hasattr(self, "group"):
            await self.channel_layer.group_discard(self.group, self.channel_name)

    async def receive_json(self, content, **kwargs):
        typ = content.get("type")
        if typ == "send_message":
            text = (content.get("text") or "").strip()
            if not text:
                return
            # Enforce limits: 50 messages/day, max 10 partners
            from django.contrib.auth import get_user_model
            User = get_user_model()
            try:
                other = await User.objects.aget(id=self.other_id)
            except User.DoesNotExist:
                return
            today = timezone.now().date()
            sent_today = await Message.objects.filter(
                sender_id=self.user_id, created_at__date=today
            ).acount()
            if sent_today >= 50:
                await self.send_json({"event": "error", "detail": "Daily message limit reached"})
                return
            # Active chat partners limit
            partner_ids = set()
            async for c in Chat.objects.filter(models.Q(user_a_id=self.user_id) | models.Q(user_b_id=self.user_id)).aiterator():
                partner_ids.add(c.user_a_id if c.user_b_id == self.user_id else c.user_b_id)
            if self.other_id not in partner_ids and len(partner_ids) >= 10:
                await self.send_json({"event": "error", "detail": "Max chat partners reached"})
                return
            # Create or get chat
            a, b = sorted([self.user_id, self.other_id])
            chat, _ = await Chat.objects.aget_or_create(user_a_id=a, user_b_id=b)
            # delete expired messages >48h
            await Message.objects.filter(chat=chat, created_at__lt=timezone.now() - timezone.timedelta(hours=48)).adelete()
            msg = await Message.objects.acreate(chat=chat, sender_id=self.user_id, text=text)
            payload = {"event": "new_message", "chat": chat.id, "sender": self.user_id, "text": msg.text, "created_at": msg.created_at.isoformat()}
            await self.channel_layer.group_send(self.group, {"type": "broadcast", "payload": payload})
        elif typ == "typing":
            await self.channel_layer.group_send(self.group, {"type": "broadcast", "payload": {"event": "typing", "user": self.user_id}})
        elif typ == "seen":
            await self.channel_layer.group_send(self.group, {"type": "broadcast", "payload": {"event": "seen", "user": self.user_id}})

    async def broadcast(self, event):
        await self.send_json(event["payload"])