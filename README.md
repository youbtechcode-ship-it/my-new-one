# YouBGram - Full Stack Social Media Platform

A professional, fast, and premium social media platform built with Django and React, featuring real-time communication, XP system, and modern UI.

## 🚀 Features

### Core Features
- **Real-time Experience**: WebSocket-powered live updates for posts, messages, and notifications
- **XP & Leveling System**: Gamified engagement with rewards and leaderboards
- **Smart Messaging**: Real-time chat with typing indicators and read receipts
- **Dynamic Ads**: Seamlessly integrated advertising system
- **Premium Design**: Modern, responsive UI with smooth animations

### Technical Features
- **Authentication**: JWT-based auth with device tracking and security measures
- **Rate Limiting**: Protection against abuse with intelligent rate limiting
- **Image Handling**: Automatic compression and optimization
- **Caching**: Optimized performance with intelligent caching
- **Security**: CSRF protection, input sanitization, and secure sessions

## 🛠️ Tech Stack

- **Backend**: Django 5.2.7 + Django REST Framework + Django Channels
- **Frontend**: React 18 + Tailwind CSS + Framer Motion
- **Database**: SQLite (production-ready)
- **Real-time**: WebSocket with Django Channels
- **Authentication**: JWT with HTTP-only cookies
- **Media**: Django Media Storage + Pillow compression

## 🏃‍♂️ Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation & Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Database Migrations**
   ```bash
   python manage.py migrate
   ```

3. **Create Superuser**
   ```bash
   python manage.py createsuperuser
   ```

4. **Populate Sample Data** (Optional)
   ```bash
   python manage.py populate_sample_data
   ```

5. **Run the Server**
   ```bash
   python manage.py runserver
   ```

6. **Access the Application**
   - Main App: http://localhost:8000/
   - Admin Panel: http://localhost:8000/admin/
   - API Docs: http://localhost:8000/api/

## 🎯 Usage

### For Users
1. **Register/Login**: Visit the homepage and create an account
2. **Explore**: Browse posts, follow users, and engage with content
3. **Post**: Share your thoughts with text and images
4. **Chat**: Real-time messaging with other users
5. **Earn XP**: Gain experience points through various activities
6. **Customize**: Personalize your profile and settings

### For Developers
1. **API Endpoints**: Full REST API available at `/api/`
2. **WebSocket**: Real-time features via WebSocket connections
3. **Admin Panel**: Manage users, posts, and ads via Django admin
4. **Extensible**: Modular architecture for easy feature additions

## 📱 Features Overview

### Authentication System
- Email + password authentication
- JWT tokens with HTTP-only cookies
- Device tracking (max 2 devices per user)
- Account lockout after failed attempts
- Secure password requirements

### Posts & Engagement
- Text posts (≤200 chars) with optional images
- Like, comment, and share functionality
- Real-time feed updates
- Image compression and optimization
- Hashtag support

### Messaging System
- One-to-one real-time chat
- Typing indicators and read receipts
- Message auto-deletion after 48 hours
- Daily message limits for safety

### XP & Gamification
- XP rewards for various actions
- Level calculation based on total XP
- Weekly XP tracking and charts
- Global leaderboard
- Daily XP limits to prevent abuse

### Notifications
- Real-time push notifications
- Types: likes, comments, follows, messages, XP updates
- Mark as read/unread functionality
- Auto-cleanup after 7 days

### Dynamic Ads
- Admin-managed ad system
- Seamless integration in feed
- Click tracking and analytics
- Rate limiting for fair exposure

## 🔧 Configuration

### Environment Variables
The application works out of the box with default settings. For production, consider:

- `DEBUG = False`
- `ALLOWED_HOSTS = ['your-domain.com']`
- `SECURE_SSL_REDIRECT = True`
- `SESSION_COOKIE_SECURE = True`

### Customization
- **Theme Colors**: Modify accent colors in user settings
- **XP Rewards**: Adjust XP values in `accounts/xp_system.py`
- **Rate Limits**: Configure limits in views and models
- **UI Styling**: Customize CSS in frontend templates

## 📊 Database Schema

### Core Models
- **User**: Extended Django user with XP and level
- **Profile**: User profiles with bio, avatar, and stats
- **Post**: Text and image posts with engagement metrics
- **Message**: Real-time chat messages
- **Notification**: System notifications
- **Ad**: Dynamic advertising content

### Analytics
- **XPLog**: Track all XP-earning activities
- **Analytics**: Daily usage statistics
- **AdClick/AdImpression**: Ad performance metrics

## 🔐 Security Features

- JWT authentication with secure cookies
- CSRF protection on all forms
- Rate limiting on API endpoints
- Input sanitization and validation
- Secure file upload handling
- Account lockout mechanisms

## 🚀 Performance Optimizations

- Database query optimization with select_related/prefetch_related
- Image compression and resizing
- Caching for frequently accessed data
- Efficient pagination
- WebSocket connection management
- Static file optimization

## 📈 Monitoring & Analytics

- User engagement tracking
- XP system analytics
- Ad performance metrics
- Real-time activity monitoring
- Error logging and handling

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the Django admin panel for system status
2. Review server logs for errors
3. Ensure all dependencies are installed
4. Verify database migrations are applied

## 🎨 Design Philosophy

YouBGram follows a premium, professional design philosophy:
- **Black & White**: High contrast for readability
- **Sky Blue Accents**: Modern, tech-forward color scheme
- **Smooth Animations**: Subtle, purposeful motion design
- **Mobile-First**: Responsive design for all devices
- **Performance-Focused**: Fast loading and smooth interactions

---

**Built with ❤️ using Django and React**