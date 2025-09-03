const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

class ApiService {
  constructor() {
    this.baseURL = API_BASE_URL;
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    // Добавляем токен авторизации если есть
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    try {
      const response = await fetch(url, config);

      if (!response.ok) {
        if (response.status === 401) {
          localStorage.removeItem('token');
          window.location.href = '/login';
          return;
        }

        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  }

  async get(endpoint) {
    return this.request(endpoint);
  }

  async post(endpoint, data) {
    return this.request(endpoint, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async put(endpoint, data) {
    return this.request(endpoint, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async delete(endpoint) {
    return this.request(endpoint, {
      method: 'DELETE',
    });
  }
}

const apiService = new ApiService();

// Auth Service
export const authService = {
  async login(credentials) {
    const formData = new FormData();
    formData.append('username', credentials.username);
    formData.append('password', credentials.password);

    return apiService.request('/api/auth/login', {
      method: 'POST',
      headers: {},
      body: formData,
    });
  },

  async register(userData) {
    return apiService.post('/api/auth/register', userData);
  },

  async getCurrentUser() {
    return apiService.get('/api/auth/me');
  },
};

// Scenario Service
export const scenarioService = {
  async getScenarios() {
    return apiService.get('/api/scenarios/');
  },

  async getScenario(id) {
    return apiService.get(`/api/scenarios/${id}`);
  },

  async getScenarioQuestions(id) {
    return apiService.get(`/api/scenarios/${id}/questions`);
  },
};

// Training Service
export const trainingService = {
  async startSession(scenarioId) {
    return apiService.post('/api/training/sessions/start', null, {
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ scenario_id: scenarioId }),
    });
  },

  async sendMessage(sessionId, message) {
    return apiService.post(`/api/training/sessions/${sessionId}/message`, {
      message: message,
    });
  },

  async requestHint(sessionId, questionId = null) {
    const params = questionId ? `?question_id=${questionId}` : '';
    return apiService.post(`/api/training/sessions/${sessionId}/hint${params}`);
  },

  async requestEvaluation(sessionId) {
    return apiService.post(`/api/training/sessions/${sessionId}/evaluate`);
  },

  async getSessionHistory(sessionId) {
    return apiService.get(`/api/training/sessions/${sessionId}/history`);
  },

  async getMySessions() {
    return apiService.get('/api/training/sessions/my');
  },
};

// Admin Service
export const adminService = {
  async getDashboard() {
    return apiService.get('/api/admin/dashboard');
  },

  async getScenarios() {
    return apiService.get('/api/admin/scenarios');
  },

  async createScenario(scenarioData) {
    return apiService.post('/api/admin/scenarios', scenarioData);
  },

  async deleteScenario(scenarioId) {
    return apiService.delete(`/api/admin/scenarios/${scenarioId}`);
  },

  async getScenarioQuestions(scenarioId) {
    return apiService.get(`/api/admin/scenarios/${scenarioId}/questions`);
  },

  async addScenarioQuestion(scenarioId, questionData) {
    return apiService.post(`/api/admin/scenarios/${scenarioId}/questions`, questionData);
  },

  async getUsers() {
    return apiService.get('/api/admin/users');
  },

  async getSessions() {
    return apiService.get('/api/admin/sessions');
  },
};

export default apiService;
