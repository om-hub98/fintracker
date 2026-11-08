import axios from 'axios';

// FinTracker API Base Client
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

export const CURRENT_USER_STORAGE_KEY = 'fintracker_user_id';

export const getStoredUserId = (): string => {
  return localStorage.getItem(CURRENT_USER_STORAGE_KEY) || 'demo-user-1';
};

export const setStoredUserId = (userId: string): void => {
  localStorage.setItem(CURRENT_USER_STORAGE_KEY, userId);
  window.dispatchEvent(new Event('user_id_changed'));
};

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Dynamic interceptor to automatically pass the current active user ID
apiClient.interceptors.request.use((config) => {
  const userId = getStoredUserId();
  if (userId) {
    config.headers['X-User-Id'] = userId;
  }
  return config;
});

