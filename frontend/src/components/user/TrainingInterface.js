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
          // Если бэкенд вернет стартовое сообщение — отрисуем
          if (resp.message) {
            const aiText = typeof resp.message === 'string' ? resp.message : JSON.stringify(resp.message);
            setMessages([{ id: Date.now(), type: 'ai', content: aiText, timestamp: new Date().toISOString() }]);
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
      const aiText = typeof resp?.message === 'string' ? resp.message : JSON.stringify(resp?.message ?? '');
      setMessages(prev => [...prev, { id: Date.now() + 1, type: 'ai', content: aiText, timestamp: new Date().toISOString() }]);
    } catch (err) {
      setMessages(prev => [...prev, { id: Date.now() + 1, type: 'error', content: err.message, timestamp: new Date().toISOString() }]);
    } finally {
      setLoading(false);
    }
  };

  const requestHint = async () => {
    if (!session) return;
    setLoading(true);
    try {
      const resp = await trainingService.requestHint(session.session_id);
      const hintText = typeof resp?.hint === 'string' ? resp.hint : JSON.stringify(resp?.hint ?? '');
      setMessages(prev => [...prev, { id: Date.now(), type: 'hint', content: hintText, timestamp: new Date().toISOString() }]);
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
      const evalText = typeof resp?.evaluation === 'string' ? resp.evaluation
        : (resp?.message ? resp.message : JSON.stringify(resp?.evaluation ?? ''));
      setMessages(prev => [...prev, { id: Date.now(), type: 'evaluation', content: evalText, timestamp: new Date().toISOString() }]);
      setIsCompleted(true);
    } catch (err) {
      setMessages(prev => [...prev, { id: Date.now(), type: 'error', content: err.message, timestamp: new Date().toISOString() }]);
    } finally {
      setLoading(false);
    }
  };

  if (sessionLoading) return <Loading />;

  return (
    <div className="training-interface">
      {error && <div className="error">{error}</div>}

      <div className="ti-header">
        <button onClick={() => navigate('/dashboard')} className="btn btn-secondary">← Назад</button>
        <div className="ti-actions">
          {!isCompleted && (
            <>
              <button onClick={requestHint} className="btn btn-light" disabled={loading}>Подсказка</button>
              <button onClick={requestEvaluation} className="btn btn-primary" disabled={loading}>Завершить</button>
            </>
          )}
        </div>
      </div>

      <div className="ti-messages">
        {messages.map(m => (
          <div key={m.id} className={`ti-msg ti-msg--${m.type}`}>
            <div className="ti-msg-content">
              {typeof m.content === 'string' ? m.content : JSON.stringify(m.content)}
            </div>
            <div className="ti-msg-time">{new Date(m.timestamp).toLocaleTimeString()}</div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      {!isCompleted && (
        <div className="ti-input">
          <input
            value={currentMessage}
            onChange={e => setCurrentMessage(e.target.value)}
            placeholder="Введите сообщение"
            disabled={loading}
          />
          <button onClick={sendMessage} disabled={loading || !currentMessage.trim()} className="btn btn-send">
            Отправить
          </button>
        </div>
      )}

      {isCompleted && (
        <div className="ti-completed">
          Тренировка завершена!
        </div>
      )}
    </div>
  );
};

export default TrainingInterface;
