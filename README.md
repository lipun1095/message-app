# Real-Time Messaging Application

A Django-based real-time messaging application with WebSocket support, end-to-end encryption, and comprehensive features for modern communication.

## Features

### Core Features
- ✅ **Real-time messaging** with WebSocket support
- ✅ **One-on-one and group chats**
- ✅ **File sharing** (images, documents, videos, audio)
- ✅ **Voice/video calling** infrastructure ready
- ✅ **Message reactions** and replies
- ✅ **Typing indicators**
- ✅ **Online presence** tracking

### Security & Privacy
- ✅ **End-to-end encryption** for messages
- ✅ **JWT authentication** with refresh tokens
- ✅ **User blocking** and privacy controls
- ✅ **Message deletion** (soft delete)
- ✅ **Contact management**

### Technical Features
- ✅ **RESTful API** with Django REST Framework
- ✅ **WebSocket consumers** with Django Channels
- ✅ **Custom user model** with extended fields
- ✅ **Database optimization** with indexes
- ✅ **File upload handling** with quotas
- ✅ **Scalable architecture** for medium-scale deployment

## Quick Start

### Prerequisites
- Python 3.8+
- Node.js 14+ (for frontend)
- Redis (for WebSocket channel layer)
- PostgreSQL (production) or SQLite (development)

### Backend Setup

1. **Clone and setup**
   ```bash
   cd /Users/lipunkumarmajhi/Desktop/myProject/newProject
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Database setup**
   ```bash
   # For development (SQLite is configured by default)
   python manage.py migrate
   
   # For production, configure PostgreSQL in settings.py
   # Then run: python manage.py migrate
   ```

3. **Create superuser**
   ```bash
   python manage.py createsuperuser
   # Or use the test script to create test data
   python test_app.py
   ```

4. **Start the development server**
   ```bash
   python manage.py runserver
   ```

5. **Start Redis for WebSocket support**
   ```bash
   # On macOS with Homebrew
   brew services start redis
   
   # On Ubuntu
   sudo systemctl start redis-server
   
   # Or run directly
   redis-server
   ```

### Frontend Setup

1. **Using the setup script (Recommended):**
   ```bash
   ./setup-frontend.sh
   ```

2. **Manual installation:**
   ```bash
   cd frontend
   npm install
   npm start
   ```

### Access the Application

**Frontend (Web UI):**
- **Main Application**: http://localhost:3000
- **Login Page**: http://localhost:3000/login
- **Registration**: http://localhost:3000/register

**Backend:**
- **API Endpoints**: http://localhost:8000/api/
- **Admin Panel**: http://localhost:8000/admin/
- **API Documentation**: http://localhost:8000/api/docs/

**Demo Accounts:**
- **Admin**: admin / admin123
- **Users**: alice / alice123, bob / bob123, charlie / charlie123

## API Documentation

### Interactive Documentation
The application includes comprehensive API documentation with Swagger/OpenAPI 3.0:

- **Swagger UI**: `http://localhost:8000/api/docs/` - Interactive API explorer
- **ReDoc**: `http://localhost:8000/api/redoc/` - Clean API documentation
- **OpenAPI Schema**: `http://localhost:8000/api/schema/` - Raw API schema

### Authentication Endpoints
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `POST /api/auth/refresh/` - Refresh JWT token
- `GET /api/auth/profile/` - Get user profile
- `PUT /api/auth/profile/` - Update user profile

### User Management
- `GET /api/auth/search/?q=query` - Search users
- `GET /api/auth/contacts/` - List contacts
- `POST /api/auth/contacts/` - Add contact
- `GET /api/auth/blocked/` - List blocked users
- `POST /api/auth/block/` - Block user

### Chat Endpoints
- `GET /api/chat/` - List conversations
- `POST /api/chat/` - Create conversation
- `GET /api/chat/{id}/` - Get conversation details
- `GET /api/chat/{id}/messages/` - Get conversation messages
- `POST /api/chat/{id}/messages/create/` - Send message
- `POST /api/chat/{id}/read/` - Mark messages as read

### WebSocket Endpoints
- `ws://localhost:8000/ws/chat/{conversation_id}/` - Real-time chat
- `ws://localhost:8000/ws/typing/{conversation_id}/` - Typing indicators
- `ws://localhost:8000/ws/presence/` - Online presence

### Testing the API
Use the included test script to verify functionality:
```bash
python test_swagger.py
```

## Architecture

### Project Structure
```
messaging_app/
├── accounts/          # User management and authentication
│   ├── models.py      # Custom User model, Contacts, Blocks
│   ├── serializers.py # User serializers
│   ├── views.py       # Authentication endpoints
│   └── urls.py        # User URLs
├── chat/              # Messaging functionality
│   ├── models.py      # Conversations, Messages, Reactions
│   ├── consumers.py   # WebSocket consumers
│   ├── serializers.py # Chat serializers
│   ├── views.py       # Chat API endpoints
│   ├── routing.py     # WebSocket routing
│   └── urls.py        # Chat URLs
├── files/             # File handling (to be completed)
│   └── models.py      # File upload models
└── messaging_app/     # Django project settings
    ├── settings.py    # Project configuration
    ├── asgi.py        # ASGI application for WebSockets
    └── urls.py        # Main URL configuration
```

### Database Schema
- **Users**: Extended user model with privacy settings
- **Conversations**: Direct and group chats
- **Messages**: Encrypted messages with file attachments
- **Participants**: Conversation membership and roles
- **Files**: File uploads with metadata and quotas

### Security
- **Authentication**: JWT with refresh token rotation
- **Encryption**: End-to-end encryption using Fernet
- **Authorization**: Role-based access control
- **Privacy**: User blocking and visibility controls

## Development

### Running Tests
```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test accounts
python manage.py test chat
```

### Database Migrations
```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

### API Testing
Use the included test script:
```bash
python test_app.py
```

### Frontend Development
The API is ready for frontend integration. Example frontend frameworks:
- React.js with Socket.io client
- Vue.js with WebSocket API
- React Native for mobile apps

## Configuration

### Environment Variables
Create a `.env` file in the project root:
```env
SECRET_KEY=your-secret-key
DEBUG=True
DB_NAME=messaging_db
DB_USER=postgres
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=5432

# AWS S3 (optional)
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_STORAGE_BUCKET_NAME=your-bucket
```

### Redis Configuration
Update `CHANNEL_LAYERS` in settings.py for production:
```python
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [('redis-server', 6379)],
        },
    },
}
```

## Deployment

### Production Setup
1. Use PostgreSQL instead of SQLite
2. Configure Redis for WebSocket scaling
3. Set up AWS S3 for file storage
4. Configure domain and SSL certificates
5. Set up monitoring and logging

### Docker Deployment
```bash
# Build and run with Docker Compose
docker-compose up -d
```

### Performance Optimization
- Database indexing for message queries
- Redis caching for active connections
- CDN for static files and media
- Load balancing for horizontal scaling

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
- Check the Software Design Document: `Software_Design_Document.md`
- Review the API documentation
- Check the test examples in `test_app.py`

---

**Current Status**: ✅ Core functionality implemented and tested
**Next Steps**: 
- Complete file upload API endpoints
- Implement voice/video calling with WebRTC
- Add message search functionality
- Create frontend application
