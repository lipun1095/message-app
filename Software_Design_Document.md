# Software Design Document: Real-Time Messaging Application

## 1. Introduction

### 1.1 Purpose
This Software Design Document (SDD) describes the architecture and design of a real-time messaging application built using Python Django. The application supports one-on-one and group messaging, file sharing, voice/video calling capabilities, with end-to-end encryption and comprehensive privacy controls.

### 1.2 Scope
The application will provide:
- Real-time text messaging (one-on-one and group chats)
- File sharing capabilities
- Voice and video calling features
- Message history and search functionality
- End-to-end encryption
- User privacy controls and message management
- Support for both web and mobile platforms

### 1.3 Definitions and Acronyms
- **WebSocket**: A communication protocol for real-time bidirectional communication
- **JWT**: JSON Web Token for authentication
- **E2E**: End-to-End encryption
- **CDN**: Content Delivery Network
- **ORM**: Object-Relational Mapping

## 2. System Architecture

### 2.1 High-Level Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Clients   │    │   Mobile Apps   │    │   WebSocket     │
│                 │    │                 │    │   Server        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Django API    │
                    │   Server        │
                    └─────────────────┘
                             │
                    ┌─────────────────┐
                    │   PostgreSQL    │
                    │   Database      │
                    └─────────────────┘
                             │
                    ┌─────────────────┐
                    │   Redis Cache   │
                    │   & Channels    │
                    └─────────────────┘
```

### 2.2 Technology Stack

#### Backend
- **Framework**: Django 4.2+
- **Real-time Communication**: Django Channels with WebSockets
- **Database**: PostgreSQL
- **Cache/Message Broker**: Redis
- **Authentication**: Django REST Framework with JWT
- **File Storage**: AWS S3 or compatible service
- **Encryption**: Cryptography library for E2E encryption

#### Frontend Integration
- **Web**: React.js or Vue.js (API-first design)
- **Mobile**: React Native or Flutter (API-first design)
- **WebSocket Client**: Socket.io or native WebSocket API

#### DevOps
- **Containerization**: Docker
- **Orchestration**: Docker Compose (development), Kubernetes (production)
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK Stack

## 3. Database Design

### 3.1 Core Models

#### User Model
```python
class User(AbstractUser):
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    is_online = models.BooleanField(default=False)
    last_seen = models.DateTimeField(auto_now=True)
    public_key = models.TextField(null=True, blank=True)  # For E2E encryption
    private_key_encrypted = models.TextField(null=True, blank=True)
    preferences = models.JSONField(default=dict)
