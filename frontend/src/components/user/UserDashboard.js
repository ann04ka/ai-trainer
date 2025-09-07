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
      <div className="container">
        <section className="scenarios-section">
          <h2>Доступные сценарии</h2>
          {scenarios.length === 0 ? (
            <p>Нет доступных сценариев :(</p>
          ) : (
            <div className="scenarios-grid">
              {scenarios.map((scenario) => (
                <div key={scenario.id} className="scenario-card">
                  <h3>{scenario.title}</h3>
                  <p>{scenario.description || 'Без описания'}</p>
                  <Link to={`/training/${scenario.id}`} className="btn btn-primary">
                    Начать тренировку
                  </Link>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="sessions-section">
          <h2>Мои тренировки</h2>
          {sessions.length === 0 ? (
            <p>Вы еще не проходили тренировки :(</p>
          ) : (
            <div className="sessions-list">
              {sessions.map((sess) => (
                <div key={sess.id} className="session-item">
                  <div className="session-info">
                    <h4>Сценарий #{sess.scenario_id}</h4>
                    <div className="session-meta">
                      <span>Начато: {new Date(sess.started_at).toLocaleString()}</span>
                      <span className={`status ${sess.completed_at ? 'completed' : 'active'}`}>
                        {sess.completed_at ? 'Завершена' : 'В процессе'}
                      </span>
                    </div>
                  </div>
                  <div className="session-actions">
                    <Link 
                      to={`/training/session/${sess.id}`} 
                      className="btn btn-outline"
                    >
                      {sess.completed_at ? 'Повторить' : 'Продолжить'}
                    </Link>
                    <Link 
                      to={`/results/${sess.id}`} 
                      className="btn btn-primary"
                    >
                      Результаты
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
};

export default UserDashboard;
