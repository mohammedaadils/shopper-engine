import React from 'react';

// The deterministic SessionSummary the backend computes before calling the
// model. Surfacing it here makes the classification legible: the reviewer can
// see the exact pre-processed signals the LLM weighed, not just the verdict.
function boolText(v) {
  return v ? 'yes' : 'no';
}

export default function Signals({ summary }) {
  if (!summary) return null;

  const repeatViews = summary.repeat_product_views || {};
  const repeatViewsText =
    Object.keys(repeatViews).length > 0
      ? Object.entries(repeatViews)
          .map(([pid, count]) => `${pid} (${count}x)`)
          .join(', ')
      : 'none';

  const rows = [
    ['Duration', `${summary.session_duration_minutes} min`],
    ['Total events', summary.total_events],
    ['Distinct products viewed', summary.distinct_products_viewed],
    ['Distinct categories', summary.distinct_categories_viewed],
    ['Products viewed 2+ times', summary.products_viewed_multiple_times],
    ['Repeat product views', repeatViewsText],
    ['Cart adds / removes', `${summary.cart_items_added} / ${summary.cart_items_removed}`],
    ['Checkout started', boolText(summary.has_checkout_start)],
    ['Checkout completed', boolText(summary.has_checkout_complete)],
    ['Discount code lookups', summary.discount_code_lookups],
    ['Coupon page viewed', boolText(summary.has_coupon_page_view)],
    ['Max idle', `${summary.max_idle_minutes} min`],
    [
      'Idle after cart',
      summary.idle_after_cart
        ? `yes (${summary.idle_after_cart_minutes} min)`
        : 'no',
    ],
    ['Repeat visitor', boolText(summary.is_repeat_visitor)],
    ['Direct navigation', boolText(summary.has_direct_navigation)],
  ];

  return (
    <dl className="signals-grid">
      {rows.map(([label, value]) => (
        <div className="signals-row" key={label}>
          <dt className="signals-label">{label}</dt>
          <dd className="signals-value">{value}</dd>
        </div>
      ))}
    </dl>
  );
}
