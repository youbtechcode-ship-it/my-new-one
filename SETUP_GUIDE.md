# YouBGram - Complete Setup Guide

## 📋 Table of Contents
1. [System Requirements](#system-requirements)
2. [Installation Steps](#installation-steps)
3. [Configuration](#configuration)
4. [Running the Application](#running-the-application)
5. [Creating Test Data](#creating-test-data)
6. [Common Issues](#common-issues)

---

## System Requirements

### Minimum Requirements
- **OS**: Linux, macOS, or Windows 10+
- **Python**: 3.8 or higher
- **Node.js**: 16.0 or higher
- **RAM**: 2GB minimum
- **Storage**: 500MB free space

### Recommended
- **Python**: 3.11+
- **Node.js**: 18+
- **RAM**: 4GB+
- **Storage**: 1GB+

---

## Installation Steps

### Step 1: Verify Python Installation
```bash
python3 --version
# Should output: Python 3.8+ or higher
```

### Step 2: Install Backend Dependencies
```bash
# Navigate to project root
cd /workspace

# Install Python packages
pip install -r requirements.txt

# Verify installation
python3 -c "import django; print(django.get_version())"
```

### Step 3: Setup Database
```bash
# Create migrations (already done, but just in case)
python3 manage.py makemigrations

# Apply migrations
python3 manage.py migrate

# Output should show:
# Operations to perform:
#   Apply all migrations: admin, api, auth, contenttypes, sessions
# Running migrations:
#   Applying api.0001_initial... OK
#   ...
```

### Step 4: Create Superuser (Admin Access)
```bash
python3 manage.py createsuperuser

# Follow prompts:
# Username: admin
# Email: admin@example.com
# Password: ******** (min 8 characters)
```

### Step 5: Install Frontend Dependencies
```bash
# Navigate to frontend directory
cd frontend

# Install Node packages
npm install

# This will install:
# - React & React DOM
# - Tailwind CSS
# - Framer Motion
# - Axios
# - React Router DOM
```

### Step 6: Build Frontend
```bash
# Still in frontend directory
npm run build

# This creates an optimized production build in frontend/build/
# The build will be served by Django
```

---

## Configuration

### Environment Variables (Optional)

Create a `.env` file in the project root:

```bash
# /workspace/.env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (optional - defaults to SQLite)
# DATABASE_URL=postgresql://user:pass@localhost/dbname

# Redis (for production WebSocket)
# REDIS_URL=redis://localhost:6379
```

### Update Settings (If Needed)

Edit `/workspace/youbgram/settings.py`:

```python
# For different domains
ALLOWED_HOSTS = ['yourdomain.com', 'localhost']

# For CORS (if frontend on different port)
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
]
```

---

## Running the Application

### Single Command (Production Mode)
```bash
# From project root
python3 manage.py runserver

# Application available at:
# - Frontend & Backend: http://localhost:8000
# - Admin Panel: http://localhost:8000/admin
# - API: http://localhost:8000/api/
```

### Development Mode (Hot Reload)

**Terminal 1 - Backend:**
```bash
python3 manage.py runserver
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
```

Frontend runs on `http://localhost:3000` with hot reload.

---

## Creating Test Data

### Method 1: Using Django Shell

```bash
python3 manage.py shell
```

```python
from api.models import User, Profile, Post, Settings, Ad
from django.utils import timezone

# Create test user
user = User.objects.create_user(
    username='johndoe',
    email='john@example.com',
    password='password123',
    xp=150,
)

# Create profile
profile = Profile.objects.create(
    user=user,
    bio='Test user for YouBGram',
    is_public=True
)

# Create settings
settings = Settings.objects.create(
    user=user,
    theme='dark',
    accent_color='#00BFFF'
)

# Create test post
post = Post.objects.create(
    user=user,
    text='Hello YouBGram! This is my first post 🎉',
    likes_count=5,
    comments_count=2
)

# Create test ad (admin only)
ad = Ad.objects.create(
    title='Premium Coffee',
    caption='Best coffee in town! Limited time offer.',
    image='ads/coffee.jpg',  # Upload image separately
    link='https://example.com',
    is_active=True
)

print(f"Created user: {user.username}")
print(f"Created post: {post.id}")
```

### Method 2: Using Admin Panel

1. Go to http://localhost:8000/admin
2. Login with superuser credentials
3. Navigate to:
   - **Users** → Add users
   - **Posts** → Add posts
   - **Ads** → Add advertisements

### Method 3: Using API (Register)

```bash
# Register via API
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "securepass123"
  }'
```

---

## Testing Features

### 1. Test Authentication
```bash
# Login
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "password123"
  }'

# Save the access token from response
```

### 2. Test Creating Post
```bash
# Create post (use token from login)
curl -X POST http://localhost:8000/api/posts/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Testing post creation from API!"
  }'
```

### 3. Test WebSocket

Open browser console at http://localhost:8000:

```javascript
// Connect to feed WebSocket
const ws = new WebSocket('ws://localhost:8000/ws/feed/');

ws.onopen = () => console.log('Connected to feed!');
ws.onmessage = (e) => console.log('New update:', JSON.parse(e.data));
ws.onerror = (e) => console.error('WebSocket error:', e);
```

### 4. Test Real-time Features

1. Open two browser windows
2. Login as different users
3. Create a post in one window
4. See it appear in real-time in the other window

---

## Common Issues

### Issue 1: `manage.py: command not found`
**Solution:**
```bash
# Make sure you're in project root
cd /workspace
# Use python3
python3 manage.py runserver
```

### Issue 2: Module Import Errors
**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue 3: Port Already in Use
**Solution:**
```bash
# Use different port
python3 manage.py runserver 8001

# Or kill process using port 8000
lsof -ti:8000 | xargs kill -9
```

### Issue 4: Frontend Build Fails
**Solution:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
npm run build
```

### Issue 5: WebSocket Connection Refused
**Solution:**
- Ensure server is running with Daphne (included in runserver)
- Check CORS settings in settings.py
- Verify WebSocket URL matches server address

### Issue 6: Images Not Uploading
**Solution:**
```bash
# Create media directory
mkdir -p /workspace/media/posts
mkdir -p /workspace/media/avatars
mkdir -p /workspace/media/ads

# Set permissions
chmod 755 /workspace/media
```

### Issue 7: Database Locked
**Solution:**
```bash
# Close all connections, then
python3 manage.py migrate --run-syncdb
```

---

## Performance Tips

### 1. Enable Debug Toolbar (Development)
```bash
pip install django-debug-toolbar
# Add to INSTALLED_APPS in settings.py
```

### 2. Database Optimization
```bash
# Analyze database
python3 manage.py dbshell
# Then run: ANALYZE;
```

### 3. Static Files Caching
```python
# In settings.py
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
```

---

## Next Steps

1. **Customize Design**: Edit colors in `frontend/tailwind.config.js`
2. **Add Features**: Extend models in `api/models.py`
3. **Deploy**: See `DEPLOYMENT.md` for production setup
4. **Monitor**: Set up logging and analytics

---

## Support

For issues or questions:
1. Check documentation in `/workspace/README.md`
2. Review API endpoints in code
3. Test with provided examples

---

**Happy Coding! 🚀**
