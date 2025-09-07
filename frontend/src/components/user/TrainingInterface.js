import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { trainingService } from '../../services/api';
import Loading from '../common/Loading';
import './TrainingInterface.css';

const TrainingInterface = () => {
  const { scenarioId, sessionId } = useParams();
  const navigate = useNavigate();
  const [session, setSession] = useState(null);
  const [messages, setMessages] = useState([]);
  const [currentMessage, setCurrentMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionLoading, setSessionLoading] = useState(true);
  const [isCompleted, setIsCompleted] = useState(false);
  const messagesEndRef = useRef(null);

  const startTrainingSession = useCallback(async () => {
    try {
      setSessionLoading(true);
      let targetScenarioId;

      if (sessionId) {
        const sid = parseInt(sessionId, 10);
        const sessionData = await trainingService.getSessionHistory(sid);
        targetScenarioId = sessionData.scenario_id;
      } else {
        targetScenarioId = parseInt(scenarioId, 10);
      }

      const response = await trainingService.startSession(targetScenarioId);
      setSession({
        ...response,
        session_id: sessionId ? parseInt(sessionId, 10) : response.session_id,
      });
      setMessages([
        {
          id: Date.now(),
          type: 'ai',
          content: response.ai_message,
          timestamp: new Date().toISOString(),
        },
      ]);
    } catch {
      navigate('/dashboard');
    } finally {
      setSessionLoading(false);
    }
  }, [scenarioId, sessionId, navigate]);

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => {
    startTrainingSession();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async () => {
    if (!currentMessage.trim()) return;
    setLoading(true);
    try {
      const response = await trainingService.sendMessage(
        session.session_id,
        currentMessage
      );
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now() + 1,
          type: 'ai',
          content: response.ai_message,
          timestamp: new Date().toISOString(),
        },
      ]);
    } catch {
      /* ignore */
    } finally {
      setLoading(false);
    }
  };

  const requestHint = async () => {
    setLoading(true);
    try {
      const resp = await trainingService.requestHint(session.session_id);
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now(),
          type: 'hint',
          content: resp.hint,
          timestamp: new Date().toISOString(),
        },
      ]);
    } catch {
      /* ignore */
    } finally {
      setLoading(false);
    }
  };

  const requestEvaluation = async () => {
    setLoading(true);
    try {
      const resp = await trainingService.requestEvaluation(session.session_id);
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now(),
          type: 'evaluation',
          content: resp.evaluation,
          timestamp: new Date().toISOString(),
        },
      ]);
      setIsCompleted(true);
    } catch {
      /* ignore */
    } finally {
      setLoading(false);
    }
  };

  if (sessionLoading) return <Loading />;
  if (!session) return <div>Ошибка загрузки тренировки</div>;

  return (
    <div className="training-interface">
      <h2>Тренировка #{scenarioId}</h2>
      <div className="messages-container">
        {messages.map((m) => (
          <div key={m.id} className={`message ${m.type}`}>
            {m.content}
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>
      {!isCompleted ? (
        <div className="input-container">
          <textarea
            value={currentMessage}
            onChange={(e) => setCurrentMessage(e.target.value)}
            rows="3"
          />
          <button onClick={sendMessage} disabled={loading}>
            Отправить
          </button>
          <button onClick={requestHint} disabled={loading}>
            Подсказка
          </button>
          <button onClick={requestEvaluation} disabled={loading}>
            Завершить
          </button>
        </div>
      ) : (
        <div>Тренировка завершена</div>
      )}
    </div>
  );
};

export default TrainingInterface;
