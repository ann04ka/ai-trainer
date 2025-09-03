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
        trainingService.getMySessions()
      ]);

      setScenarios(scenariosData);
      setSessions(sessionsData.sessions);
    } catch (error) {
      console.error('Ошибка загрузки данных:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <Loading message="Загрузка дашборда..." />;
  }

  return (
    <div className="container">
      <div className="dashboard">
        <h1>Мои тренировки</h1>

        <div className="dashboard-grid">
          <section className="scenarios-section">
            <h2>Доступные сценарии</h2>
            {scenarios.length === 0 ? (
              <p>Нет доступных сценариев</p>
            ) : (
              <div className="scenarios-grid">
                {scenarios.map(scenario => (
                  <div key={scenario.id} className="scenario-card">
                    <h3>{scenario.name}</h3>
                    <p>{scenario.description}</p>
                    <div className="scenario-meta">
                      <span>Тон: {scenario.tone}</span>
                    </div>
                    <Link 
                      to={`/training/${scenario.id}`} 
                      className="btn btn-primary"
                    >
                      Начать тренировку
                    </Link>
                  </div>
                ))}
              </div>
            )}
          </section>

          <section className="history-section">
            <h2>История тренировок</h2>
            {sessions.length === 0 ? (
              <p>Вы еще не проходили тренировки</p>
            ) : (
              <div className="sessions-list">
                {sessions.map(session => (
                  <div key={session.id} className="session-item">
                    <div className="session-info">
                      <h4>{session.scenario_name}</h4>
                      <div className="session-meta">
                        <span className={`status ${session.status}`}>
                          {session.status === 'completed' ? 'Завершено' : 
                           session.status === 'active' ? 'Активно' : 'Прервано'}
                        </span>
                        <span className="date">
                          {new Date(session.start_time).toLocaleDateString()}
                        </span>
                      </div>
                    </div>
                    <div className="session-score">
                      {session.final_score && (
                        <span className="score">{session.final_score}/5.0</span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>
      </div>
    </div>
  );
};

export default UserDashboard;
