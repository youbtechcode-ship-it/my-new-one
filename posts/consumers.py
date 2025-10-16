import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Post

User = get_user_model()


class FeedConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        
        if not self.user.is_authenticated:
            await self.close()
            return
        
        self.room_group_name = 'feed'
        
        # Join feed group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        # Leave feed group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type')
        
        if message_type == 'get_feed':
            page = data.get('page', 1)
            posts = await self.get_feed_posts(page)
            await self.send(text_data=json.dumps({
                'type': 'feed_posts',
                'posts': posts,
                'page': page
            }))
    
    async def new_post(self, event):
        # Send new post to all connected clients
        await self.send(text_data=json.dumps(event))
    
    async def post_update(self, event):
        # Send post updates (likes, comments, etc.)
        await self.send(text_data=json.dumps(event))
    
    @database_sync_to_async
    def get_feed_posts(self, page=1, page_size=20):
        from django.core.paginator import Paginator
        
        # Get all posts ordered by creation date
        posts = Post.objects.select_related('user', 'user__profile').prefetch_related('likes', 'comments')
        
        paginator = Paginator(posts, page_size)
        page_obj = paginator.get_page(page)
        
        posts_data = []
        for post in page_obj:
            post_data = {
                'id': post.id,
                'text': post.text,
                'image': post.image.url if post.image else None,
                'likes_count': post.likes_count,
                'comments_count': post.comments_count,
                'shares_count': post.shares_count,
                'created_at': post.created_at.isoformat(),
                'user': {
                    'id': post.user.id,
                    'username': post.user.username,
                    'avatar': post.user.profile.avatar.url if post.user.profile.avatar else None,
                    'level': post.user.level
                },
                'is_liked': post.likes.filter(user=self.user).exists(),
                'recent_comments': [
                    {
                        'id': comment.id,
                        'text': comment.text,
                        'created_at': comment.created_at.isoformat(),
                        'user': {
                            'id': comment.user.id,
                            'username': comment.user.username,
                            'avatar': comment.user.profile.avatar.url if comment.user.profile.avatar else None
                        }
                    }
                    for comment in post.comments.all()[:3]
                ]
            }
            posts_data.append(post_data)
        
        return posts_data


class XPConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        
        if not self.user.is_authenticated:
            await self.close()
            return
        
        # Join user's XP group and leaderboard group
        self.xp_group_name = f'xp_{self.user.id}'
        self.leaderboard_group_name = 'leaderboard'
        
        await self.channel_layer.group_add(
            self.xp_group_name,
            self.channel_name
        )
        
        await self.channel_layer.group_add(
            self.leaderboard_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Send current XP data
        xp_data = await self.get_user_xp_data()
        await self.send(text_data=json.dumps({
            'type': 'xp_data',
            **xp_data
        }))
    
    async def disconnect(self, close_code):
        # Leave groups
        await self.channel_layer.group_discard(
            self.xp_group_name,
            self.channel_name
        )
        
        await self.channel_layer.group_discard(
            self.leaderboard_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type')
        
        if message_type == 'get_leaderboard':
            leaderboard = await self.get_leaderboard()
            await self.send(text_data=json.dumps({
                'type': 'leaderboard_data',
                'leaderboard': leaderboard
            }))
        
        elif message_type == 'get_weekly_xp':
            weekly_data = await self.get_weekly_xp()
            await self.send(text_data=json.dumps({
                'type': 'weekly_xp_data',
                'weekly_xp': weekly_data
            }))
    
    async def xp_update(self, event):
        # Send XP update to user
        await self.send(text_data=json.dumps(event))
    
    async def leaderboard_update(self, event):
        # Send leaderboard update to all users
        await self.send(text_data=json.dumps(event))
    
    @database_sync_to_async
    def get_user_xp_data(self):
        return {
            'xp': self.user.xp,
            'level': self.user.level,
            'next_level_xp': ((self.user.level + 1) ** 2) * 50,
            'current_level_xp': (self.user.level ** 2) * 50,
            'progress': ((self.user.xp - (self.user.level ** 2) * 50) / 
                        (((self.user.level + 1) ** 2) * 50 - (self.user.level ** 2) * 50)) * 100
        }
    
    @database_sync_to_async
    def get_leaderboard(self):
        from accounts.xp_system import get_leaderboard
        return get_leaderboard()
    
    @database_sync_to_async
    def get_weekly_xp(self):
        from accounts.xp_system import get_weekly_xp_data
        return get_weekly_xp_data(self.user)