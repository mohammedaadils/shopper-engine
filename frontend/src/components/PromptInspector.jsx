import React, { useState } from 'react';

export default function PromptInspector({ promptSent }) {
  const [isOpen, setIsOpen] = useState(false);

  if (!promptSent) return null;

  return (
    <div className="collapsible">
      <div className="collapsible-header" onClick={() => setIsOpen(!isOpen)}>
        <span>View prompt sent to model</span>
        <span className="collapsible-indicator">{isOpen ? '\u25be' : '\u25b8'}</span>
      </div>
      {isOpen && (
        <div className="collapsible-body">
          <div className="prompt-content">{promptSent}</div>
        </div>
      )}
    </div>
  );
}
