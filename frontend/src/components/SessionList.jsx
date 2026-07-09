import React from 'react';

export default function SessionList({ sessions, selectedId, onSelect }) {
  return (
    <div>
      {sessions.map((session) => (
        <div
          key={session.id}
          className={`session-item${selectedId === session.id ? ' active' : ''}`}
          onClick={() => onSelect(session.id)}
        >
          <div className="session-label">{session.label}</div>
          <div className="session-meta">{session.event_count} events</div>
        </div>
      ))}
    </div>
  );
}
