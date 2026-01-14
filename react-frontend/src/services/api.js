import axios from 'axios';

const API_BASE = 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000, // 10 second timeout
});

// Add request interceptor for debugging
api.interceptors.request.use(request => {
  console.log('Starting request:', request.method.toUpperCase(), request.url);
  return request;
});

// Add response interceptor for debugging
api.interceptors.response.use(
  response => {
    console.log('Response received:', response.status, response.config.url);
    return response;
  },
  error => {
    console.error('API Error:', error.message);
    if (error.response) {
      console.error('Response status:', error.response.status);
      console.error('Response data:', error.response.data);
    }
    return Promise.reject(error);
  }
);

// Health check
export const checkHealth = () =>
  axios.get('http://localhost:8000/health', { timeout: 5000 });

export const predictFight = (fighter1, fighter2) =>
  api.post('/predict', { fighter1, fighter2 });

export const getPredictionHistory = (skip = 0, limit = 50) =>
  api.get('/predictions/history', { params: { skip, limit } });

export const getPredictionStats = () =>
  api.get('/predictions/stats');

export const listFighters = (skip = 0, limit = 100) =>
  api.get('/fighters', { params: { skip, limit } });

export const searchFighters = (query) =>
  api.get('/fighters/search', { params: { q: query } });

export const getFighterStats = (fighterName) =>
  api.get(`/fighters/${fighterName}`);

export const getModelsInfo = () =>
  api.get('/models');

export const getModelPerformance = () =>
  api.get('/models/performance');

export const getWeightClasses = () =>
  api.get('/weight-classes');

export const getFightersByWeightClass = (weightClass, skip = 0, limit = 100) =>
  api.get(`/weight-classes/${weightClass}/fighters`, { params: { skip, limit } });

export default api;
