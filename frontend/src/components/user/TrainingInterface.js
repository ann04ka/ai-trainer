import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { trainingService } from '../../services/api';
import Loading from '../common/Loading';
import './TrainingInterface.css';

const TrainingInterface = ({ mode }) => {
  const { scenarioId, sessionId } = useParams();
  const navigate = useNavigate();
  const [session, setSession] = useState(null);
  const [messages, setMessages] = useState([]);
  const [currentMessage, setCurrentMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionLoading, setSessionLoading] = useState(true);
  const [isCompleted, setIsCompleted] = useState(false);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);

  const startTrainingSession = useCallback(async () => {
    try {
      setSessionLoading(true);
      setError(null);
      let targetScenarioId;

      console.log('TrainingInterface запущен с:', { mode, scenarioId, sessionId });

      if (mode === 'continue' && sessionId) {
        // Продолжение существующей сессии
        console.log('Загрузка существующей сессии:', sessionId);
        const sessionData = await trainingService.getSessionHistory(parseInt(sessionId, 10));
        targetScenarioId = sessionData.scenario_id;
        console.log('Данные существующей сессии:', sessionData);
      } else if ((mode === 'new' || !mode) && scenarioId) {
        // Новая тренировка
        console.log('Запуск новой тренировки для сценария:', scenarioId);
        targetScenarioId = parseInt(scenarioId, 10);
      } else {
        throw new Error('Неверные параметры для запуска тренировки');
      }

      console.log('Запуск сессии для сценария:', targetScenarioId);
      const response = await trainingService.startSession(targetScenarioId);
      console.log('Ответ от API:', response);

      setSession({
        ...response,
        session_id: sessionId ? parseInt(sessionId, 10) : response.session_id,
      });

      if (response.ai_message) {
        setMessages([{
          id: Date.now(),
          type: 'ai',
          content: response.ai_message,
          timestamp: new Date().toISOString(),
        }]);
      }
    } catch (error) {
      console.error('Ошибка запуска тренировки:', error);
      setError(error.message);
    } finally {
      setSessionLoading(false);
    }
  }, [mode, scenarioId, sessionId]);

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => {
    startTrainingSession();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async () => {
    if (!currentMessage.trim() || !session) return;

    // Добавляем сообщение пользователя
    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: currentMessage,
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setCurrentMessage('');
    setLoading(true);

    try {
      console.log('Отправка сообщения:', currentMessage);
      const response = await trainingService.sendMessage(session.session_id, currentMessage);
      console.log('Ответ AI:', response);

      setMessages(prev => [
        ...prev,
        {
          id: Date.now() + 1,
          type: 'ai',
          content: response.ai_message || response.message || 'Ответ получен',
          timestamp: new Date().toISOString(),
        },
      ]);
    } catch (error) {
      console.error('Ошибка отправки сообщения:', error);
      setMessages(prev => [
        ...prev,
        {
          id: Date.now() + 1,
          type: 'error',
          content: 'Ошибка: ' + error.message,
          timestamp: new Date().toISOString(),
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const requestHint = async () => {
    if (!session) return;
    setLoading(true);

    try {
      console.log('Запрос подсказки для сессии:', session.session_id);
      const response = await trainingService.requestHint(session.session_id);
      console.log('Подсказка получена:', response);

      setMessages(prev => [
        ...prev,
        {
          id: Date.now(),
          type: 'hint',
          content: response.hint || 'Подсказка получена',
          timestamp: new Date().toISOString(),
        },
      ]);
    } catch (error) {
      console.error('Ошибка получения подсказки:', error);
      setMessages(prev => [
        ...prev,
        {
          id: Date.now(),
          type: 'error',
          content: 'Ошибка получения подсказки: ' + error.message,
          timestamp: new Date().toISOString(),
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const requestEvaluation = async () => {
    if (!session) return;
    setLoading(true);

    try {
      console.log('Запрос оценки для сессии:', session.session_id);
      const response = await trainingService.requestEvaluation(session.session_id);
      console.log('Оценка получена:', response);

      setMessages(prev => [
        ...prev,
        {
          id: Date.now(),
          type: 'evaluation',
          content: typeof response.evaluation === 'string' 
            ? response.evaluation 
            : JSON.stringify(response.evaluation),
          timestamp: new Date().toISOString(),
        },
      ]);
      setIsCompleted(true);
    } catch (error) {
      console.error('Ошибка получения оценки:', error);
      setMessages(prev => [
        ...prev,
        {
          id: Date.now(),
          type: 'error',
          content: 'Ошибка получения оценки: ' + error.message,
          timestamp: new Date().toISOString(),
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  if (sessionLoading) return <Loading />;

  if (error) {
    return (
      <div className="training-interface">
        <div className="error-message">
          <h2>Ошибка загрузки тренировки</h2>
          <p>{error}</p>
          <button onClick={() => navigate('/dashboard')} className="btn btn-primary">
            Вернуться к дашборду
          </button>
        </div>
      </div>
    );
  }

  if (!session) {
    return (
      <div className="training-interface">
        <div className="error-message">
          <h2>Сессия не найдена</h2>
          <p>Не удалось загрузить данные тренировки</p>
          <button onClick={() => navigate('/dashboard')} className="btn btn-primary">
            Вернуться к дашборду
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="training-interface">
      <div className="training-header">
        <h1>Тренировка - Сценарий #{scenarioId || session.scenario_id}</h1>
        <button onClick={() => navigate('/dashboard')} className="btn btn-outline">
          ← Назад
        </button>
      </div>

      <div className="messages-container">
        {messages.map(message => (
          <div key={message.id} className={`message ${message.type}`}>
            <div className="message-content">
              {message.type === 'evaluation' ? (
                <pre>{message.content}</pre>
              ) : (
                message.content
              )}
            </div>
            <div className="message-timestamp">
              {new Date(message.timestamp).toLocaleTimeString()}
            </div>
          </div>
        ))}
        {loading && <div className="loading-message">AI думает...</div>}
        <div ref={messagesEndRef} />
      </div>

      {!isCompleted ? (
        <div className="input-container">
          <div className="action-buttons">
            <button 
              onClick={requestHint} 
              disabled={loading} 
              className="btn btn-outline hint-button"
            >
              {loading ? 'Загрузка...' : 'Подсказка'}
            </button>
            <button 
              onClick={requestEvaluation} 
              disabled={loading} 
              className="btn btn-outline eval-button"
            >
              {loading ? 'Загрузка...' : 'Завершить тренировку'}
            </button>
          </div>
          
          <div className="message-input-container">
            <textarea
              value={currentMessage}
              onChange={e => setCurrentMessage(e.target.value)}
              onKeyDown={e => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  sendMessage();
                }
              }}
              placeholder="Введите ваше сообщение..."
              rows="3"
              className="message-input"
              disabled={loading}
            />
            <button 
              onClick={sendMessage} 
              disabled={loading || !currentMessage.trim()}
              className="btn btn-primary send-button"
            >
              {loading ? 'Отправка...' : 'Отправить'}
            </button>
          </div>
        </div>
      ) : (
        <div className="completion-message">
          <h3>Тренировка завершена!</h3>
          <div className="completion-actions">
            <button onClick={() => navigate('/dashboard')} className="btn btn-primary">
              Вернуться к дашборду
            </button>
            {session.session_id && (
              <button 
                onClick={() => navigate(`/results/${session.session_id}`)}
                className="btn btn-outline"
              >
                Посмотреть результаты
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default TrainingInterface;
