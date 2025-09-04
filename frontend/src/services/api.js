// src/api.js

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

class ApiService {
  constructor() {
    this.baseURL = API_BASE_URL;
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;

    // Определяем, используем ли FormData
    const useForm = options.body instanceof FormData;

    // Заголовки: для JSON и для FormData
    const headers = {
      ...(
        useForm
          ? { ...options.headers }
          : { 'Content-Type': 'application/json', ...options.headers }
      ),
    };

    // Добавляем токен, если он есть
    const token = localStorage.getItem('token');
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }

    const config = {
      ...options,
      headers,
    };

    try {
      const response = await fetch(url, config);

      if (response.status === 204) {
        // Нет контента
        return null;
      }

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        if (response.status === 401) {
          localStorage.removeItem('token');
          window.location.href = '/login';
          return;
        }
        throw new Error(data.detail || `HTTP error! status: ${response.status}`);
      }

      return data;
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  }

  get(endpoint) {
    return this.request(endpoint, { method: 'GET' });
  }

  post(endpoint, body, options = {}) {
    return this.request(endpoint, {
      method: 'POST',
      body,
      ...options,
    });
  }

  put(endpoint, body, options = {}) {
    return this.request(endpoint, {
      method: 'PUT',
      body,
      ...options,
    });
  }

  delete(endpoint) {
    return this.request(endpoint, { method: 'DELETE' });
  }
}

const apiService = new ApiService();

// Auth Service
export const authService = {
  async login(credentials) {
    const formData = new URLSearchParams();
    formData.append('username', credentials.username);
    formData.append('password', credentials.password);

    const data = await apiService.request('/api/auth/login', {
      method: 'POST',
      body: formData,
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });

    if (data && data.access_token) {
      localStorage.setItem('token', data.access_token);
    }

    return data;
  },

  register(userData) {
    return apiService.post(
      '/api/auth/register',
      JSON.stringify(userData),
      { headers: { 'Content-Type': 'application/json' } }
    );
  },

  getCurrentUser() {
    return apiService.get('/api/auth/me');
  },
};

// Scenario Service
export const scenarioService = {
  getScenarios() {
    return apiService.get('/api/scenarios/');
  },
  getScenario(id) {
    return apiService.get(`/api/scenarios/${id}`);
  },
};

// Training Service
export const trainingService = {
  startSession(scenarioId) {
    return apiService.post(
      '/api/training/start',
      JSON.stringify({ scenario_id: scenarioId }),
      { headers: { 'Content-Type': 'application/json' } }
    );
  },

  completeSession(sessionId, score, feedback = null) {
    return apiService.put(
      `/api/training/sessions/${sessionId}/complete`,
      JSON.stringify({ score, feedback }),
      { headers: { 'Content-Type': 'application/json' } }
    );
  },

  sendMessage(sessionId, message) {
    return apiService.post(
      `/api/training/chat/${sessionId}`,
      JSON.stringify({ message }),
      { headers: { 'Content-Type': 'application/json' } }
    );
  },
};

// Admin Service
export const adminService = {
  getUsers() {
    return apiService.get('/api/admin/users');
  },

  updateUserRole(userId, role) {
    return apiService.put(
      `/api/admin/users/${userId}/role?role=${role}`,
      null
    );
  },

  deleteUser(userId) {
    return apiService.delete(`/api/admin/users/${userId}`);
  },

  getScenarios() {
    return apiService.get('/api/admin/scenarios');
  },

  createScenario(scenarioData) {
    return apiService.post(
      '/api/admin/scenarios',
      JSON.stringify(scenarioData),
      { headers: { 'Content-Type': 'application/json' } }
    );
  },

  deleteScenario(scenarioId) {
    return apiService.delete(`/api/admin/scenarios/${scenarioId}`);
  },
};

export default apiService;

