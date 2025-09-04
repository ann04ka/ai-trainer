import React, { useState, useEffect } from 'react';
import { adminService } from '../../services/api';
import Loading from '../common/Loading';

const ScenarioManager = () => {
  const [scenarios, setScenarios] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadScenarios = async () => {
    setLoading(true);
    try {
      const data = await adminService.getScenarios();
      if (Array.isArray(data)) {
        setScenarios(data);
      } else {
        console.warn('Нестандартный формат сценариев:', data);
        setScenarios([]);
      }
    } catch (error) {
      console.error('Ошибка загрузки сценариев:', error);
      setScenarios([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadScenarios();
  }, []);

  if (loading) {
    return <Loading />;
  }

  if (!scenarios.length) {
    return <div>Сценарии не найдены :(</div>;
  }

  return (
    <div>
      <h2>Управление сценариями</h2>
      <ul>
        {scenarios.map((scenario) => (
          <li key={scenario.id}>
            <h3>{scenario.title || 'Без названия'}</h3>
            <p>{scenario.description || 'Без описания'}</p>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default ScenarioManager;

