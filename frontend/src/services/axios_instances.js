import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:3001';

const api = axios.create({
  baseURL: API_BASE_URL.replace(/\/$/, ''),
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

// Attach Bearer token from localStorage on every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_access_token');
  if (token) {
    config.headers['Authorization'] = `Bearer ${token}`;
  }
  return config;
});

const url = (service, path = '') => `/api/${service}${path}`;

export async function get(service, path = '/', params) {
  const response = await api.get(url(service, path), { params });
  return response.data;
}

export async function post(service, path, body) {
  const response = await api.post(url(service, path), body);
  return response.data;
}

export async function put(service, path, body) {
  const response = await api.put(url(service, path), body);
  return response.data;
}

export { api };



