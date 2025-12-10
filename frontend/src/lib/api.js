import { get } from 'svelte/store';
import { auth } from './stores/auth.js';

// CHANGED: We now look for the environment variable first
const BASE_URL = import.meta.env.VITE_API_URL || ''; 
const API_BASE = `${BASE_URL}/api`;

// Helper function to make authenticated requests
async function fetchApi(endpoint, options = {}) {
// ... rest of the file stays exactly the same ...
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
  connect: (device_id, broker_ip = null, name = null) =>
    fetchApi('/devices/connect', {
      method: 'POST',
      body: JSON.stringify({ device_id, broker_ip, name })
    }),
  
  list: () => fetchApi('/devices'),
  
  get: async (device_id) => {
    const devices = await fetchApi('/devices');
    return devices.find(d => d.device_id === device_id) || null;
  }
};

// Statistics API
export const statsApi = {
  current: (device_id) => fetchApi(`/statistics/${device_id}/current`),
  
  chart: (device_id, time_range = 'minute', start = null, end = null) => {
    let url = `/statistics/${device_id}/chart?time_range=${time_range}`;
    if (start && end) {
      url += `&start=${start}&end=${end}`;
    }
    return fetchApi(url);
  }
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
