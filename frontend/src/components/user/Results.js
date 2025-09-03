import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { trainingService } from '../../services/api';
import Loading from '../common/Loading';

const Results = () => {
  const { sessionId } = useParams();
  const [session, setSession] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadSessionResults();
  }, [sessionId]);

  const loadSessionResults = async () => {
    try {
      const response = await trainingService.getSessionHistory(sessionId);
      setSession(response);
    } catch (error) {
      console.error('Ошибка загрузки результатов:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <Loading message="Загрузка результатов..." />;
  }

  if (!session) {
    return (
      <div className="container">
        <div className="error-container">
          <h2>Результаты не найдены</h2>
          <Link to="/dashboard" className="btn btn-primary">
            Вернуться к дашборду
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="results-container">
        <h1>Результаты тренировки</h1>

        <div className="session-info">
          <h2>Информация о сессии</h2>
          <p><strong>ID сессии:</strong> {session.session_id}</p>
        </div>

        <div className="messages-history">
          <h2>История диалога</h2>
          <div className="messages-list">
            {session.messages.map((message) => (
              <div key={message.id} className={`message-item ${message.is_user ? 'user' : 'ai'}`}>
                <div className="message-content">
                  {message.content}
                </div>
                <div className="message-meta">
                  <span className="message-type">{message.type}</span>
                  <span className="message-time">
                    {new Date(message.timestamp).toLocaleString()}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="results-actions">
          <Link to="/dashboard" className="btn btn-primary">
            Вернуться к дашборду
          </Link>
        </div>
      </div>
    </div>
  );
};

export default Results;
