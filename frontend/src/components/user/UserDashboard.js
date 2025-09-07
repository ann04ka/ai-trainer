import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { scenarioService, trainingService } from '../../services/api';
import Loading from '../common/Loading';
import './UserDashboard.css';

const UserDashboard = () => {
  const [scenarios, setScenarios] = useState([]);
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [scenariosData, sessionsData] = await Promise.all([
        scenarioService.getScenarios(),
        trainingService.getMySessions(),
      ]);
      
      setScenarios(Array.isArray(scenariosData) ? scenariosData : []);
      setSessions(Array.isArray(sessionsData) ? sessionsData : []);
    } catch (error) {
      console.error('Ошибка загрузки данных:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <Loading />;
  }

  return (
    <div className="user-dashboard">
      <section className="scenarios-section">
        <h2>Доступные сценарии</h2>
        {scenarios.length === 0 ? (
          <p>Нет доступных сценариев :(</p>
        ) : (
          scenarios.map((scenario) => (
            <div key={scenario.id} className="scenario-card">
              <h3>{scenario.title}</h3>
              <p>{scenario.description || 'Без описания'}</p>
              <Link to={`/training/${scenario.id}`} className="start-button">
                Начать
              </Link>
            </div>
          ))
        )}
      </section>

      <section className="sessions-section">
        <h2>Мои сессии</h2>
        {sessions.length === 0 ? (
          <p>Вы еще не проходили тренировки :(</p>
        ) : (
          sessions.map((sess) => (
            <div key={sess.id} className="session-card">
              <h3>Сценарий #{sess.scenario_id}</h3>
              <p>Начато: {new Date(sess.started_at).toLocaleString()}</p>
              <p>Статус: {sess.completed_at ? 'Завершена' : 'В процессе'}</p>
              <div className="session-actions">
                <Link to={`/training/${sess.scenario_id}`} className="continue-button">
                  Продолжить/Повторить
                </Link>
                <Link to={`/results/${sess.id}`} className="view-results-button">
                  Посмотреть результаты
                </Link>
              </div>
            </div>
          ))
        )}
      </section>
    </div>
  );
};

export default UserDashboard;