```

#### Conversation Model
```python
class Conversation(models.Model):
    CONVERSATION_TYPES = [
        ('direct', 'Direct Message'),
        ('group', 'Group Chat'),
    ]

    name = models.CharField(max_length=255, null=True, blank=True)
    conversation_type = models.CharField(max_length=10, choices=CONVERSATION_TYPES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    # For group chats
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_conversations')
    description = models.TextField(null=True, blank=True)
    avatar = models.ImageField(upload_to='conversation_avatars/', null=True, blank=True)
```

#### Message Model
```python
class Message(models.Model):
    MESSAGE_TYPES = [
        ('text', 'Text Message'),
        ('file', 'File'),
        ('image', 'Image'),
        ('voice', 'Voice Message'),
        ('video', 'Video Message'),
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()  # Encrypted content
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES, default='text')
    encrypted_key = models.TextField()  # Encrypted symmetric key for E2E
    iv = models.CharField(max_length=32)  # Initialization vector
    timestamp = models.DateTimeField(auto_now_add=True)
    is_deleted = models.BooleanField(default=False)
    edited_at = models.DateTimeField(null=True, blank=True)

    # File attachments
    file_url = models.URLField(null=True, blank=True)
    file_name = models.CharField(max_length=255, null=True, blank=True)
    file_size = models.PositiveIntegerField(null=True, blank=True)
```

#### ConversationParticipant Model
```python
class ConversationParticipant(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('member', 'Member'),
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='member')
    joined_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ['conversation', 'user']
```

### 3.2 Database Optimization

#### Indexes
- Messages: Composite index on (conversation_id, timestamp)
- Messages: Index on sender_id for filtering
- Users: Index on is_online for presence queries
- Full-text search index on message content (encrypted - requires special handling)

#### Partitioning Strategy
- Message table partitioned by month for historical data
- File metadata partitioned by conversation for faster queries

## 4. Authentication & Security

### 4.1 Authentication Flow

1. **Registration**: User creates account with email/password
2. **Login**: JWT tokens issued with refresh token rotation
3. **WebSocket Authentication**: JWT token passed in connection headers
4. **Session Management**: Automatic token refresh with sliding expiration

### 4.2 End-to-End Encryption

#### Key Management
- **RSA Key Pairs**: Generated client-side for each user
- **Public Keys**: Stored on server for key exchange
- **Private Keys**: Encrypted client-side, never stored on server
- **Symmetric Encryption**: AES-256-GCM for message content

#### Message Encryption Flow
1. Sender generates random symmetric key for each message
2. Message content encrypted with symmetric key
3. Symmetric key encrypted with recipient's public RSA key
4. Encrypted content and key sent to server
5. Recipients decrypt symmetric key with their private RSA key
6. Message content decrypted with symmetric key

### 4.3 Security Measures

#### API Security
- Rate limiting (100 requests/minute per user)
- Input validation and sanitization
- CORS configuration
- HTTPS enforcement

#### WebSocket Security
- Origin validation
- Token-based authentication
- Connection limits per user
- Message size limits

#### Data Protection
- User data encryption at rest
- Secure file storage with access controls
- GDPR compliance features (right to erasure, data export)

## 5. Real-Time Communication

### 5.1 WebSocket Architecture

#### Channel Layers
- **Redis Channel Layer**: For message broadcasting
- **Groups**: Users subscribe to conversation-specific groups
- **Presence**: Track online/offline status

#### Message Flow
1. User sends message via WebSocket
2. Message validated and encrypted
3. Message stored in database
4. Message broadcasted to conversation participants
5. Recipients receive and decrypt message

### 5.2 Connection Management

#### Connection States
- **Connecting**: Initial WebSocket handshake
- **Connected**: Active communication
- **Reconnecting**: Automatic reconnection on failure
- **Disconnected**: Cleanup resources

#### Heartbeat Mechanism
- Ping/pong frames every 30 seconds
- Automatic disconnection after 3 missed heartbeats
- Connection recovery with message replay

## 6. File Handling & Media

### 6.1 File Upload Process

1. **Pre-upload**: Client requests upload URL with metadata
2. **Direct Upload**: Files uploaded directly to S3/cloud storage
3. **Post-upload**: Server notified, metadata stored in database
4. **Access Control**: Signed URLs for secure file access

### 6.2 Supported File Types

#### Media Files
- Images: JPEG, PNG, GIF, WebP (max 10MB)
- Videos: MP4, WebM (max 100MB)
- Audio: MP3, WAV, M4A (max 50MB)

#### Documents
- PDF, DOC, DOCX, TXT (max 25MB)
- Compression: ZIP, RAR (max 100MB)

### 6.3 Media Processing

#### Image Processing
- Thumbnail generation
- Format optimization
- Metadata stripping for privacy

#### Video Processing
- Transcoding to web-compatible formats
- Multiple quality variants
- Duration and size validation

## 7. API Design

### 7.1 REST API Endpoints

#### Authentication
```
POST   /api/auth/register/
POST   /api/auth/login/
POST   /api/auth/refresh/
POST   /api/auth/logout/
```

#### Conversations
```
GET    /api/conversations/           # List user's conversations
POST   /api/conversations/           # Create new conversation
GET    /api/conversations/{id}/      # Get conversation details
PUT    /api/conversations/{id}/      # Update conversation
DELETE /api/conversations/{id}/      # Delete conversation (soft delete)
```

#### Messages
```
GET    /api/conversations/{id}/messages/     # Get messages with pagination
POST   /api/conversations/{id}/messages/     # Send message
PUT    /api/messages/{id}/                   # Edit message
DELETE /api/messages/{id}/                   # Delete message
POST   /api/messages/{id}/reactions/         # Add reaction
```

#### Users
```
GET    /api/users/search/           # Search users
GET    /api/users/{id}/             # Get user profile
PUT    /api/users/profile/          # Update profile
POST   /api/users/block/            # Block user
```

### 7.2 WebSocket Events

#### Client to Server
```json
{
  "type": "send_message",
  "conversation_id": "123",
  "content": "encrypted_message_content",
  "message_type": "text"
}
```

#### Server to Client
```json
{
  "type": "new_message",
  "message": {
    "id": "456",
    "conversation_id": "123",
    "sender": "user_info",
    "content": "encrypted_content",
    "timestamp": "2024-01-01T12:00:00Z"
  }
}
```

## 8. Performance & Scalability

### 8.1 Performance Targets

- **Response Time**: < 100ms for API calls
- **WebSocket Latency**: < 50ms for message delivery
- **Concurrent Users**: 1,000+ simultaneous connections
- **Message Throughput**: 10,000 messages/minute

### 8.2 Caching Strategy

#### Redis Cache
- User sessions and presence data
- Frequently accessed conversation metadata
- Recent messages cache (LRU eviction)

#### Database Query Optimization
- Connection pooling
- Read replicas for message history
- Query result caching

### 8.3 Horizontal Scaling

#### Application Layer
- Load balancer with sticky sessions for WebSocket
- Multiple Django application servers
- Shared Redis for channel layer

#### Database Layer
- PostgreSQL read replicas
- Connection pooling
- Query optimization and indexing

## 9. Privacy & Compliance

### 9.1 Privacy Controls

#### Message Management
- Message deletion (for sender and all recipients)
- Conversation archiving
- Self-destructing messages (optional)

#### User Controls
- Block/unblock users
- Mute conversations
- Privacy settings (who can message you)
- Data export and account deletion

### 9.2 GDPR Compliance

#### Data Subject Rights
- Right to access personal data
- Right to rectification
- Right to erasure ("right to be forgotten")
- Data portability

#### Data Retention
- Active data: Retained until account deletion
- Deleted messages: Hard deleted within 30 days
- Logs: Retained for 90 days for security

## 10. Deployment & Operations

### 10.1 Development Environment

#### Docker Setup
```yaml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DEBUG=True
    depends_on:
      - db
      - redis

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=messaging_db

  redis:
    image: redis:7-alpine
```

### 10.2 Production Deployment

#### Infrastructure Requirements
- **Web Servers**: 2-4 application servers behind load balancer
- **Database**: PostgreSQL with read replicas
- **Cache**: Redis cluster
- **File Storage**: S3-compatible storage with CDN
- **Monitoring**: Application and infrastructure monitoring

#### Security Hardening
- SSL/TLS encryption for all connections
- Network segmentation
- Regular security updates
- Intrusion detection systems

### 10.3 Monitoring & Alerting

#### Key Metrics
- Application response times
- WebSocket connection count
- Database query performance
- Error rates and types
- User activity patterns

#### Alert Conditions
- High error rates (>5%)
- Database connection pool exhaustion
- WebSocket connection failures
- File storage quota exceeded

## 11. Testing Strategy

### 11.1 Unit Testing
- Model methods and business logic
- Authentication and authorization
- Encryption/decryption functions
- WebSocket message handling

### 11.2 Integration Testing
- API endpoint testing
- WebSocket communication
- Database operations
- File upload/download

### 11.3 Performance Testing
- Load testing with 1,000+ concurrent users
- WebSocket connection stress testing
- Database query performance under load
- File upload performance

### 11.4 Security Testing
- Penetration testing
- Encryption validation
- Authentication bypass attempts
- Data leakage prevention

## 12. Future Enhancements

### Phase 2 Features
- Voice and video calling (WebRTC integration)
- Message reactions and replies
- Advanced search with filters
- Message scheduling
- Integration with external services (Slack, Teams)

### Scalability Improvements
- Message queue system (RabbitMQ/Kafka)
- Microservices architecture
- Global CDN deployment
- Advanced caching strategies

---

## Appendix A: API Specification
Detailed API documentation will be maintained separately using OpenAPI/Swagger specification.

## Appendix B: Data Flow Diagrams
Detailed data flow diagrams for message encryption, WebSocket communication, and file handling are available in the project documentation.

## Appendix C: Security Audit Checklist
Comprehensive security audit checklist covering encryption, authentication, access controls, and compliance requirements.
