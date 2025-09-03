import React, { useState, useEffect } from 'react';
import { adminService } from '../../services/api';
import Loading from '../common/Loading';

const ScenarioManager = () => {
  const [scenarios, setScenarios] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreateForm, setShowCreateForm] = useState(false);

  useEffect(() => {
    loadScenarios();
  }, []);

  const loadScenarios = async () => {
    try {
      const data = await adminService.getScenarios();
      setScenarios(data.scenarios);
    } catch (error) {
      console.error('Ошибка загрузки сценариев:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <Loading message="Загрузка сценариев..." />;
  }

  return (
    <div className="container">
      <div className="scenario-manager">
        <div className="manager-header">
          <h1>Управление сценариями</h1>
          <button 
            onClick={() => setShowCreateForm(true)}
            className="btn btn-primary"
          >
            + Создать сценарий
          </button>
        </div>

        <div className="scenarios-list">
          {scenarios.length === 0 ? (
            <p>Сценарии не найдены</p>
          ) : (
            <div className="scenarios-grid">
              {scenarios.map(scenario => (
                <div key={scenario.id} className="scenario-card">
                  <h3>{scenario.name}</h3>
                  <p>{scenario.description}</p>
                  <div className="scenario-meta">
                    <span>Тон: {scenario.tone}</span>
                    <span>Вопросов: {scenario.questions_count}</span>
                  </div>
                  <div className="scenario-actions">
                    <button className="btn btn-secondary">Редактировать</button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ScenarioManager;
