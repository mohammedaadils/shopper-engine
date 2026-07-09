import React, { useState, useEffect, useCallback } from 'react';
import SessionList from './components/SessionList';
import SessionDetail from './components/SessionDetail';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function App() {
  const [sessions, setSessions] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [events, setEvents] = useState([]);
  const [originalEvents, setOriginalEvents] = useState([]);
  const [classification, setClassification] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const classifyEvents = useCallback(async (evts) => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/classify`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ events: evts }),
      });
      if (!res.ok) throw new Error(`Classification failed (${res.status})`);
      const data = await res.json();
      setClassification(data);
    } catch (err) {
      setError(err.message || 'Classification request failed');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    async function loadSessions() {
      try {
        const res = await fetch(`${API_BASE}/sessions`);
        if (!res.ok) throw new Error(`Failed to load sessions (${res.status})`);
        const data = await res.json();
        setSessions(data);
        if (data.length > 0) {
          handleSelectSession(data[0].id);
        }
      } catch (err) {
        setError(err.message || 'Failed to load sessions');
      }
    }
    loadSessions();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function handleSelectSession(id) {
    setSelectedId(id);
    setClassification(null);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/sessions/${id}`);
      if (!res.ok) throw new Error(`Failed to load session (${res.status})`);
      const data = await res.json();
      setEvents(data.events);
      setOriginalEvents(data.events);
      classifyEvents(data.events);
    } catch (err) {
      setError(err.message || 'Failed to load session');
    }
  }

  function handleEventsChange(newEvents) {
    setEvents(newEvents);
  }

  function handleReclassify() {
    classifyEvents(events);
  }

  function handleReset() {
    setEvents(originalEvents);
    classifyEvents(originalEvents);
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="app-title">Shopper Session Classifier</div>
        <div className="app-subtitle">
          Classifies an ecommerce event stream into a behavioral state, with
          confidence, evidence, and a recommended site nudge.
        </div>
      </header>
      <div className="sidebar">
        <div className="sidebar-header">Sessions</div>
        <SessionList
          sessions={sessions}
          selectedId={selectedId}
          onSelect={handleSelectSession}
        />
      </div>
      <div className="detail-panel">
        {!selectedId && (
          <div className="detail-empty">Select a session to classify</div>
        )}
        {loading && <div className="loading">Classifying session...</div>}
        {error && !loading && <div className="error-message">{error}</div>}
        {classification && !loading && (
          <SessionDetail
            classification={classification}
            events={events}
            originalEvents={originalEvents}
            onEventsChange={handleEventsChange}
            onReclassify={handleReclassify}
            onReset={handleReset}
            classifyLoading={loading}
          />
        )}
      </div>
    </div>
  );
}
