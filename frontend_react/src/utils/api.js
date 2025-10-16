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
          const response = await axios.post(`${API_BASE_URL}/token/refresh/`, {
            refresh: refreshToken,
          });

          const { access } = response.data;
          localStorage.setItem('access_token', access);
          originalRequest.headers.Authorization = `Bearer ${access}`;

          return api(originalRequest);
        }
      } catch (refreshError) {
        // Refresh failed, redirect to login
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (email, password) => api.post('/auth/login/', { email, password }),
  register: (userData) => api.post('/auth/register/', userData),
  getProfile: () => api.get('/auth/profile/'),
  updateProfile: (userData) => api.patch('/auth/profile/', userData),
  changePassword: (passwordData) => api.post('/auth/change-password/', passwordData),
  refreshToken: (refresh) => api.post('/token/refresh/', { refresh }),
  getStats: () => api.get('/auth/stats/'),
};

// Profiles API
export const profilesAPI = {
  getProfile: (userId) => api.get(`/profiles/user/${userId}/`),
  updateProfile: (profileData) => api.patch('/profiles/me/', profileData),
  follow: (userId) => api.post('/profiles/follow/', { user_id: userId }),
  unfollow: (userId) => api.delete(`/profiles/unfollow/${userId}/`),
  getFollowers: (userId) => api.get(`/profiles/followers/${userId}/`),
  getFollowing: (userId) => api.get(`/profiles/following/${userId}/`),
  searchUsers: (query) => api.post('/profiles/search/', { query }),
  getSuggestions: (query) => api.get(`/profiles/suggestions/?q=${query}`),
  isFollowing: (userId) => api.get(`/profiles/is-following/${userId}/`),
};

// Posts API
export const postsAPI = {
  getPosts: (params) => api.get('/posts/', { params }),
  getPost: (postId) => api.get(`/posts/${postId}/`),
  createPost: (postData) => api.post('/posts/', postData),
  deletePost: (postId) => api.delete(`/posts/${postId}/`),
  likePost: (postId) => api.post(`/posts/${postId}/like/`),
  unlikePost: (postId) => api.delete(`/posts/${postId}/unlike/`),
  sharePost: (postId) => api.post(`/posts/${postId}/share/`),
  getComments: (postId) => api.get(`/posts/${postId}/comments/`),
  createComment: (postId, commentData) => api.post(`/posts/${postId}/comments/`, commentData),
  searchPosts: (query) => api.post('/posts/search/', { query }),
  getTrending: () => api.get('/posts/trending/'),
  getUserPosts: (userId) => api.get(`/posts/user/${userId}/`),
  getFeedWithAds: (params) => api.get('/posts/feed-with-ads/', { params }),
};

// Messaging API
export const messagingAPI = {
  getChats: () => api.get('/messaging/chats/'),
  getChat: (chatId) => api.get(`/messaging/chats/${chatId}/`),
  getMessages: (chatId) => api.get(`/messaging/chats/${chatId}/messages/`),
  sendMessage: (chatId, messageData) => api.post(`/messaging/chats/${chatId}/messages/`, messageData),
  startChat: (userId) => api.post(`/messaging/start-chat/${userId}/`),
  markMessagesRead: (chatId, messageIds) => api.post(`/messaging/chats/${chatId}/mark-read/`, { message_ids: messageIds }),
  setTyping: (chatId, isTyping) => api.post(`/messaging/chats/${chatId}/typing/`, { is_typing: isTyping }),
  getTypingIndicators: (chatId) => api.get(`/messaging/chats/${chatId}/typing-indicators/`),
  deleteChat: (chatId) => api.delete(`/messaging/chats/${chatId}/delete/`),
  getStats: () => api.get('/messaging/stats/'),
};

// Notifications API
export const notificationsAPI = {
  getNotifications: (params) => api.get('/notifications/', { params }),
  getNotification: (notificationId) => api.get(`/notifications/${notificationId}/`),
  markRead: (notificationId) => api.post(`/notifications/${notificationId}/mark-read/`),
  markAllRead: () => api.post('/notifications/mark-all-read/'),
  getUnreadCount: () => api.get('/notifications/unread-count/'),
  getStats: () => api.get('/notifications/stats/'),
  clearOld: () => api.delete('/notifications/clear-old/'),
  search: (query) => api.get(`/notifications/search/?q=${query}`),
};

// XP System API
export const xpAPI = {
  getLogs: (params) => api.get('/xp/logs/', { params }),
  getLeaderboard: () => api.get('/xp/leaderboard/'),
  getStats: () => api.get('/xp/stats/'),
  getDailyBreakdown: () => api.get('/xp/daily-breakdown/'),
  getWeeklyChart: () => api.get('/xp/weekly-chart/'),
  getLevelProgress: () => api.get('/xp/level-progress/'),
  addXP: (xpData) => api.post('/xp/add/', xpData),
};

// Ads API
export const adsAPI = {
  getAds: () => api.get('/ads/'),
  getRandomAd: () => api.get('/ads/random/'),
  recordImpression: (adId) => api.post(`/ads/${adId}/impression/`),
  recordClick: (adId) => api.post(`/ads/${adId}/click/`),
  getStats: () => api.get('/ads/stats/'),
  getClicks: () => api.get('/ads/clicks/'),
};

// Frontend API
export const frontendAPI = {
  getSettings: () => api.get('/frontend/settings/'),
  updateSettings: (settings) => api.patch('/frontend/settings/', settings),
  getSearchHistory: () => api.get('/frontend/search-history/'),
  clearSearchHistory: () => api.post('/frontend/search-history/clear/'),
  saveFeedCache: (cacheData) => api.post('/frontend/cache/save/', cacheData),
  getFeedCache: (cacheKey) => api.get(`/frontend/cache/${cacheKey}/`),
  clearFeedCache: () => api.delete('/frontend/cache/clear/'),
  getAppStats: () => api.get('/frontend/stats/'),
  cleanupOldData: () => api.post('/frontend/cleanup/'),
};

export default api;