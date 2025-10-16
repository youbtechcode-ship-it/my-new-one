# YouBGram - Full-Stack Social Media Application

> **Professional, fast, premium social experience** — Instagram meets Apple design philosophy

![Status](https://img.shields.io/badge/status-ready-success)
![Django](https://img.shields.io/badge/Django-4.2.7-green)
![React](https://img.shields.io/badge/React-18.2.0-blue)
![Channels](https://img.shields.io/badge/Channels-4.0.0-orange)

---

## 🎯 Overview

YouBGram is a complete, production-ready social media platform built with:

- **Backend**: Django + Django REST Framework + Django Channels
- **Frontend**: React + Tailwind CSS + Framer Motion
- **Database**: SQLite (easily swappable to PostgreSQL)
- **Real-time**: WebSocket for instant updates
- **Authentication**: JWT with device tracking
- **Media**: Pillow-based image compression

**Single-server deployment** — Everything runs together with one command.

---

## ✨ Features

### 🔐 Authentication System
- Email + password authentication
- JWT session management (HTTP-only cookies)
- Max 2 devices per user
- Auto logout after 10 days inactivity
- 5 failed logins = 10-minute account lock
- Password change with validation

### 📱 Home Feed (Real-time)
- Infinite scroll with lazy loading
- Live updates via WebSocket
- Likes, comments, shares
- Dynamic ads (every 5th post)
- XP rewards for engagement
- Post limit: 2/day, max 100/user

### ✍️ Post Creation
- Text (≤200 chars) + optional image
- Image compression (<300KB)
- Real-time feed updates
- Slide-up modal UI
- XP +15 per post

### 🔍 Explore & Search
- Search by username, tag, or keyword
- Trending section (XP-based)
- Auto-suggestions (debounced)
- Rate limit: 30 queries/day
- Global XP leaderboard (Top 50)

### 💬 Real-time Messaging
- One-to-one text chat
- Typing indicators
- Seen/Delivered status
- Auto-delete after 48 hours
- Max 50 messages/day
- WebSocket channel per user

### 🔔 Notifications Center
- Real-time push notifications
- Types: like, comment, follow, message, XP updates
- Mark as read/unread
- Auto-delete after 7 days
- Max 50 stored notifications

### 👤 Profile System
- Avatar + bio (≤120 chars)
- XP, level, followers display
- My posts grid view
- Edit profile (2/day limit)
- Weekly XP analytics chart
- Level-up animations

### ⭐ XP & Leveling System

| Action | XP Gain | Daily Limit |
|--------|---------|-------------|
| New Post | +15 | 2 |
| Like | +2 | 20 |
| Receive Like | +3 | ∞ |
| Message Sent | +1 | 50 |
| Profile Update | +5 | 1 |
| Daily Login | +10 | 1 |
| Comment | +3 | 15 |
| Gain Follower | +5 | ∞ |

**Level Formula**: `floor(sqrt(XP / 50))`  
**Max XP/Day**: 500 (hard limit)

### 📢 Dynamic Ads
- Fetched from backend (admin managed)
- Appear every 5th post
- Click tracking (1 click/user/ad per 12h)
- Image (<150KB), title, caption, link
- "Sponsored" label
- Rotate every 24h

### ⚙️ Settings
- Theme: Dark / Light / AMOLED
- Accent color picker (default: Sky Blue #00BFFF)
- Change password
- Logout all devices
- Delete account confirmation

---

## 🏗️ Architecture

### Backend Stack
```
Django 4.2.7
├── Django REST Framework (API)
├── Django Channels (WebSocket)
├── Django CORS Headers
├── SimpleJWT (Authentication)
├── Pillow (Image Processing)
└── WhiteNoise (Static Files)
```

### Frontend Stack
```
React 18.2.0
├── React Router DOM (Navigation)
├── Framer Motion (Animations)
├── Axios (HTTP Client)
└── Tailwind CSS (Styling)
```

### Database Schema
```
users → profiles → posts → likes, comments
     → messages → notifications
     → xp_logs → analytics
     → settings → rate_limits
ads → ad_clicks
```

### WebSocket Channels
- `/ws/feed/` — New post broadcasts
- `/ws/chat/<user_id>/` — Private messaging
- `/ws/notify/` — Push notifications
- `/ws/xp/` — XP live updates
- `/ws/ads/` — Dynamic ad refresh
- `/ws/leaderboard/` — Global rank updates

---

## 🚀 Quick Start

### 1. Prerequisites
```bash
Python 3.8+
Node.js 16+
npm or yarn
```

### 2. Clone & Install Backend
```bash
cd /workspace
pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py createsuperuser  # Optional, for admin access
```

### 3. Install & Build Frontend
```bash
cd frontend
npm install
npm run build
```

### 4. Run Application
```bash
cd /workspace
python3 manage.py runserver
```

**That's it!** Open http://localhost:8000

---

## 📡 API Endpoints

### Authentication
```
POST /api/auth/register/     # Register new user
POST /api/auth/login/        # Login
```

### Profile
```
GET  /api/profiles/me/              # Get current user profile
PUT  /api/profiles/update_profile/  # Update profile
POST /api/profiles/{id}/follow/     # Follow user
POST /api/profiles/{id}/unfollow/   # Unfollow user
```

### Posts
```
GET  /api/posts/                 # List all posts
POST /api/posts/                 # Create post
POST /api/posts/{id}/like/       # Like post
POST /api/posts/{id}/unlike/     # Unlike post
POST /api/posts/{id}/comment/    # Comment on post
GET  /api/posts/{id}/comments/   # Get post comments
```

### Messages
```
GET  /api/messages/conversations/   # List conversations
GET  /api/messages/                 # Get messages
POST /api/messages/                 # Send message
```

### Notifications
```
GET  /api/notifications/                    # List notifications
POST /api/notifications/{id}/mark_read/     # Mark as read
POST /api/notifications/clear_all/          # Clear all
```

### Search & Leaderboard
```
GET /api/search/?q=<query>    # Search users/posts
GET /api/leaderboard/          # Top 50 users by XP
GET /api/analytics/            # User's weekly XP
```

### Settings
```
GET /api/settings/me/              # Get settings
PUT /api/settings/update_settings/ # Update settings
```

### Ads
```
GET  /api/ads/              # List active ads
POST /api/ads/{id}/click/   # Track ad click
```

---

## 🎨 Design System

### Color Palette
```css
Black:     #000000  (Background)
White:     #FFFFFF  (Surface)
Sky Blue:  #00BFFF  (Accent/Primary)
```

### Typography
```
Headings: SF Pro Display
Body:     Inter
```

### Animations
```
Fade In:    200ms ease-in-out
Slide Up:   250ms ease-out
Spring:     180ms cubic-bezier
```

---

## 📱 Responsive Breakpoints

| Device | Width | Layout |
|--------|-------|--------|
| Mobile | ≤768px | Single-column + bottom nav |
| Tablet | 768-1200px | Dual-column |
| Desktop | ≥1200px | Three-column + sidebar |
| Wide | >1400px | Centered (max 1100px) |

---

## 🔒 Security Features

✅ JWT authentication with refresh tokens  
✅ HTTP-only cookies for session storage  
✅ CSRF protection on forms  
✅ Input sanitization (XSS prevention)  
✅ Rate limiting (20 requests/min/user)  
✅ Failed login lockout (5 attempts = 10min)  
✅ Device tracking (max 2 devices)  
✅ Password hashing (PBKDF2)  
✅ Restricted file upload types  
✅ Image compression & validation  

---

## ⚡ Performance Optimizations

- Cached feed (last 50 posts)
- Lazy load images
- WebSocket + REST hybrid
- Database indexes on frequent queries
- Compressed static files (WhiteNoise)
- Async signals for notifications
- Pillow image optimization
- Fast pagination

---

## 🧪 Testing the Application

### 1. Create Test Users
```bash
python3 manage.py shell
```
```python
from api.models import User, Profile, Settings
user = User.objects.create_user(username='testuser', email='test@example.com', password='password123')
Profile.objects.create(user=user, bio='Test bio')
Settings.objects.create(user=user)
```

### 2. Create Test Post via Admin
```bash
# Access admin at http://localhost:8000/admin
# Login with superuser credentials
# Go to Posts → Add Post
```

### 3. Test WebSocket Connection
Open browser console:
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/feed/');
ws.onmessage = (e) => console.log('New post:', JSON.parse(e.data));
```

---

## 📦 Project Structure

```
/workspace/
├── api/                      # Django app
│   ├── models.py            # Database models
│   ├── views.py             # API endpoints
│   ├── serializers.py       # Data serializers
│   ├── consumers.py         # WebSocket consumers
│   ├── routing.py           # WebSocket routes
│   ├── urls.py              # API URLs
│   └── admin.py             # Admin interface
│
├── frontend/                 # React app
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── context/         # State management
│   │   ├── utils/           # API utilities
│   │   ├── App.js           # Main app
│   │   └── index.js         # Entry point
│   ├── public/              # Static files
│   └── build/               # Production build
│
├── youbgram/                # Django project
│   ├── settings.py          # Configuration
│   ├── urls.py              # URL routing
│   ├── asgi.py              # ASGI config
│   └── wsgi.py              # WSGI config
│
├── media/                   # User uploads
├── manage.py                # Django CLI
├── requirements.txt         # Python deps
└── README.md                # This file
```

---

## 🌐 Deployment

### Production Checklist

1. **Update Settings**
```python
# youbgram/settings.py
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com']
SECRET_KEY = os.environ.get('SECRET_KEY')
```

2. **Database**
```python
# Switch to PostgreSQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'youbgram_db',
        # ... add credentials
    }
}
```

3. **Redis for Channels**
```python
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [('127.0.0.1', 6379)],
        },
    },
}
```

4. **Static Files**
```bash
python3 manage.py collectstatic --noinput
```

5. **Run with Daphne**
```bash
daphne -b 0.0.0.0 -p 8000 youbgram.asgi:application
```

---

## 🛠️ Troubleshooting

### WebSocket Connection Failed
- Ensure Daphne/Channels is running
- Check CORS settings in `settings.py`
- Verify WebSocket URL matches server

### Images Not Loading
- Check `MEDIA_ROOT` and `MEDIA_URL` in settings
- Ensure media directory has write permissions
- Verify image size < 300KB for posts

### Frontend Build Issues
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run build
```

### Database Errors
```bash
# Reset database
rm db.sqlite3
python3 manage.py migrate
```

---

## 📝 License

This project is open source and available under the MIT License.

---

## 👨‍💻 Development

### Run in Development Mode

**Backend:**
```bash
python3 manage.py runserver
```

**Frontend (separate terminal):**
```bash
cd frontend
npm start
```

Frontend will run on `http://localhost:3000` and proxy API calls to Django.

---

## 🎉 Credits

Built with modern web technologies:
- Django Team
- React Team
- Framer Motion by Framer
- Tailwind CSS Team

---

**Made with ❤️ for the modern web**
