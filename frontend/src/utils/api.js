import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        const response = await axios.post(`${API_URL}/auth/token/refresh/`, {
          refresh: refreshToken,
        });

        const { access } = response.data;
        localStorage.setItem('access_token', access);

        originalRequest.headers.Authorization = `Bearer ${access}`;
        return axios(originalRequest);
      } catch (refreshError) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

export default api;

// Auth APIs
export const authAPI = {
  login: (credentials) => api.post('/auth/login/', credentials),
  register: (userData) => api.post('/auth/register/', userData),
  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  },
};

// Profile APIs
export const profileAPI = {
  getMe: () => api.get('/profiles/me/'),
  update: (data) => api.put('/profiles/update_profile/', data),
  follow: (id) => api.post(`/profiles/${id}/follow/`),
  unfollow: (id) => api.post(`/profiles/${id}/unfollow/`),
};

// Post APIs
export const postAPI = {
  getAll: (page = 1) => api.get(`/posts/?page=${page}`),
  create: (data) => api.post('/posts/', data, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
  like: (id) => api.post(`/posts/${id}/like/`),
  unlike: (id) => api.post(`/posts/${id}/unlike/`),
  comment: (id, text) => api.post(`/posts/${id}/comment/`, { text }),
  getComments: (id) => api.get(`/posts/${id}/comments/`),
};

// Message APIs
export const messageAPI = {
  getConversations: () => api.get('/messages/conversations/'),
  getMessages: (userId) => api.get(`/messages/?receiver_id=${userId}`),
  send: (data) => api.post('/messages/', data),
};

// Notification APIs
export const notificationAPI = {
  getAll: () => api.get('/notifications/'),
  markRead: (id) => api.post(`/notifications/${id}/mark_read/`),
  clearAll: () => api.post('/notifications/clear_all/'),
};

// Search API
export const searchAPI = {
  search: (query) => api.get(`/search/?q=${query}`),
};

// Leaderboard API
export const leaderboardAPI = {
  get: () => api.get('/leaderboard/'),
};

// Analytics API
export const analyticsAPI = {
  get: () => api.get('/analytics/'),
};

// Settings API
export const settingsAPI = {
  get: () => api.get('/settings/me/'),
  update: (data) => api.put('/settings/update_settings/', data),
};

// Ad API
export const adAPI = {
  getAll: () => api.get('/ads/'),
  click: (id) => api.post(`/ads/${id}/click/`),
};
