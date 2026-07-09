import { defineStore } from 'pinia';
import api from '../services/api';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    token: localStorage.getItem('access_token') || null,
  }),
  getters: {
    isAuthenticated: (state) => !!state.token,
  },
  actions: {
    async login(email, password) {
      const response = await api.post('/auth/login', { email, password });
      this.token = response.data.access_token;
      localStorage.setItem('access_token', this.token);
    },
    async register(userData) {
      const response = await api.post('/auth/register', userData);
      return response.data;
    },
    logout() {
      this.user = null;
      this.token = null;
      localStorage.removeItem('access_token');
    }
  }
});
