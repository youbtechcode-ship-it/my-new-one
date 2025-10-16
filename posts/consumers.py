"""
WebSocket consumers for posts and feed
"""

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Post, Like, Comment
from notifications.models import Notification

User = get_user_model()


class FeedConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'feed_updates'
        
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
        
        if message_type == 'new_post':
            await self.handle_new_post(text_data_json)
        elif message_type == 'like_post':
            await self.handle_like_post(text_data_json)
        elif message_type == 'unlike_post':
            await self.handle_unlike_post(text_data_json)
        elif message_type == 'comment_post':
            await self.handle_comment_post(text_data_json)
    
    async def handle_new_post(self, data):
        """Handle new post creation"""
        post_id = data.get('post_id')
        if post_id:
            post = await self.get_post(post_id)
            if post:
                # Send to room group
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'new_post_broadcast',
                        'post': await self.serialize_post(post)
                    }
                )
    
    async def handle_like_post(self, data):
        """Handle post like"""
        post_id = data.get('post_id')
        user_id = data.get('user_id')
        
        if post_id and user_id:
            result = await self.like_post(post_id, user_id)
            if result:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'like_update',
                        'post_id': post_id,
                        'likes_count': result['likes_count'],
                        'user_id': user_id
                    }
                )
    
    async def handle_unlike_post(self, data):
        """Handle post unlike"""
        post_id = data.get('post_id')
        user_id = data.get('user_id')
        
        if post_id and user_id:
            result = await self.unlike_post(post_id, user_id)
            if result:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'unlike_update',
                        'post_id': post_id,
                        'likes_count': result['likes_count'],
                        'user_id': user_id
                    }
                )
    
    async def handle_comment_post(self, data):
        """Handle post comment"""
        post_id = data.get('post_id')
        comment_data = data.get('comment')
        
        if post_id and comment_data:
            comment = await self.create_comment(post_id, comment_data)
            if comment:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'comment_update',
                        'post_id': post_id,
                        'comment': await self.serialize_comment(comment)
                    }
                )
    
    # Receive message from room group
    async def new_post_broadcast(self, event):
        """Broadcast new post to all connected clients"""
        await self.send(text_data=json.dumps({
            'type': 'new_post',
            'post': event['post']
        }))
    
    async def like_update(self, event):
        """Broadcast like update"""
        await self.send(text_data=json.dumps({
            'type': 'like_update',
            'post_id': event['post_id'],
            'likes_count': event['likes_count'],
            'user_id': event['user_id']
        }))
    
    async def unlike_update(self, event):
        """Broadcast unlike update"""
        await self.send(text_data=json.dumps({
            'type': 'unlike_update',
            'post_id': event['post_id'],
            'likes_count': event['likes_count'],
            'user_id': event['user_id']
        }))
    
    async def comment_update(self, event):
        """Broadcast comment update"""
        await self.send(text_data=json.dumps({
            'type': 'comment_update',
            'post_id': event['post_id'],
            'comment': event['comment']
        }))
    
    @database_sync_to_async
    def get_post(self, post_id):
        """Get post by ID"""
        try:
            return Post.objects.select_related('user', 'user__profile').get(id=post_id)
        except Post.DoesNotExist:
            return None
    
    @database_sync_to_async
    def like_post(self, post_id, user_id):
        """Like a post"""
        try:
            post = Post.objects.get(id=post_id)
            user = User.objects.get(id=user_id)
            
            if post.can_be_liked_by(user):
                leveled_up = post.like(user)
                return {
                    'likes_count': post.likes_count,
                    'leveled_up': leveled_up
                }
        except (Post.DoesNotExist, User.DoesNotExist):
            pass
        return None
    
    @database_sync_to_async
    def unlike_post(self, post_id, user_id):
        """Unlike a post"""
        try:
            post = Post.objects.get(id=post_id)
            user = User.objects.get(id=user_id)
            
            if post.unlike(user):
                return {'likes_count': post.likes_count}
        except (Post.DoesNotExist, User.DoesNotExist):
            pass
        return None
    
    @database_sync_to_async
    def create_comment(self, post_id, comment_data):
        """Create a comment on a post"""
        try:
            post = Post.objects.get(id=post_id)
            user = User.objects.get(id=comment_data['user_id'])
            
            comment = Comment.objects.create(
                post=post,
                user=user,
                text=comment_data['text']
            )
            return comment
        except (Post.DoesNotExist, User.DoesNotExist):
            pass
        return None
    
    @database_sync_to_async
    def serialize_post(self, post):
        """Serialize post for JSON response"""
        return {
            'id': post.id,
            'user': {
                'id': post.user.id,
                'username': post.user.username,
                'avatar': post.user.profile.avatar.url if post.user.profile.avatar else None,
            },
            'text': post.text,
            'image': post.image.url if post.image else None,
            'likes_count': post.likes_count,
            'comments_count': post.comments_count,
            'shares_count': post.shares_count,
            'created_at': post.created_at.isoformat(),
        }
    
    @database_sync_to_async
    def serialize_comment(self, comment):
        """Serialize comment for JSON response"""
        return {
            'id': comment.id,
            'user': {
                'id': comment.user.id,
                'username': comment.user.username,
                'avatar': comment.user.profile.avatar.url if comment.user.profile.avatar else None,
            },
            'text': comment.text,
            'created_at': comment.created_at.isoformat(),
        }