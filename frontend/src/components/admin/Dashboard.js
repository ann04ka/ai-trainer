import React, { useState, useEffect } from 'react';
import { adminService } from '../../services/api';
import Loading from '../common/Loading';
import './Dashboard.css';

const AdminDashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const response = await adminService.getDashboard();
      setStats(response.stats);
    } catch (error) {
      console.error('Ошибка загрузки данных дашборда:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <Loading message="Загрузка дашборда..." />;
  }

  return (
    <div className="container">
      <div className="admin-dashboard">
        <h1>Панель администратора</h1>

        {stats && (
          <div className="stats-grid">
            <div className="stat-card">
              <h3>Всего пользователей</h3>
              <div className="stat-number">{stats.total_users}</div>
            </div>

            <div className="stat-card">
              <h3>Сценариев</h3>
              <div className="stat-number">{stats.total_scenarios}</div>
            </div>

            <div className="stat-card">
              <h3>Всего сессий</h3>
              <div className="stat-number">{stats.total_sessions}</div>
            </div>

            <div className="stat-card">
              <h3>Завершенных сессий</h3>
              <div className="stat-number">{stats.completed_sessions}</div>
            </div>
          </div>
        )}

        <div className="quick-actions">
          <h2>Быстрые действия</h2>
          <div className="actions-grid">
            <a href="/admin/scenarios" className="action-card">
              <h3>Управление сценариями</h3>
              <p>Создание и редактирование тренировочных сценариев</p>
            </a>

            <a href="/admin/users" className="action-card">
              <h3>Управление пользователями</h3>
              <p>Просмотр и управление учетными записями</p>
            </a>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
