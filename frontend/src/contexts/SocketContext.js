import React, { createContext, useContext, useEffect, useState } from 'react';
import { io } from 'socket.io-client';
import { useAuth } from './AuthContext';
import toast from 'react-hot-toast';

const SocketContext = createContext();

export const useSocket = () => {
  const context = useContext(SocketContext);
  if (!context) {
    throw new Error('useSocket must be used within a SocketProvider');
  }
  return context;
};

export const SocketProvider = ({ children }) => {
  const [socket, setSocket] = useState(null);
  const [onlineUsers, setOnlineUsers] = useState(new Set());
  const [typingUsers, setTypingUsers] = useState(new Map());
  const { user } = useAuth();

  useEffect(() => {
    if (user) {
      // Initialize socket connection
      const newSocket = io('http://localhost:8000', {
        auth: {
          token: localStorage.getItem('access_token'),
        },
      });

      newSocket.on('connect', () => {
        console.log('Connected to server');
        toast.success('Connected to chat server');
      });

      newSocket.on('disconnect', () => {
        console.log('Disconnected from server');
        toast.error('Disconnected from chat server');
      });

      // Handle incoming messages
      newSocket.on('new_message', (message) => {
        // This will be handled by the chat component
        window.dispatchEvent(new CustomEvent('new_message', { detail: message }));
      });

      // Handle typing indicators
      newSocket.on('typing_start', (data) => {
        setTypingUsers(prev => new Map(prev.set(data.user_id, data.username)));
      });

      newSocket.on('typing_stop', (data) => {
        setTypingUsers(prev => {
          const newMap = new Map(prev);
          newMap.delete(data.user_id);
          return newMap;
        });
      });

      // Handle online presence
      newSocket.on('user_online', (userId) => {
        setOnlineUsers(prev => new Set(prev).add(userId));
      });

      newSocket.on('user_offline', (userId) => {
        setOnlineUsers(prev => {
          const newSet = new Set(prev);
          newSet.delete(userId);
          return newSet;
        });
      });

      setSocket(newSocket);

      return () => {
        newSocket.close();
      };
    }
  }, [user]);

  const joinConversation = (conversationId) => {
    if (socket) {
      socket.emit('join_conversation', { conversation_id: conversationId });
    }
  };

  const leaveConversation = (conversationId) => {
    if (socket) {
      socket.emit('leave_conversation', { conversation_id: conversationId });
    }
  };

  const sendMessage = (conversationId, content, messageType = 'text') => {
    if (socket) {
      socket.emit('send_message', {
        conversation_id: conversationId,
        content,
        message_type: messageType,
      });
    }
  };

  const startTyping = (conversationId) => {
    if (socket) {
      socket.emit('typing_start', { conversation_id: conversationId });
    }
  };

  const stopTyping = (conversationId) => {
    if (socket) {
      socket.emit('typing_stop', { conversation_id: conversationId });
    }
  };

  const markAsRead = (conversationId) => {
    if (socket) {
      socket.emit('mark_read', { conversation_id: conversationId });
    }
  };

  const value = {
    socket,
    onlineUsers,
    typingUsers,
    joinConversation,
    leaveConversation,
    sendMessage,
    startTyping,
    stopTyping,
    markAsRead,
  };

  return <SocketContext.Provider value={value}>{children}</SocketContext.Provider>;
};
