import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import './App.css';

// Components
import Header from './components/common/Header';
import Loading from './components/common/Loading';

// Admin Components
import AdminDashboard from './components/admin/Dashboard';
import ScenarioManager from './components/admin/ScenarioManager';
import UserManager from './components/admin/UserManager';

// User Components  
import TrainingInterface from './components/user/TrainingInterface';
import UserDashboard from './components/user/UserDashboard';
import Results from './components/user/Results';

// Services
import { authService } from './services/api';

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    checkAuthStatus();
  }, []);

  const checkAuthStatus = async () => {
    try {
      const token = localStorage.getItem('token');
      if (token) {
        const userData = await authService.getCurrentUser();
        setUser(userData);
      }
    } catch (error) {
      console.error('Ошибка проверки авторизации:', error);
      localStorage.removeItem('token');
    } finally {
      setLoading(false);
    }
  };

  const handleLogin = async (credentials) => {
    try {
      const response = await authService.login(credentials);
      localStorage.setItem('token', response.access_token);
      setUser(response.user);
      return { success: true };
    } catch (error) {
      return { success: false, error: error.message };
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setUser(null);
  };

  if (loading) {
    return <Loading />;
  }

  return (
    <Router>
      <div className="App">
        <Header user={user} onLogout={handleLogout} />

        <main className="main-content">
          <Routes>
            {/* Публичные маршруты */}
            <Route 
              path="/login" 
              element={
                !user ? (
                  <LoginForm onLogin={handleLogin} />
                ) : (
                  <Navigate to={user.role === 'admin' ? '/admin' : '/dashboard'} />
                )
              } 
            />

            {/* Защищенные маршруты для админов */}
            {user && user.role === 'admin' && (
              <>
                <Route path="/admin" element={<AdminDashboard />} />
                <Route path="/admin/scenarios" element={<ScenarioManager />} />
                <Route path="/admin/users" element={<UserManager />} />
              </>
            )}

            {/* Защищенные маршруты для пользователей */}
            {user && (
              <>
                <Route path="/dashboard" element={<UserDashboard />} />
                <Route path="/training/:scenarioId" element={<TrainingInterface />} />
                <Route path="/results/:sessionId" element={<Results />} />
              </>
            )}

            {/* Редирект по умолчанию */}
            <Route 
              path="/" 
              element={
                user ? (
                  <Navigate to={user.role === 'admin' ? '/admin' : '/dashboard'} />
                ) : (
                  <Navigate to="/login" />
                )
              } 
            />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

// Компонент формы входа
const LoginForm = ({ onLogin }) => {
  const [credentials, setCredentials] = useState({ username: '', password: '' });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    const result = await onLogin(credentials);

    if (!result.success) {
      setError(result.error);
    }

    setLoading(false);
  };

  return (
    <div className="login-container">
      <div className="login-form">
        <h2>Вход в AI-тренажер</h2>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Email:</label>
            <input
              type="email"
              value={credentials.username}
              onChange={(e) => setCredentials({...credentials, username: e.target.value})}
              required
            />
          </div>

          <div className="form-group">
            <label>Пароль:</label>
            <input
              type="password"
              value={credentials.password}
              onChange={(e) => setCredentials({...credentials, password: e.target.value})}
              required
            />
          </div>

          <button type="submit" disabled={loading} className="btn btn-primary">
            {loading ? 'Вход...' : 'Войти'}
          </button>
        </form>

        <div className="demo-credentials">
          <p><strong>Тестовые данные:</strong></p>
          <p>Email: admin@example.com</p>
          <p>Пароль: admin123</p>
        </div>
      </div>
    </div>
  );
};

export default App;
