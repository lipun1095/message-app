import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
          const response = await axios.post(`${API_BASE_URL}/auth/refresh/`, {
            refresh: refreshToken,
          });

          const { access } = response.data;
          localStorage.setItem('access_token', access);

          // Retry the original request
          originalRequest.headers.Authorization = `Bearer ${access}`;
          return api(originalRequest);
        }
      } catch (refreshError) {
        // Refresh failed, logout user
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: async (username, password) => {
    const response = await api.post('/auth/login/', { username, password });
    return response.data;
  },

  register: async (userData) => {
    const response = await api.post('/auth/register/', userData);
    return response.data;
  },

  logout: async () => {
    const refreshToken = localStorage.getItem('refresh_token');
    const response = await api.post('/auth/logout/', { refresh_token: refreshToken });
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    return response.data;
  },

  getProfile: async () => {
    const response = await api.get('/auth/profile/');
    return response.data;
  },

  updateProfile: async (userData) => {
    const response = await api.put('/auth/profile/', userData);
    return response.data;
  },
};

// Users API
export const usersAPI = {
  search: async (query) => {
    const response = await api.get(`/auth/search/?q=${query}`);
    return response.data;
  },

  getProfile: async (userId) => {
    const response = await api.get(`/auth/profile/${userId}/`);
    return response.data;
  },

  getContacts: async () => {
    const response = await api.get('/auth/contacts/');
    return response.data;
  },

  addContact: async (contactId) => {
    const response = await api.post('/auth/contacts/', { contact: contactId });
    return response.data;
  },

  removeContact: async (contactId) => {
    const response = await api.delete(`/auth/contacts/${contactId}/`);
    return response.data;
  },

  blockUser: async (userId) => {
    const response = await api.post('/auth/block/', { blocked: userId });
    return response.data;
  },

  unblockUser: async (userId) => {
    const response = await api.delete(`/auth/unblock/${userId}/`);
    return response.data;
  },

  getBlockedUsers: async () => {
    const response = await api.get('/auth/blocked/');
    return response.data;
  },
};

// Chat API
export const chatAPI = {
  getConversations: async () => {
    const response = await api.get('/chat/');
    return response.data;
  },

  getConversation: async (conversationId) => {
    const response = await api.get(`/chat/${conversationId}/`);
    return response.data;
  },

  createConversation: async (conversationData) => {
    const response = await api.post('/chat/', conversationData);
    return response.data;
  },

  getMessages: async (conversationId, page = 1) => {
    const response = await api.get(`/chat/${conversationId}/messages/?page=${page}`);
    return response.data;
  },

  sendMessage: async (conversationId, messageData) => {
    const response = await api.post(`/chat/${conversationId}/messages/create/`, messageData);
    return response.data;
  },

  markAsRead: async (conversationId) => {
    const response = await api.post(`/chat/${conversationId}/read/`);
    return response.data;
  },

  addParticipant: async (conversationId, userId) => {
    const response = await api.post(`/chat/${conversationId}/add-participant/`, { user_id: userId });
    return response.data;
  },

  removeParticipant: async (conversationId, userId) => {
    const response = await api.post(`/chat/${conversationId}/remove-participant/${userId}/`);
    return response.data;
  },
};

export default api;
