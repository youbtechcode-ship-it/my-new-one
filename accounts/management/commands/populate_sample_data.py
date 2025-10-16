from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.models import Profile, UserSettings, Analytics
from posts.models import Post, Like, Comment
from ads.models import Ad
from notifications.models import Notification
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Populate database with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample users...')
        
        # Create sample users
        sample_users = [
            {'username': 'alice', 'email': 'alice@example.com', 'password': 'password123'},
            {'username': 'bob', 'email': 'bob@example.com', 'password': 'password123'},
            {'username': 'charlie', 'email': 'charlie@example.com', 'password': 'password123'},
            {'username': 'diana', 'email': 'diana@example.com', 'password': 'password123'},
            {'username': 'eve', 'email': 'eve@example.com', 'password': 'password123'},
        ]
        
        users = []
        for user_data in sample_users:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                email=user_data['email'],
                defaults={'xp': random.randint(100, 5000)}
            )
            if created:
                user.set_password(user_data['password'])
                user.save()
                
                # Create profile
                Profile.objects.get_or_create(
                    user=user,
                    defaults={
                        'bio': f'Hello, I am {user.username}! Welcome to my profile.',
                    }
                )
                
                # Create settings
                UserSettings.objects.get_or_create(user=user)
                
                # Create analytics
                Analytics.objects.get_or_create(user=user)
                
                self.stdout.write(f'Created user: {user.username}')
            
            users.append(user)
        
        self.stdout.write('Creating sample posts...')
        
        # Create sample posts
        sample_posts = [
            "Just joined YouBGram! Excited to connect with everyone 🚀",
            "Beautiful sunset today! Nature never fails to amaze me 🌅",
            "Working on some exciting projects. Can't wait to share! 💻",
            "Coffee and coding - the perfect combination ☕",
            "Weekend vibes! Time to relax and recharge 😎",
            "Learning something new every day. Growth mindset! 📚",
            "Grateful for all the amazing people in my life ❤️",
            "Just finished a great workout. Feeling energized! 💪",
            "Trying out a new recipe today. Wish me luck! 👨‍🍳",
            "The future belongs to those who believe in their dreams ✨",
        ]
        
        posts = []
        for i, post_text in enumerate(sample_posts):
            user = users[i % len(users)]
            post, created = Post.objects.get_or_create(
                user=user,
                text=post_text
            )
            if created:
                posts.append(post)
                self.stdout.write(f'Created post by {user.username}')
        
        self.stdout.write('Creating sample interactions...')
        
        # Create sample likes and comments
        for post in posts:
            # Random likes
            num_likes = random.randint(1, 4)
            likers = random.sample(users, min(num_likes, len(users)))
            for liker in likers:
                if liker != post.user:
                    Like.objects.get_or_create(user=liker, post=post)
            
            # Random comments
            if random.choice([True, False]):
                commenter = random.choice([u for u in users if u != post.user])
                comment_texts = [
                    "Great post!",
                    "Love this! 👍",
                    "So inspiring!",
                    "Thanks for sharing!",
                    "Awesome content!",
                ]
                Comment.objects.get_or_create(
                    user=commenter,
                    post=post,
                    text=random.choice(comment_texts)
                )
        
        self.stdout.write('Creating sample ads...')
        
        # Create sample ads
        sample_ads = [
            {
                'title': 'Premium Coffee',
                'caption': 'Start your day right with our premium coffee blend. Fresh roasted daily!',
                'link': 'https://example.com/coffee'
            },
            {
                'title': 'Fitness App',
                'caption': 'Transform your fitness journey with our AI-powered workout app. Download now!',
                'link': 'https://example.com/fitness'
            },
            {
                'title': 'Online Course',
                'caption': 'Learn new skills with our comprehensive online courses. Expert instructors!',
                'link': 'https://example.com/courses'
            },
        ]
        
        for ad_data in sample_ads:
            Ad.objects.get_or_create(
                title=ad_data['title'],
                defaults={
                    'caption': ad_data['caption'],
                    'link': ad_data['link'],
                    'is_active': True
                }
            )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created sample data:\n'
                f'- {len(users)} users\n'
                f'- {len(posts)} posts\n'
                f'- {Ad.objects.count()} ads'
            )
        )