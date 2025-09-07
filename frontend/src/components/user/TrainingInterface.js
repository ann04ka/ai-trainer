// src/components/user/TrainingInterface.js

import React, { useState, useEffect, useRef } from 'react';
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
  const [error, setError] = useState(null);

  const messagesEndRef = useRef(null);

  useEffect(() => {
    (async () => {
      try {
        setSessionLoading(true);
        setError(null);
        let sid = sessionId ? parseInt(sessionId, 10) : null;

        if (!sid) {
          // start new session
          const resp = await trainingService.startSession(parseInt(scenarioId, 10));
          sid = resp.id;
          if (resp.ai_message) {
            setMessages([{ id: Date.now(), type: 'ai', content: resp.ai_message, timestamp: new Date().toISOString() }]);
          }
        }

        const sessionData = await trainingService.getSessionHistory(sid);
        setSession({ ...sessionData, session_id: sid });
      } catch (err) {
        console.error(err);
        setError(err.message);
      } finally {
        setSessionLoading(false);
      }
    })();
  }, [scenarioId, sessionId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async () => {
    if (!currentMessage.trim() || !session) return;
    const userMsg = { id: Date.now(), type: 'user', content: currentMessage, timestamp: new Date().toISOString() };
    setMessages(prev => [...prev, userMsg]);
    setCurrentMessage('');
    setLoading(true);
    try {
      const resp = await trainingService.sendMessage(session.session_id, userMsg.content);
      setMessages(prev => [...prev, { id: Date.now()+1, type: 'ai', content: resp.ai_message, timestamp: new Date().toISOString() }]);
    } catch (err) {
      setMessages(prev => [...prev, { id: Date.now()+1, type: 'error', content: err.message, timestamp: new Date().toISOString() }]);
    } finally {
      setLoading(false);
    }
  };

  const requestHint = async () => {
    if (!session) return;
    setLoading(true);
    try {
      const resp = await trainingService.requestHint(session.session_id);
      setMessages(prev => [...prev, { id: Date.now(), type: 'hint', content: resp.hint, timestamp: new Date().toISOString() }]);
    } catch (err) {
      setMessages(prev => [...prev, { id: Date.now(), type: 'error', content: err.message, timestamp: new Date().toISOString() }]);
    } finally {
      setLoading(false);
    }
  };

  const requestEvaluation = async () => {
    if (!session) return;
    setLoading(true);
    try {
      const resp = await trainingService.requestEvaluation(session.session_id);
      setMessages(prev => [...prev, { id: Date.now(), type: 'evaluation', content: resp.evaluation, timestamp: new Date().toISOString() }]);
      setIsCompleted(true);
    } catch (err) {
      setMessages(prev => [...prev, { id: Date.now(), type: 'error', content: err.message, timestamp: new Date().toISOString() }]);
    } finally {
      setLoading(false);
    }
  };

  if (sessionLoading) return <Loading />;
  if (error) return (
    <div className="error-message">
      <h2>Ошибка</h2>
      <p>{error}</p>
      <button onClick={() => navigate('/dashboard')} className="btn btn-primary">Назад</button>
    </div>
  );

  return (
    <div className="training-interface">
      <div className="training-header">
        <h1>Сценарий #{session.scenario_id}</h1>
        <button onClick={() => navigate('/dashboard')} className="btn btn-outline">← Назад</button>
      </div>

      <div className="messages-container">
        {messages.map(m => (
          <div key={m.id} className={`message ${m.type}`}>{m.content}</div>
        ))}
        {loading && <div className="loading-message">Загрузка...</div>}
        <div ref={messagesEndRef} />
      </div>

      {!isCompleted ? (
        <div className="input-container">
          <textarea
            value={currentMessage}
            onChange={e => setCurrentMessage(e.target.value)}
            rows="3"
            disabled={loading}
          />
          <button onClick={sendMessage} disabled={loading || !currentMessage.trim()}>Отправить</button>
          <button onClick={requestHint} disabled={loading}>Подсказка</button>
          <button onClick={requestEvaluation} disabled={loading}>Завершить</button>
        </div>
      ) : (
        <div className="completion-message">
          <p>Тренировка завершена!</p>
          <button onClick={() => navigate(`/results/${session.session_id}`)} className="btn btn-primary">
            Результаты
          </button>
        </div>
      )}
    </div>
  );
};

export default TrainingInterface;
