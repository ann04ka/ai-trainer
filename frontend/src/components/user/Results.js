import React, { useState, useEffect, useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import { trainingService } from '../../services/api';
import Loading from '../common/Loading';
import './Results.css';

const Results = () => {
  const { sessionId } = useParams();
  const [session, setSession] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadSessionResults = useCallback(async () => {
    try {
      setLoading(true);
      const response = await trainingService.getSessionHistory(sessionId);
      setSession(response);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [sessionId]);

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => {
    loadSessionResults();
  }, []);

  if (loading) return <Loading />;
  if (error) return <div className="error-message">Ошибка: {error}</div>;
  if (!session) return <div>Сессия не найдена.</div>;

  return (
    <div className="results-container">
      <h2>Результаты тренировки</h2>
      <div>Сценарий: #{session.scenario_id}</div>
      <div>Оценка: {session.score ?? 'нет оценки'}</div>
      <div>Начато: {new Date(session.started_at).toLocaleString()}</div>
      <div>
        Завершено:{' '}
        {session.completed_at
          ? new Date(session.completed_at).toLocaleString()
          : 'еще не завершено'}
      </div>
      <Link to="/dashboard" className="back-button">
        ← Назад
      </Link>
    </div>
  );
};

export default Results;
