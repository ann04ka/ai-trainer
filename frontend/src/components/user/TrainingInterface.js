import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { trainingService } from '../../services/api';
import Loading from '../common/Loading';
import './TrainingInterface.css';

const TrainingInterface = () => {
  const { scenarioId } = useParams();
  const navigate = useNavigate();
  
  const [session, setSession] = useState(null);
  const [messages, setMessages] = useState([]);
  const [currentMessage, setCurrentMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionLoading, setSessionLoading] = useState(true);
  const [isCompleted, setIsCompleted] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    startTrainingSession();
  }, [scenarioId]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const startTrainingSession = async () => {
    try {
      setSessionLoading(true);
      console.log('Запуск тренировки для сценария:', scenarioId);
      
      const response = await trainingService.startSession(parseInt(scenarioId));
      console.log('Ответ от API:', response);
      
      setSession(response);
      
      // Добавляем начальное сообщение от AI, если оно есть
      if (response.ai_message) {
        setMessages([{
          id: Date.now(),
          type: 'ai',
          content: response.ai_message,
          timestamp: new Date().toISOString()
        }]);
      }
    } catch (error) {
      console.error('Ошибка запуска тренировки:', error);
      alert('Не удалось начать тренировку: ' + error.message);
      navigate('/dashboard');
    } finally {
      setSessionLoading(false);
    }
  };

  const sendMessage = async () => {
    if (!currentMessage.trim() || loading || !session) return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: currentMessage,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setCurrentMessage('');
    setLoading(true);

    try {
      console.log('Отправка сообщения:', currentMessage);
      const response = await trainingService.sendMessage(session.session_id, currentMessage);
      console.log('Ответ AI:', response);

      const aiMessage = {
        id: Date.now() + 1,
        type: 'ai',
        content: response.ai_message || response.message || 'Ответ получен',
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error('Ошибка отправки сообщения:', error);
      const errorMessage = {
        id: Date.now() + 1,
        type: 'error',
        content: 'Произошла ошибка при обработке сообщения: ' + error.message,
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const requestHint = async () => {
    if (loading || !session) return;

    setLoading(true);

    try {
      console.log('Запрос подсказки для сессии:', session.session_id);
      const response = await trainingService.requestHint(session.session_id);
      console.log('Подсказка получена:', response);

      const hintMessage = {
        id: Date.now(),
        type: 'hint',
        content: response.hint || 'Подсказка получена',
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, hintMessage]);
    } catch (error) {
      console.error('Ошибка запроса подсказки:', error);
      const errorMessage = {
        id: Date.now(),
        type: 'error',
        content: 'Ошибка получения подсказки: ' + error.message,
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const requestEvaluation = async () => {
    if (loading || !session) return;

    setLoading(true);

    try {
      console.log('Запрос оценки для сессии:', session.session_id);
      const response = await trainingService.requestEvaluation(session.session_id);
      console.log('Оценка получена:', response);

      const evaluationMessage = {
        id: Date.now(),
        type: 'evaluation',
        content: response.evaluation || JSON.stringify(response),
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, evaluationMessage]);
      setIsCompleted(true);
    } catch (error) {
      console.error('Ошибка запроса оценки:', error);
      const errorMessage = {
        id: Date.now(),
        type: 'error',
        content: 'Ошибка получения оценки: ' + error.message,
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const formatEvaluation = (evaluation) => {
    if (typeof evaluation === 'string') {
      return evaluation;
    }
    
    if (typeof evaluation === 'object') {
      let formatted = '';
      if (evaluation.score) {
        formatted += `Оценка: ${evaluation.score}/10\n\n`;
      }
      if (evaluation.feedback) {
        formatted += `Отзыв:\n${evaluation.feedback}\n\n`;
      }
      if (evaluation.recommendations) {
        formatted += `Рекомендации:\n${evaluation.recommendations}`;
      }
      return formatted || JSON.stringify(evaluation, null, 2);
    }
    
    return evaluation.toString();
  };

  if (sessionLoading) {
    return <Loading />;
  }

  if (!session) {
    return (
      <div className="training-interface">
        <div className="error-message">
          <h2>Ошибка загрузки тренировки</h2>
          <p>Не удалось загрузить сессию тренировки</p>
          <button onClick={() => navigate('/dashboard')} className="back-button">
            Вернуться к дашборду
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="training-interface">
      <div className="training-header">
        <h1>Тренировка - Сценарий #{scenarioId}</h1>
        <div className="training-controls">
          <button 
            onClick={requestHint} 
            disabled={loading || isCompleted}
            className="hint-button"
          >
            {loading ? 'Загрузка...' : 'Подсказка'}
          </button>
          <button 
            onClick={requestEvaluation} 
            disabled={loading || isCompleted}
            className="evaluation-button"
          >
            {loading ? 'Загрузка...' : 'Завершить'}
          </button>
        </div>
      </div>

      <div className="messages-container">
        {messages.map((message) => (
          <div key={message.id} className={`message ${message.type}`}>
            <div className="message-content">
              {message.type === 'evaluation' ? (
                <pre>{formatEvaluation(message.content)}</pre>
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

      {!isCompleted && (
        <div className="input-container">
          <textarea
            value={currentMessage}
            onChange={(e) => setCurrentMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Введите ваш ответ..."
            disabled={loading}
            className="message-input"
            rows="3"
          />
          <button 
            onClick={sendMessage} 
            disabled={loading || !currentMessage.trim()}
            className="send-button"
          >
            {loading ? 'Отправка...' : 'Отправить'}
          </button>
        </div>
      )}
      
      {isCompleted && (
        <div className="completion-message">
          <p>Тренировка завершена!</p>
          <div className="completion-actions">
            <button onClick={() => navigate('/dashboard')} className="back-button">
              Вернуться к дашборду
            </button>
            {session.session_id && (
              <button 
                onClick={() => navigate(`/results/${session.session_id}`)} 
                className="results-button"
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