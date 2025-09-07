import React, { useState, useEffect } from 'react';
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate
} from 'react-router-dom';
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
        <main className="App-content">
          <Routes>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<UserDashboard />} />

            <Route path="/admin" element={<AdminDashboard />} />
            <Route path="/admin/scenarios" element={<ScenarioManager />} />
            <Route path="/admin/users" element={<UserManager />} />

            {/* Новая тренировка по сценарию */}
            <Route path="/training/:scenarioId" element={<TrainingInterface />} />
            {/* Просмотр результатов сессии */}
            <Route path="/results/:sessionId" element={<Results />} />

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>

        {/* Тестовые данные */}
        <div className="test-data-hint">
          <p><strong>Тестовые данные:</strong></p>
          <p>Email: admin@example.com</p>
          <p>Пароль: admin123</p>
        </div>
      </div>
    </Router>
  );
}

export default App;