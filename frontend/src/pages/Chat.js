import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  Grid,
  Paper,
  TextField,
  Button,
  Typography,
  List,
  ListItem,
  ListItemText,
  ListItemAvatar,
  Avatar,
  Divider,
  IconButton,
  Fab,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Badge,
} from '@mui/material';
import {
  Send as SendIcon,
  Search as SearchIcon,
  Add as AddIcon,
  Person as PersonIcon,
  Group as GroupIcon,
  Chat as ChatIcon,
} from '@mui/icons-material';
import { useSocket } from '../contexts/SocketContext';
import { chatAPI, usersAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import toast from 'react-hot-toast';

const Chat = () => {
  const { user } = useAuth();
  const [conversations, setConversations] = useState([]);
  const [selectedConversation, setSelectedConversation] = useState(null);
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [loading, setLoading] = useState(true);
  const [messageLoading, setMessageLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [newConversationOpen, setNewConversationOpen] = useState(false);
  const [searchResults, setSearchResults] = useState([]);
  const [selectedUser, setSelectedUser] = useState(null);
  
  const { 
    socket, 
    joinConversation, 
    leaveConversation, 
    sendMessage, 
    startTyping, 
    stopTyping,
    typingUsers 
  } = useSocket();
  
  const messagesEndRef = useRef(null);
  const typingTimeoutRef = useRef(null);

  useEffect(() => {
    loadConversations();
    
    // Listen for new messages
    const handleNewMessage = (event) => {
      const message = event.detail;
      if (selectedConversation && message.conversation === selectedConversation.id) {
        setMessages(prev => [...prev, message]);
        scrollToBottom();
      }
      updateConversationLastMessage(message);
    };

    window.addEventListener('new_message', handleNewMessage);
    return () => window.removeEventListener('new_message', handleNewMessage);
  }, [selectedConversation]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const loadConversations = async () => {
    try {
      const data = await chatAPI.getConversations();
      // Ensure data is an array - handle different response formats
      const conversationsArray = Array.isArray(data) ? data : (data.results || data.data || []);
      setConversations(conversationsArray);
      if (conversationsArray.length > 0 && !selectedConversation) {
        selectConversation(conversationsArray[0]);
      }
    } catch (error) {
      console.error('Failed to load conversations:', error);
      toast.error('Failed to load conversations');
      setConversations([]); // Set to empty array on error
    } finally {
      setLoading(false);
    }
  };

  const selectConversation = async (conversation) => {
    // Leave previous conversation
    if (selectedConversation) {
      leaveConversation(selectedConversation.id);
    }

    setSelectedConversation(conversation);
    joinConversation(conversation.id);
    loadMessages(conversation.id);
    
    // Mark as read and update unread count
    try {
      await chatAPI.markAsRead(conversation.id);
      // Update the conversation in the list to show 0 unread messages
      setConversations(prev => 
        prev.map(conv => 
          conv.id === conversation.id 
            ? { ...conv, unread_count: 0 }
            : conv
        )
      );
    } catch (error) {
      console.error('Failed to mark messages as read:', error);
    }
  };

  const loadMessages = async (conversationId) => {
    setMessageLoading(true);
    try {
      const data = await chatAPI.getMessages(conversationId);
      // Ensure messages is an array - handle different response formats
      const messagesArray = Array.isArray(data) ? data : (data.results || data.data || []);
      setMessages(messagesArray);
    } catch (error) {
      console.error('Failed to load messages:', error);
      toast.error('Failed to load messages');
      setMessages([]); // Set to empty array on error
    } finally {
      setMessageLoading(false);
    }
  };

  const updateConversationLastMessage = (message) => {
    setConversations(prev => 
      prev.map(conv => {
        if (conv.id === message.conversation) {
          // Increment unread count if this conversation is not currently selected
          const shouldIncrementUnread = selectedConversation?.id !== message.conversation;
          return {
            ...conv, 
            last_message: message, 
            updated_at: message.timestamp,
            unread_count: shouldIncrementUnread ? (conv.unread_count || 0) + 1 : conv.unread_count
          };
        }
        return conv;
      }).sort((a, b) => new Date(b.updated_at) - new Date(a.updated_at))
    );
  };

  const handleSendMessage = async () => {
    if (!newMessage.trim() || !selectedConversation) {
      console.log('Cannot send message:', { 
        hasMessage: !!newMessage.trim(), 
        hasConversation: !!selectedConversation,
        conversationId: selectedConversation?.id 
      });
      return;
    }

    const messageContent = newMessage.trim();
    setNewMessage('');

    try {
      console.log('Sending message to conversation:', selectedConversation.id);
      
      // Send via WebSocket for real-time delivery
      sendMessage(selectedConversation.id, messageContent);
      
      // Also send via API to ensure persistence
      const response = await chatAPI.sendMessage(selectedConversation.id, {
        content: messageContent,
        message_type: 'text',
      });
      
      console.log('Message sent successfully:', response);
      
    } catch (error) {
      console.error('Failed to send message:', error);
      toast.error('Failed to send message: ' + (error.response?.data?.error || error.message));
      setNewMessage(messageContent); // Restore message on failure
    }
  };

  const handleTyping = (value) => {
    setNewMessage(value);
    
    if (selectedConversation) {
      startTyping(selectedConversation.id);
      
      // Clear existing timeout
      if (typingTimeoutRef.current) {
        clearTimeout(typingTimeoutRef.current);
      }
      
      // Stop typing after 1 second of inactivity
      typingTimeoutRef.current = setTimeout(() => {
        stopTyping(selectedConversation.id);
      }, 1000);
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const searchUsers = async () => {
    if (!searchQuery.trim()) return;
    
    try {
      const data = await usersAPI.search(searchQuery);
      // Handle paginated response - extract results array
      const results = Array.isArray(data) ? data : (data.results || []);
      setSearchResults(results);
    } catch (error) {
      console.error('Search error:', error);
      toast.error('Failed to search users');
    }
  };

  const createNewConversation = async () => {
    if (!selectedUser) return;

    try {
      console.log('Creating conversation with user:', selectedUser);
      
      const conversation = await chatAPI.createConversation({
        name: selectedUser.username,
        conversation_type: 'direct',
        participant_ids: [selectedUser.id],
      });
      
      console.log('Conversation created:', conversation);
      
      setConversations(prev => [conversation, ...prev]);
      selectConversation(conversation);
      setNewConversationOpen(false);
      setSelectedUser(null);
      setSearchQuery('');
      setSearchResults([]);
      toast.success('Conversation created!');
    } catch (error) {
      console.error('Conversation creation error:', error);
      toast.error('Failed to create conversation: ' + (error.response?.data?.error || error.message));
    }
  };

  const handleCloseNewConversationDialog = () => {
    setNewConversationOpen(false);
    setSearchQuery('');
    setSearchResults([]);
    setSelectedUser(null);
  };

  const getConversationName = (conversation) => {
    if (conversation.name) return conversation.name;
    
    // For direct messages, show the other participant's full name
    const otherParticipant = conversation.participants_details?.find(
      p => p.user_details?.id !== user?.id
    );
    
    const userDetails = otherParticipant?.user_details;
    if (userDetails) {
      const fullName = `${userDetails.first_name || ''} ${userDetails.last_name || ''}`.trim();
      return fullName || userDetails.username || 'Unknown User';
    }
    
    return 'Unknown User';
  };

  const isUserTyping = () => {
    if (!selectedConversation) return false;
    
    return Array.from(typingUsers.values()).some(username => 
      username !== user?.username
    );
  };

  return (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <Grid container sx={{ flex: 1, height: '100%' }}>
        {/* Conversations List */}
        <Grid item xs={12} md={4} sx={{ borderRight: 1, borderColor: 'divider' }}>
          <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
            <Box sx={{ display: 'flex', gap: 1, mb: 1 }}>
              <TextField
                fullWidth
                size="small"
                placeholder="Search conversations..."
                InputProps={{
                  startAdornment: <SearchIcon sx={{ mr: 1, color: 'action.active' }} />,
                }}
              />
              <Button
                variant="contained"
                onClick={() => setNewConversationOpen(true)}
                sx={{ minWidth: '48px', px: 1 }}
              >
                <AddIcon />
              </Button>
            </Box>
          </Box>
          
          <Box sx={{ overflow: 'auto', height: 'calc(100% - 73px)' }}>
            {loading ? (
              <Box sx={{ p: 2, textAlign: 'center' }}>Loading...</Box>
            ) : (
              <List>
                {Array.isArray(conversations) && conversations.map((conversation) => (
                  <ListItem
                    key={conversation.id}
                    button
                    selected={selectedConversation?.id === conversation.id}
                    onClick={() => selectConversation(conversation)}
                    sx={{ position: 'relative' }}
                  >
                    <ListItemAvatar>
                      <Avatar>
                        {conversation.conversation_type === 'group' ? (
                          <GroupIcon />
                        ) : (
                          <PersonIcon />
                        )}
                      </Avatar>
                    </ListItemAvatar>
                    <ListItemText
                      primary={getConversationName(conversation)}
                      secondary={conversation.last_message?.decrypted_content || conversation.last_message?.content || 'No messages yet'}
                      secondaryTypographyProps={{
                        noWrap: true,
                        sx: { maxWidth: '200px' }
                      }}
                    />
                    {conversation.unread_count > 0 && (
                      <Badge
                        badgeContent={conversation.unread_count > 99 ? '99+' : conversation.unread_count}
                        color="primary"
                        sx={{
                          position: 'absolute',
                          right: 16,
                          top: '50%',
                          transform: 'translateY(-50%)',
                        }}
                      />
                    )}
                  </ListItem>
                ))}
                {!loading && conversations.length === 0 && (
                  <Box sx={{ p: 2, textAlign: 'center', color: 'text.secondary' }}>
                    No conversations yet. Create your first conversation!
                  </Box>
                )}
              </List>
            )}
          </Box>
        </Grid>

        {/* Messages Area */}
        <Grid item xs={12} md={8} sx={{ display: 'flex', flexDirection: 'column' }}>
          {selectedConversation ? (
            <>
              {/* Header */}
              <Box sx={{ p: 2, borderBottom: 1, borderColor: 'divider' }}>
                <Typography variant="h6">
                  {getConversationName(selectedConversation)}
                </Typography>
                {isUserTyping() && (
                  <Typography variant="body2" color="text.secondary">
                    Someone is typing...
                  </Typography>
                )}
              </Box>

              {/* Messages */}
              <Box sx={{ flex: 1, overflow: 'auto', p: 2 }}>
                {messageLoading ? (
                  <Box sx={{ textAlign: 'center' }}>Loading messages...</Box>
                ) : (
                  <>
                    {Array.isArray(messages) && messages.map((message) => {
                      const isFromCurrentUser = message.sender_details?.username === user?.username;
                      console.log('Message comparison:', {
                        sender: message.sender_details?.username,
                        currentUser: user?.username,
                        isFromCurrentUser,
                        messageId: message.id
                      });
                      
                      return (
                      <Box key={message.id} sx={{ mb: 2 }}>
                        <Typography variant="caption" color="text.secondary">
                          {message.sender_details?.username || 'Unknown User'}
                          {isFromCurrentUser ? ' (You)' : ''}
                        </Typography>
                        <Paper
                          sx={{
                            p: 2,
                            maxWidth: '70%',
                            ml: isFromCurrentUser ? 'auto' : 0,
                            bgcolor: isFromCurrentUser ? 'primary.main' : 'grey.200',
                            color: isFromCurrentUser ? 'white' : 'text.primary',
                          }}
                        >
                          <Typography>{message.decrypted_content || message.content}</Typography>
                        </Paper>
                      </Box>
                      );
                    })}
                    {!messageLoading && messages.length === 0 && (
                      <Box sx={{ textAlign: 'center', color: 'text.secondary', py: 4 }}>
                        No messages yet. Start the conversation!
                      </Box>
                    )}
                    <div ref={messagesEndRef} />
                  </>
                )}
              </Box>

              {/* Message Input */}
              <Box sx={{ p: 2, borderTop: 1, borderColor: 'divider' }}>
                <Box sx={{ display: 'flex', gap: 1 }}>
                  <TextField
                    fullWidth
                    placeholder="Type a message..."
                    value={newMessage}
                    onChange={(e) => handleTyping(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && !e.shiftKey && handleSendMessage()}
                    multiline
                    maxRows={4}
                  />
                  <Button
                    variant="contained"
                    onClick={handleSendMessage}
                    disabled={!newMessage.trim()}
                    endIcon={<SendIcon />}
                  >
                    Send
                  </Button>
                </Box>
              </Box>
            </>
          ) : (
            <Box sx={{ 
              flex: 1, 
              display: 'flex', 
              alignItems: 'center', 
              justifyContent: 'center',
              flexDirection: 'column',
              color: 'text.secondary'
            }}>
              <ChatIcon sx={{ fontSize: 64, mb: 2 }} />
              <Typography variant="h6">Select a conversation to start messaging</Typography>
            </Box>
          )}
        </Grid>
      </Grid>

      {/* New Conversation Dialog */}
      <Dialog open={newConversationOpen} onClose={handleCloseNewConversationDialog} maxWidth="sm" fullWidth>
        <DialogTitle>New Conversation</DialogTitle>
        <DialogContent>
          <TextField
            fullWidth
            label="Search users..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && searchUsers()}
            sx={{ mb: 2 }}
          />
          <Button onClick={searchUsers} variant="outlined" fullWidth disabled={!searchQuery.trim()}>
            Search
          </Button>
          
          {searchResults.length > 0 && (
            <Box sx={{ mt: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                Search Results ({searchResults.length}):
              </Typography>
              <List>
                {searchResults.map((user) => (
                  <ListItem
                    key={user.id}
                    button
                    selected={selectedUser?.id === user.id}
                    onClick={() => setSelectedUser(user)}
                  >
                    <ListItemAvatar>
                      <Avatar src={user.avatar}>
                        {user.username[0]?.toUpperCase()}
                      </Avatar>
                    </ListItemAvatar>
                    <ListItemText 
                      primary={user.username} 
                      secondary={`${user.first_name} ${user.last_name}`.trim() || 'No name provided'} 
                    />
                  </ListItem>
                ))}
              </List>
            </Box>
          )}
          
          {searchQuery && searchResults.length === 0 && (
            <Box sx={{ mt: 2, textAlign: 'center', color: 'text.secondary' }}>
              <Typography>No users found for "{searchQuery}"</Typography>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseNewConversationDialog}>Cancel</Button>
          <Button onClick={createNewConversation} disabled={!selectedUser} variant="contained">
            Create
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default Chat;
