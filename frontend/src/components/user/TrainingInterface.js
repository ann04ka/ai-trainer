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
      const response = await trainingService.startSession(parseInt(scenarioId));

      setSession(response);
      setMessages([{
        id: Date.now(),
        type: 'ai',
        content: response.ai_message,
        timestamp: new Date().toISOString()
      }]);

    } catch (error) {
      console.error('Ошибка запуска тренировки:', error);
      alert('Не удалось начать тренировку');
      navigate('/dashboard');
    } finally {
      setSessionLoading(false);
    }
  };

  const sendMessage = async () => {
    if (!currentMessage.trim() || loading) return;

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
      const response = await trainingService.sendMessage(session.session_id, currentMessage);

      const aiMessage = {
        id: Date.now() + 1,
        type: 'ai',
        content: response.ai_message,
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, aiMessage]);

    } catch (error) {
      console.error('Ошибка отправки сообщения:', error);
      const errorMessage = {
        id: Date.now() + 1,
        type: 'error',
        content: 'Произошла ошибка при обработке сообщения',
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const requestHint = async () => {
    if (loading) return;

    setLoading(true);
    try {
      const response = await trainingService.requestHint(session.session_id);

      const hintMessage = {
        id: Date.now(),
        type: 'hint',
        content: response.hint,
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, hintMessage]);

    } catch (error) {
      console.error('Ошибка запроса подсказки:', error);
    } finally {
      setLoading(false);
    }
  };

  const requestEvaluation = async () => {
    if (loading) return;

    setLoading(true);
    try {
      const response = await trainingService.requestEvaluation(session.session_id);

      const evaluationMessage = {
        id: Date.now(),
        type: 'evaluation',
        content: response.evaluation,
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, evaluationMessage]);
      setIsCompleted(true);

    } catch (error) {
      console.error('Ошибка запроса оценки:', error);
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

  if (sessionLoading) {
    return <Loading message="Подготовка тренировки..." />;
  }

  return (
    <div className="container">
      <div className="training-interface">
        <div className="training-header">
          <h2>Тренировка в процессе</h2>
          <div className="training-controls">
            <button 
              onClick={() => navigate('/dashboard')}
              className="btn btn-secondary"
            >
              Завершить тренировку
            </button>
          </div>
        </div>

        <div className="chat-container">
          <div className="messages-container">
            {messages.map((message) => (
              <div key={message.id} className={`message ${message.type}-message`}>
                <div className="message-content">
                  {message.type === 'evaluation' ? (
                    <div className="evaluation-content">
                      <div dangerouslySetInnerHTML={{ __html: formatEvaluation(message.content) }} />
                    </div>
                  ) : (
                    <div className="message-text">
                      {message.content}
                    </div>
                  )}
                </div>
                <div className="message-timestamp">
                  {new Date(message.timestamp).toLocaleTimeString()}
                </div>
              </div>
            ))}

            {loading && (
              <div className="message ai-message">
                <div className="message-content">
                  <div className="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {!isCompleted && (
            <div className="input-container">
              <div className="action-buttons">
                <button 
                  onClick={requestHint}
                  disabled={loading}
                  className="btn btn-outline"
                >
                  💡 Подсказка
                </button>
                <button 
                  onClick={requestEvaluation}
                  disabled={loading}
                  className="btn btn-outline"
                >
                  📊 Запросить оценку
                </button>
              </div>

              <div className="message-input-container">
                <textarea
                  value={currentMessage}
                  onChange={(e) => setCurrentMessage(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Введите ваш ответ..."
                  disabled={loading}
                  rows={3}
                  className="message-input"
                />
                <button 
                  onClick={sendMessage}
                  disabled={loading || !currentMessage.trim()}
                  className="btn btn-primary send-button"
                >
                  ➤
                </button>
              </div>
            </div>
          )}

          {isCompleted && (
            <div className="completion-actions">
              <button 
                onClick={() => navigate('/dashboard')}
                className="btn btn-primary"
              >
                Вернуться к дашборду
              </button>
              <button 
                onClick={() => window.location.reload()}
                className="btn btn-secondary"
              >
                Повторить тренировку
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

// Функция для форматирования результатов оценки
const formatEvaluation = (evaluation) => {
  if (typeof evaluation === 'string') {
    return evaluation.replace(/\n/g, '<br/>');
  }

  if (typeof evaluation === 'object') {
    let formatted = '<div class="evaluation-summary">';

    if (evaluation.total_score) {
      formatted += `<h3>Общая оценка: ${evaluation.total_score}/5.0</h3>`;
    }

    if (evaluation.criteria_scores) {
      formatted += '<h4>Оценки по критериям:</h4><ul>';
      Object.entries(evaluation.criteria_scores).forEach(([criterion, score]) => {
        formatted += `<li>${criterion}: ${score}/5</li>`;
      });
      formatted += '</ul>';
    }

    if (evaluation.feedback) {
      formatted += `<h4>Обратная связь:</h4><p>${evaluation.feedback}</p>`;
    }

    if (evaluation.recommendations) {
      formatted += `<h4>Рекомендации:</h4><p>${evaluation.recommendations}</p>`;
    }

    formatted += '</div>';
    return formatted;
  }

  return evaluation.toString();
};

export default TrainingInterface;
