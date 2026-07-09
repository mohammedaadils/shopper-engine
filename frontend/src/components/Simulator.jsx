import React, { useState } from 'react';

const EVENT_TYPES = [
  'page_view',
  'product_view',
  'category_view',
  'add_to_cart',
  'remove_from_cart',
  'checkout_start',
  'checkout_complete',
  'discount_code_lookup',
  'coupon_page_view',
  'search',
  'idle',
];

const META_FIELDS = {
  product_view: [
    { key: 'product_id', label: 'Product ID', type: 'text' },
    { key: 'product_name', label: 'Name', type: 'text' },
    { key: 'category', label: 'Category', type: 'text' },
    { key: 'price', label: 'Price', type: 'number' },
  ],
  add_to_cart: [
    { key: 'product_id', label: 'Product ID', type: 'text' },
    { key: 'product_name', label: 'Name', type: 'text' },
    { key: 'price', label: 'Price', type: 'number' },
  ],
  remove_from_cart: [
    { key: 'product_id', label: 'Product ID', type: 'text' },
    { key: 'product_name', label: 'Name', type: 'text' },
    { key: 'price', label: 'Price', type: 'number' },
  ],
  page_view: [{ key: 'page', label: 'Page', type: 'text' }],
  category_view: [{ key: 'category', label: 'Category', type: 'text' }],
  discount_code_lookup: [{ key: 'code', label: 'Code', type: 'text' }],
  idle: [{ key: 'duration_minutes', label: 'Duration (min)', type: 'number' }],
  checkout_complete: [{ key: 'order_total', label: 'Order Total', type: 'number' }],
  search: [{ key: 'query', label: 'Query', type: 'text' }],
  checkout_start: [],
  coupon_page_view: [{ key: 'page', label: 'Page', type: 'text' }],
};

function generateTimestamp(events) {
  if (events.length > 0) {
    const last = events[events.length - 1];
    if (last.timestamp) {
      try {
        const d = new Date(last.timestamp);
        d.setMinutes(d.getMinutes() + 2);
        return d.toISOString();
      } catch {
        // fall through
      }
    }
  }
  return new Date().toISOString();
}

export default function Simulator({
  events,
  originalEvents,
  onEventsChange,
  onReclassify,
  onReset,
  classifyLoading,
}) {
  const [isOpen, setIsOpen] = useState(false);
  const [showAddForm, setShowAddForm] = useState(false);
  const [newEventType, setNewEventType] = useState(EVENT_TYPES[0]);
  const [newEventMeta, setNewEventMeta] = useState({});

  const isModified = JSON.stringify(events) !== JSON.stringify(originalEvents);

  function handleRemoveEvent(index) {
    const next = events.filter((_, i) => i !== index);
    onEventsChange(next);
  }

  function handleAddEvent() {
    const metadata = {};
    const fields = META_FIELDS[newEventType] || [];
    for (const f of fields) {
      const val = newEventMeta[f.key];
      if (val !== undefined && val !== '') {
        metadata[f.key] = f.type === 'number' ? Number(val) : val;
      }
    }
    const newEvent = {
      type: newEventType,
      timestamp: generateTimestamp(events),
      metadata,
    };
    onEventsChange([...events, newEvent]);
    setNewEventMeta({});
    setShowAddForm(false);
  }

  function handleMetaChange(key, value) {
    setNewEventMeta((prev) => ({ ...prev, [key]: value }));
  }

  const fields = META_FIELDS[newEventType] || [];

  return (
    <div className="collapsible">
      <div className="collapsible-header" onClick={() => setIsOpen(!isOpen)}>
        <span>Event Simulator</span>
        <span className="collapsible-indicator">{isOpen ? '\u25be' : '\u25b8'}</span>
      </div>
      {isOpen && (
        <div className="collapsible-body">
          {/* Event list */}
          {events.map((evt, i) => (
            <div key={i} className="sim-event-row">
              <div className="sim-event-info">
                <span className={`event-type ${evt.type}`}>{evt.type}</span>
              </div>
              <button
                className="sim-remove-btn"
                onClick={() => handleRemoveEvent(i)}
                title="Remove event"
              >
                x
              </button>
            </div>
          ))}

          {/* Add event form toggle */}
          {!showAddForm && (
            <div className="sim-actions" style={{ marginTop: 'var(--space-3)' }}>
              <button
                className="btn btn-secondary"
                onClick={() => setShowAddForm(true)}
              >
                Add Event
              </button>
            </div>
          )}

          {/* Add event form */}
          {showAddForm && (
            <div className="add-event-form">
              <div className="form-row">
                <span className="form-label">Type</span>
                <select
                  className="form-select"
                  value={newEventType}
                  onChange={(e) => {
                    setNewEventType(e.target.value);
                    setNewEventMeta({});
                  }}
                >
                  {EVENT_TYPES.map((t) => (
                    <option key={t} value={t}>
                      {t}
                    </option>
                  ))}
                </select>
              </div>
              {fields.map((f) => (
                <div key={f.key} className="form-row">
                  <span className="form-label">{f.label}</span>
                  <input
                    className="form-input"
                    type={f.type}
                    value={newEventMeta[f.key] || ''}
                    onChange={(e) => handleMetaChange(f.key, e.target.value)}
                    placeholder={f.label}
                  />
                </div>
              ))}
              <div className="form-row">
                <button className="btn btn-primary" onClick={handleAddEvent}>
                  Add
                </button>
                <button
                  className="btn btn-secondary"
                  onClick={() => {
                    setShowAddForm(false);
                    setNewEventMeta({});
                  }}
                >
                  Cancel
                </button>
              </div>
            </div>
          )}

          {/* Actions */}
          <div className="sim-actions">
            <button
              className="btn btn-primary"
              onClick={onReclassify}
              disabled={classifyLoading}
            >
              Re-classify
            </button>
            <button className="btn btn-secondary" onClick={onReset}>
              Reset
            </button>
            {isModified && <span className="sim-modified">Modified</span>}
          </div>
        </div>
      )}
    </div>
  );
}
