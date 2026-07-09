import React from 'react';
import EventTimeline from './EventTimeline';
import Simulator from './Simulator';
import PromptInspector from './PromptInspector';
import Signals from './Signals';

function getStateClass(state) {
  if (!state) return '';
  const s = state.toLowerCase();
  if (s.includes('browser')) return 'browser';
  if (s.includes('comparer')) return 'comparer';
  if (s.includes('discount')) return 'discount';
  if (s.includes('abandon')) return 'abandoner';
  if (s.includes('loyal')) return 'loyal';
  return '';
}

// One-line, plain-language description of each state so a first-time viewer
// understands the verdict without reading the system prompt.
const STATE_DESCRIPTIONS = {
  Browser: 'Early-stage exploration with low purchase intent.',
  Comparer: 'Actively evaluating specific products, no commitment yet.',
  'Discount Seeker': 'Price-sensitive, hunting for codes and deals before buying.',
  'Cart Abandoner': 'Added to cart, then stalled without completing the purchase.',
  'Loyal Customer': 'Returning shopper on a fast, direct path to purchase.',
};

export default function SessionDetail({
  classification,
  events,
  originalEvents,
  onEventsChange,
  onReclassify,
  onReset,
  classifyLoading,
}) {
  const {
    state,
    confidence,
    evidence,
    recommended_action,
    prompt_sent,
    summary,
    classified_by,
    notice,
  } = classification;

  const sourceLabel = classified_by === 'gemini' ? 'LLM (Gemini)' : 'Rule-based';

  return (
    <div>
      {/* Fallback notice — makes the LLM path's availability transparent */}
      {notice && <div className="notice-banner">{notice}</div>}

      {/* Result Header */}
      <div className="result-header">
        <div className="result-state-row">
          <span className={`state-badge ${getStateClass(state)}`}>{state}</span>
          <span className="source-tag" title="Which engine produced this result">
            {sourceLabel}
          </span>
        </div>
        {STATE_DESCRIPTIONS[state] && (
          <p className="state-description">{STATE_DESCRIPTIONS[state]}</p>
        )}
        <div className="confidence-row">
          <span className="confidence-label">Confidence</span>
          <span className="confidence-value">{confidence}</span>
          <div className="confidence-bar-track">
            <div
              className="confidence-bar-fill"
              style={{ width: `${Math.min(confidence, 100)}%` }}
            />
          </div>
        </div>
      </div>

      {/* Evidence */}
      {evidence && evidence.length > 0 && (
        <>
          <h3 className="section-heading">Evidence</h3>
          <ul className="evidence-list">
            {evidence.map((item, i) => (
              <li key={i} className="evidence-item">
                <span className="evidence-marker">&rarr;</span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </>
      )}

      {/* Recommended Action */}
      {recommended_action && (
        <>
          <h3 className="section-heading">Recommended Action</h3>
          <div className="action-box">
            <div className="action-label">Site nudge</div>
            <div>{recommended_action}</div>
          </div>
        </>
      )}

      {/* Signals — the deterministic pre-processed summary the model saw */}
      <h3 className="section-heading">
        Signals <span className="section-note">— computed before the model runs</span>
      </h3>
      <Signals summary={summary} />

      {/* Event Stream */}
      <h3 className="section-heading">Event Stream</h3>
      <EventTimeline events={events} />

      {/* Simulator */}
      <Simulator
        events={events}
        originalEvents={originalEvents}
        onEventsChange={onEventsChange}
        onReclassify={onReclassify}
        onReset={onReset}
        classifyLoading={classifyLoading}
      />

      {/* Prompt Inspector */}
      <PromptInspector promptSent={prompt_sent} />
    </div>
  );
}
