import React from 'react';

function formatTime(timestamp) {
  if (!timestamp) return '--:--:--';
  try {
    const d = new Date(timestamp);
    return d.toISOString().slice(11, 19);
  } catch {
    return '--:--:--';
  }
}

function getEventMeta(event) {
  const m = event.metadata || {};
  switch (event.type) {
    case 'product_view':
      return [
        m.product_name || m.product_id || 'Unknown',
        m.sku ? `(${m.sku})` : '',
        m.price != null ? `$${m.price}` : '',
        m.category ? `[${m.category}]` : '',
      ]
        .filter(Boolean)
        .join(' ');
    case 'page_view':
      return m.page || '';
    case 'category_view':
      return m.category || '';
    case 'add_to_cart':
    case 'remove_from_cart':
      return [m.product_name || m.product_id || '', m.price != null ? `$${m.price}` : '']
        .filter(Boolean)
        .join(' ');
    case 'discount_code_lookup':
      return [
        m.code ? `Code: ${m.code}` : '',
        m.valid != null ? `(${m.valid ? 'valid' : 'invalid'})` : '',
      ]
        .filter(Boolean)
        .join(' ');
    case 'coupon_page_view':
      return m.page || 'Coupon page';
    case 'checkout_start':
      return 'Checkout initiated';
    case 'checkout_complete':
      return m.order_total != null ? `Order total: $${m.order_total}` : 'Order complete';
    case 'idle':
      return m.duration_minutes != null ? `${m.duration_minutes} min idle` : 'Idle';
    case 'search':
      return m.query || '';
    default:
      return JSON.stringify(m);
  }
}

function getEventTypeClass(type) {
  return type || '';
}

export default function EventTimeline({ events }) {
  if (!events || events.length === 0) {
    return <div className="detail-empty">No events</div>;
  }

  return (
    <ul className="timeline">
      {events.map((event, i) => (
        <li key={i} className="timeline-event">
          <span className="timeline-time">{formatTime(event.timestamp)}</span>
          <span className={`event-type ${getEventTypeClass(event.type)}`}>
            {event.type}
          </span>
          <span className="timeline-meta">{getEventMeta(event)}</span>
        </li>
      ))}
    </ul>
  );
}
