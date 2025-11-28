import { get } from 'svelte/store';
import { auth } from './stores/auth.js';

const API_BASE = '/api';

// Helper function to make authenticated requests
async function fetchApi(endpoint, options = {}) {
  const authState = get(auth);
  
  const headers = {
    'Content-Type': 'application/json',
    ...options.headers
  };
  
  if (authState.token) {
    headers['Authorization'] = `Bearer ${authState.token}`;
  }
  
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers
  });
  
  if (!response.ok) {
    let errorMessage = `HTTP ${response.status}`;
    try {
      const errorData = await response.json();
      if (errorData.detail) {
        if (typeof errorData.detail === 'string') {
          errorMessage = errorData.detail;
        } else if (Array.isArray(errorData.detail)) {
          // Validation errors from Pydantic
          errorMessage = errorData.detail.map(e => e.msg || e.message || JSON.stringify(e)).join(', ');
        } else {
          errorMessage = JSON.stringify(errorData.detail);
        }
      }
    } catch (e) {
      // Response wasn't JSON
    }
    throw new Error(errorMessage);
  }
  
  return response.json();
}

// Auth API
export const authApi = {
  login: (username, password) => 
    fetchApi('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password })
    }),
  
  register: (username, email, password, preferred_language = 'en') =>
    fetchApi('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ username, email, password, preferred_language })
    }),
  
  me: () => fetchApi('/auth/me'),
  
  updateLanguage: (language) =>
    fetchApi(`/auth/language?language=${language}`, { method: 'PUT' })
};

// Device API
export const deviceApi = {
  connect: (device_id) =>
    fetchApi('/devices/connect', {
      method: 'POST',
      body: JSON.stringify({ device_id })
    }),
  
  list: () => fetchApi('/devices'),
  
  get: (device_id) => fetchApi(`/devices/${device_id}`)
};

// Statistics API
export const statsApi = {
  current: (device_id) => fetchApi(`/statistics/${device_id}/current`),
  
  chart: (device_id, time_range = 'minute') =>
    fetchApi(`/statistics/${device_id}/chart?time_range=${time_range}`)
};

// Events API
export const eventsApi = {
  recent: (device_id, limit = 20) =>
    fetchApi(`/events/${device_id}/recent?limit=${limit}`)
};

// Reports API
export const reportsApi = {
  generate: (device_id, time_range = 'hour') =>
    fetchApi(`/reports/${device_id}/generate`, {
      method: 'POST',
      body: JSON.stringify({ time_range })
    })
};

// Simulation API
export const simulationApi = {
  start: (device_id) =>
    fetchApi(`/simulation/${device_id}/start`, { method: 'POST' }),
  
  stop: (device_id) =>
    fetchApi(`/simulation/${device_id}/stop`, { method: 'POST' }),
  
  event: (device_id) =>
    fetchApi(`/simulation/${device_id}/event`, { method: 'POST' })
};