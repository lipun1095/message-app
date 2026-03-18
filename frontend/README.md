# Messaging App Frontend

A modern React.js frontend for the real-time messaging application with Material-UI design and WebSocket integration.

## Features

### 🎨 **Modern UI/UX**
- Clean, responsive design with Material-UI
- Dark/light theme support
- Mobile-friendly interface
- Smooth animations and transitions

### 💬 **Real-time Messaging**
- Instant message delivery with WebSockets
- Typing indicators
- Online presence tracking
- Read receipts
- Message history with infinite scroll

### 👥 **User Management**
- User authentication (login/register)
- Profile management
- User search and discovery
- Contact management
- User blocking functionality

### 🔒 **Security**
- JWT token-based authentication
- Automatic token refresh
- Secure API communication
- Protected routes

### 🚀 **Performance**
- Optimized React components
- Efficient state management
- Lazy loading
- Code splitting

## Quick Start

### Prerequisites
- Node.js 14+ and npm
- Django backend running on `http://localhost:8000`

### Installation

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
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000/api
- **API Documentation**: http://localhost:8000/api/docs/

## Project Structure

```
frontend/
├── public/
│   └── index.html          # HTML template
├── src/
│   ├── components/         # Reusable UI components
│   │   └── Layout.js       # Main app layout
│   ├── contexts/           # React contexts
│   │   ├── AuthContext.js  # Authentication state
│   │   └── SocketContext.js # WebSocket state
│   ├── pages/              # Page components
│   │   ├── Login.js        # Login page
│   │   ├── Register.js     # Registration page
│   │   └── Chat.js         # Main chat interface
│   ├── services/           # API services
│   │   └── api.js          # Axios API client
│   ├── App.js              # Main app component
│   └── index.js            # App entry point
├── package.json            # Dependencies and scripts
└── README.md               # This file
```

## Available Scripts

```bash
npm start       # Start development server
npm run build   # Build for production
npm test        # Run tests
npm run eject   # Eject from Create React App
```

## Technology Stack

### Core Technologies
- **React 18** - UI framework
- **React Router** - Client-side routing
- **Material-UI (MUI)** - Component library
- **Axios** - HTTP client

### Real-time Features
- **Socket.IO Client** - WebSocket communication
- **Custom WebSocket Context** - State management

### Development Tools
- **Create React App** - Development environment
- **React Hot Toast** - Toast notifications
- **React Hook Form** - Form handling
- **Date-fns** - Date utilities

## Configuration

### Environment Variables
Create a `.env` file in the `frontend` directory:

```env
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_WS_URL=http://localhost:8000
```

### Proxy Configuration
The app includes a proxy configuration in `package.json` to forward API requests to the Django backend during development.

## Features in Detail

### Authentication
- JWT-based authentication with automatic token refresh
- Protected routes that redirect to login if not authenticated
- Persistent login sessions using localStorage
- Secure logout with token blacklisting

### Real-time Messaging
- WebSocket connection for instant message delivery
- Typing indicators that show when someone is typing
- Online presence tracking
- Message delivery status
- Automatic reconnection on connection loss

### Chat Interface
- Responsive conversation list with last message preview
- Message threading with sender identification
- Support for text messages (extensible for file sharing)
- Message timestamps and read status
- Search and create new conversations

### User Experience
- Loading states and error handling
- Toast notifications for user feedback
- Responsive design for mobile and desktop
- Keyboard shortcuts (Enter to send, Shift+Enter for new line)
- Auto-focus on message input

## API Integration

The frontend integrates with the following Django API endpoints:

### Authentication
- `POST /api/auth/login/` - User login
- `POST /api/auth/register/` - User registration
- `POST /api/auth/logout/` - User logout
- `GET /api/auth/profile/` - Get user profile
- `PUT /api/auth/profile/` - Update user profile

### Users
- `GET /api/auth/search/?q=query` - Search users
- `GET /api/auth/contacts/` - Get contacts
- `POST /api/auth/contacts/` - Add contact
- `POST /api/auth/block/` - Block user

### Chat
- `GET /api/chat/` - Get conversations
- `POST /api/chat/` - Create conversation
- `GET /api/chat/{id}/messages/` - Get messages
- `POST /api/chat/{id}/messages/create/` - Send message

### WebSocket Events
- `join_conversation` - Join a conversation room
- `send_message` - Send a real-time message
- `typing_start/stop` - Typing indicators
- `mark_read` - Mark messages as read

## Development

### Adding New Features
1. Create new components in `src/components/`
2. Add API methods in `src/services/api.js`
3. Update routing in `src/App.js`
4. Add context providers for global state if needed

### Styling
The app uses Material-UI's theming system. Customize the theme in `src/index.js`:

```javascript
const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
    },
    // ... other theme customizations
  },
});
```

### Testing
Run tests with:
```bash
npm test
```

## Production Deployment

### Build the App
```bash
npm run build
```

### Deploy to Static Hosting
The `build` directory contains static files that can be deployed to any static hosting service:
- Netlify
- Vercel
- AWS S3 + CloudFront
- GitHub Pages

### Environment Configuration
For production, ensure the `REACT_APP_API_URL` environment variable points to your production Django backend.

## Troubleshooting

### Common Issues

1. **CORS Errors**: Ensure Django CORS settings allow requests from your frontend domain
2. **WebSocket Connection**: Check that Django Channels is properly configured for WebSocket connections
3. **Authentication Issues**: Verify JWT settings match between frontend and backend
4. **Build Errors**: Clear node_modules and reinstall dependencies

### Debug Mode
Enable debug logging by adding to your `.env`:
```env
REACT_APP_DEBUG=true
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This frontend is part of the Messaging Application project.
