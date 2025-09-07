import React, { useState, useEffect } from 'react';
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate
} from 'react-router-dom';
import './App.css';

import Header from './components/common/Header';
import Loading from './components/common/Loading';
import Login from './components/common/Login';

import AdminDashboard from './components/admin/Dashboard';
import ScenarioManager from './components/admin/ScenarioManager';
import UserManager from './components/admin/UserManager';

import TrainingInterface from './components/user/TrainingInterface';
import UserDashboard from './components/user/UserDashboard';
import Results from './components/user/Results';

import { authService } from './services/api';

function App() {
  const [user, setUser] = useState(null);
  const [checkingAuth, setCheckingAuth] = useState(true);

  useEffect(() => {
    (async () => {
      const token = localStorage.getItem('token');
      if (token) {
        try {
          const u = await authService.getCurrentUser();
          setUser(u);
        } catch {
          localStorage.removeItem('token');
        }
      }
      setCheckingAuth(false);
    })();
  }, []);

  const handleLogin = async (credentials) => {
    try {
      const res = await authService.login(credentials);
      setUser(res.user);
      return { success: true };
    } catch (err) {
      return { success: false, error: err.message };
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setUser(null);
  };

  if (checkingAuth) return <Loading />;

  return (
    <Router>
      <Header user={user} onLogout={handleLogout} />
      <Routes>
        <Route
          path="/login"
          element={user ? <Navigate to="/dashboard" /> : <Login onLogin={handleLogin} />}
        />
        <Route
          path="/dashboard"
          element={user ? <UserDashboard /> : <Navigate to="/login" />}
        />

        {/* Admin routes */}
        <Route
          path="/admin"
          element={user ? <AdminDashboard /> : <Navigate to="/login" />}
        />
        <Route
          path="/admin/scenarios"
          element={user ? <ScenarioManager /> : <Navigate to="/login" />}
        />
        <Route
          path="/admin/users"
          element={user ? <UserManager /> : <Navigate to="/login" />}
        />

        {/* Training routes - ИСПРАВЛЕНО */}
        <Route
          path="/training/:scenarioId"
          element={user ? <TrainingInterface mode="new" /> : <Navigate to="/login" />}
        />
        <Route
          path="/training/session/:sessionId"
          element={user ? <TrainingInterface mode="continue" /> : <Navigate to="/login" />}
        />

        {/* Results route */}
        <Route
          path="/results/:sessionId"
          element={user ? <Results /> : <Navigate to="/login" />}
        />

        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="*" element={<Navigate to="/dashboard" />} />
      </Routes>
    </Router>
  );
}

export default App;