// src/services/api.js
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

class ApiService {
  constructor() {
    this.baseURL = API_BASE_URL;
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 30000);

    const useForm = options.body instanceof URLSearchParams;
    const headers = {
      ...(useForm
        ? { 'Content-Type': 'application/x-www-form-urlencoded' }
        : { 'Content-Type': 'application/json' }),
      ...options.headers,
    };
    const token = localStorage.getItem('token');
    if (token) headers.Authorization = `Bearer ${token}`;

    const body =
      useForm
        ? options.body
        : options.body && typeof options.body !== 'string'
        ? JSON.stringify(options.body)
        : options.body;
    const config = { ...options, headers, body, signal: controller.signal };

    console.log('API запрос:', url, config);
    try {
      const response = await fetch(url, config);
      console.log('HTTP status:', response.status);
      const text = await response.text();
      let data = {};
      try { data = text ? JSON.parse(text) : {}; } catch { data = { raw: text }; }

      if (!response.ok) {
        console.error('API ошибка:', response.status, data);
        if (response.status === 401 || data.detail === 'Not authenticated') {
          localStorage.removeItem('token');
          throw new Error('Необходима авторизация');
        }
        throw new Error(data.detail || `HTTP error! status: ${response.status}`);
      }

      console.log('API ответ:', data);
      return data;
    } catch (e) {
      console.error('Fetch failed:', e);
      throw e;
    } finally {
      clearTimeout(timeout);
    }
  }

  get(endpoint) {
    return this.request(endpoint, { method: 'GET' });
  }
  post(endpoint, body, options = {}) {
    return this.request(endpoint, { method: 'POST', body, ...options });
  }
  put(endpoint, body, options = {}) {
    return this.request(endpoint, { method: 'PUT', body, ...options });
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
    });
    if (data.access_token) localStorage.setItem('token', data.access_token);
    return data;
  },
  register(userData) {
    return apiService.post('/api/auth/register', userData);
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
  getMySessions() {
    return apiService.get('/api/training/sessions');
  },
  getSessionHistory(sessionId) {
    if (!sessionId) throw new Error('Session ID is required');
    return apiService.get(`/api/training/sessions/${sessionId}`);
  },
  startSession(scenarioId) {
    if (!scenarioId) throw new Error('Scenario ID is required');
    return apiService.post('/api/training/start', { scenario_id: Number(scenarioId) });
  },
  sendMessage(sessionId, message) {
    if (!sessionId) throw new Error('Session ID is required');
    if (!message) throw new Error('Message is required');
    return apiService.post(`/api/training/chat/${sessionId}`, { message });
  },
  requestHint(sessionId) {
    if (!sessionId) throw new Error('Session ID is required');
    return apiService.post(`/api/training/sessions/${sessionId}/hint`, { session_id: Number(sessionId) });
  },
  requestEvaluation(sessionId) {
    if (!sessionId) throw new Error('Session ID is required');
    return apiService.post(`/api/training/sessions/${sessionId}/evaluation`, { session_id: Number(sessionId) });
  },
  completeSession(sessionId, score, feedback = null) {
    if (!sessionId) throw new Error('Session ID is required');
    return apiService.put(`/api/training/sessions/${sessionId}/complete`, { score, feedback });
  },
};

// Admin Service
export const adminService = {
  getUsers() {
    return apiService.get('/api/admin/users');
  },
  updateUserRole(userId, role) {
    return apiService.put(`/api/admin/users/${userId}/role?role=${role}`);
  },
  deleteUser(userId) {
    return apiService.delete(`/api/admin/users/${userId}`);
  },
  getScenarios() {
    return apiService.get('/api/admin/scenarios');
  },
  createScenario(scenarioData) {
    return apiService.post('/api/admin/scenarios', scenarioData);
  },
  deleteScenario(scenarioId) {
    return apiService.delete(`/api/admin/scenarios/${scenarioId}`);
  },
  async getDashboard() {
    try {
      const [users, scenarios] = await Promise.all([
        this.getUsers().catch(() => []),
        this.getScenarios().catch(() => []),
      ]);
      return {
        stats: {
          totalUsers: Array.isArray(users) ? users.length : 0,
          totalScenarios: Array.isArray(scenarios) ? scenarios.length : 0,
          activeSessions: 0,
        },
      };
    } catch {
      return { stats: { totalUsers: 0, totalScenarios: 0, activeSessions: 0 } };
    }
  },
};

export default apiService;
