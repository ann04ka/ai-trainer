import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { trainingService } from '../../services/api';
import Loading from '../common/Loading';

const Results = () => {
  const { sessionId } = useParams();
  const [session, setSession] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadSessionResults();
  }, [sessionId]);

  const loadSessionResults = async () => {
    try {
      setLoading(true);
      setError(null);
      
      if (!sessionId) {
        throw new Error('ID сессии не указан');
      }
      
      console.log('Загрузка результатов для сессии:', sessionId);
      const response = await trainingService.getSessionHistory(sessionId);
      console.log('Результаты сессии:', response);
      
      setSession(response);
    } catch (error) {
      console.error('Ошибка загрузки результатов:', error);
      setError(error.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <Loading />;
  }

  if (error) {
    return (
      <div className="results-container">
        <div className="error-message">
          <h2>Ошибка загрузки результатов</h2>
          <p>{error}</p>
          <Link to="/dashboard" className="back-button">
            Вернуться к дашборду
          </Link>
        </div>
      </div>
    );
  }

  if (!session) {
    return (
      <div className="results-container">
        <div className="error-message">
          <h2>Сессия не найдена</h2>
          <p>Не удалось найти данные для сессии #{sessionId}</p>
          <Link to="/dashboard" className="back-button">
            Вернуться к дашборду
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="results-container">
      <div className="results-header">
        <h1>Результаты тренировки</h1>
        <Link to="/dashboard" className="back-button">
          ← Вернуться к дашборду
        </Link>
      </div>

      <div className="results-content">
        <div className="session-info">
          <div className="info-card">
            <h3>Информация о сессии</h3>
            <div className="info-row">
              <span className="label">ID сессии:</span>
              <span className="value">{session.id || session.session_id}</span>
            </div>
            <div className="info-row">
              <span className="label">Сценарий:</span>
              <span className="value">#{session.scenario_id}</span>
            </div>
            <div className="info-row">
              <span className="label">Начато:</span>
              <span className="value">
                {new Date(session.started_at).toLocaleString()}
              </span>
            </div>
            <div className="info-row">
              <span className="label">Завершено:</span>
              <span className="value">
                {session.completed_at 
                  ? new Date(session.completed_at).toLocaleString()
                  : 'Еще не завершено'
                }
              </span>
            </div>
            <div className="info-row">
              <span className="label">Оценка:</span>
              <span className="value">
                {session.score !== null && session.score !== undefined 
                  ? `${session.score}/10` 
                  : 'Нет оценки'
                }
              </span>
            </div>
          </div>

          {session.feedback && (
            <div className="info-card">
              <h3>Обратная связь</h3>
              <div className="feedback-content">
                <pre>{session.feedback}</pre>
              </div>
            </div>
          )}
        </div>

        <div className="results-actions">
          <Link 
            to={`/training/${session.scenario_id}`} 
            className="repeat-button"
          >
            Повторить тренировку
          </Link>
          
          {!session.completed_at && (
            <Link 
              to={`/training/${session.scenario_id}`} 
              className="continue-button"
            >
              Продолжить тренировку
            </Link>
          )}
        </div>
      </div>
    </div>
  );
};

export default Results;