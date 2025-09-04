import React, { useState, useEffect } from 'react';
import { adminService } from '../../services/api';
import Loading from '../common/Loading';
import './Dashboard.css';

const AdminDashboard = () => {
  const [stats, setStats] = useState({ totalUsers: 0, totalScenarios: 0, activeSessions: 0 });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadDashboardData = async () => {
      setLoading(true);
      try {
        const [users, scenarios] = await Promise.all([
          adminService.getUsers().catch(() => []),
          adminService.getScenarios().catch(() => [])
        ]);
        setStats({
          totalUsers: Array.isArray(users) ? users.length : 0,
          totalScenarios: Array.isArray(scenarios) ? scenarios.length : 0,
          activeSessions: 0
        });
      } catch (error) {
        console.error('Ошибка загрузки данных дашборда:', error);
      } finally {
        setLoading(false);
      }
    };

    loadDashboardData();
  }, []);

  if (loading) {
    return <Loading />;
  }

  return (
    <div className="admin-dashboard">
      <h1>Панель администратора</h1>
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Всего пользователей</h3>
          <div className="stat-number">{stats.totalUsers}</div>
        </div>
        <div className="stat-card">
          <h3>Всего сценариев</h3>
          <div className="stat-number">{stats.totalScenarios}</div>
        </div>
        <div className="stat-card">
          <h3>Активных сессий</h3>
          <div className="stat-number">{stats.activeSessions}</div>
        </div>
      </div>
      <div className="quick-actions">
        <h2>Быстрые действия</h2>
        <div className="actions-grid">
          <a href="/admin/scenarios" className="action-card">
            <h3>Управление сценариями</h3>
            <p>Создание и редактирование тренажёрных сценариев</p>
          </a>
          <a href="/admin/users" className="action-card">
            <h3>Управление пользователями</h3>
            <p>Просмотр и управление учётными записями</p>
          </a>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;

