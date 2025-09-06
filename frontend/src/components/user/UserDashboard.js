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
    setScenarios(scenariosData);
    // sessionsData — это массив
    setSessions(sessionsData);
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
          <ul className="scenario-list">
            {scenarios.map((scenario) => (
              <li key={scenario.id} className="scenario-item">
                <Link to={`/training/start/${scenario.id}`}>
                  <h3>{scenario.title || scenario.name}</h3>
                  {scenario.description && <p>{scenario.description}</p>}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="sessions-section">
        <h2>Мои тренировки</h2>
        {sessions.length === 0 ? (
          <p>Вы еще не проходили тренировки :(</p>
        ) : (
          <ul className="session-list">
            {sessions.map((sess) => (
              <li key={sess.id}>
                <Link to={`/training/${sess.id}`}>
                  Сценарий {sess.scenario_id}, статус: {sess.status}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
};

export default UserDashboard;
