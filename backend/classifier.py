from __future__ import annotations

import json
import logging
import os
from collections import Counter
from datetime import datetime

from dotenv import load_dotenv

from models import ClassifyResponse, Event, EventType, SessionSummary
from prompts import SYSTEM_PROMPT

load_dotenv()

logger = logging.getLogger(__name__)

_IDLE_GAP_THRESHOLD_MINUTES = 15.0


def preprocess(events: list[Event]) -> SessionSummary:
    """Compute a statistical summary from raw session events."""
    timestamps: list[datetime] = []
    for event in events:
        ts = event.timestamp.replace("Z", "+00:00")
        timestamps.append(datetime.fromisoformat(ts))

    if len(timestamps) >= 2:
        duration = (timestamps[-1] - timestamps[0]).total_seconds() / 60.0
    else:
        duration = 0.0

    event_type_counts: Counter[str] = Counter()
    product_view_counts: Counter[str] = Counter()
    categories: set[str] = set()
    cart_adds = 0
    cart_removes = 0
    has_checkout_start = False
    has_checkout_complete = False
    discount_lookups = 0
    has_coupon_page = False
    is_repeat_visitor = False
    has_direct_nav = False

    for event in events:
        event_type_counts[event.type.value] += 1
        meta = event.metadata or {}

        if event.type == EventType.PRODUCT_VIEW:
            pid = meta.get("product_id", "")
            if pid:
                product_view_counts[pid] += 1
            cat = meta.get("category")
            if cat:
                categories.add(cat)

        elif event.type == EventType.CATEGORY_VIEW:
            cat = meta.get("category")
            if cat:
                categories.add(cat)

        elif event.type == EventType.ADD_TO_CART:
            cart_adds += 1

        elif event.type == EventType.REMOVE_FROM_CART:
            cart_removes += 1

        elif event.type == EventType.CHECKOUT_START:
            has_checkout_start = True

        elif event.type == EventType.CHECKOUT_COMPLETE:
            has_checkout_complete = True

        elif event.type == EventType.DISCOUNT_CODE_LOOKUP:
            discount_lookups += 1

        elif event.type == EventType.COUPON_PAGE_VIEW:
            has_coupon_page = True

        if meta.get("is_repeat_visitor"):
            is_repeat_visitor = True
        if meta.get("direct_navigation"):
            has_direct_nav = True

    # Idle detection: explicit idle events + time gaps > threshold
    max_idle = 0.0
    idle_after_cart = False
    idle_after_cart_minutes = 0.0

    cart_seen = False
    for i, event in enumerate(events):
        meta = event.metadata or {}

        if event.type == EventType.ADD_TO_CART:
            cart_seen = True

        # Explicit idle events
        if event.type == EventType.IDLE:
            idle_mins = float(meta.get("duration_minutes", 0))
            max_idle = max(max_idle, idle_mins)
            if cart_seen and not has_checkout_complete:
                idle_after_cart = True
                idle_after_cart_minutes = max(idle_after_cart_minutes, idle_mins)

        # Implicit idle from time gaps between consecutive events
        if i > 0:
            gap = (timestamps[i] - timestamps[i - 1]).total_seconds() / 60.0
            if gap >= _IDLE_GAP_THRESHOLD_MINUTES:
                max_idle = max(max_idle, gap)
                if cart_seen and not has_checkout_complete:
                    idle_after_cart = True
                    idle_after_cart_minutes = max(idle_after_cart_minutes, gap)

    repeat_views = {
        pid: count
        for pid, count in product_view_counts.items()
        if count >= 2
    }

    return SessionSummary(
        total_events=len(events),
        session_duration_minutes=round(duration, 1),
        event_counts=dict(event_type_counts),
        distinct_products_viewed=len(product_view_counts),
        distinct_categories_viewed=len(categories),
        products_viewed_multiple_times=len(repeat_views),
        cart_items_added=cart_adds,
        cart_items_removed=cart_removes,
        has_checkout_start=has_checkout_start,
        has_checkout_complete=has_checkout_complete,
        discount_code_lookups=discount_lookups,
        has_coupon_page_view=has_coupon_page,
        max_idle_minutes=round(max_idle, 1),
        idle_after_cart=idle_after_cart,
        idle_after_cart_minutes=round(idle_after_cart_minutes, 1),
        is_repeat_visitor=is_repeat_visitor,
        has_direct_navigation=has_direct_nav,
        repeat_product_views=repeat_views,
    )


def format_events_for_prompt(events: list[Event]) -> str:
    """Format events as a numbered log for the LLM prompt."""
    lines: list[str] = []
    for i, event in enumerate(events, start=1):
        ts = event.timestamp
        try:
            time_part = datetime.fromisoformat(
                ts.replace("Z", "+00:00")
            ).strftime("%H:%M:%S")
        except ValueError:
            time_part = ts

        meta = event.metadata or {}
        detail_parts: list[str] = []

        product_name = meta.get("product_name")
        product_id = meta.get("product_id")
        price = meta.get("price")
        category = meta.get("category")

        if product_name:
            label = product_name
            if product_id:
                label += f" ({product_id})"
            detail_parts.append(label)
        elif product_id:
            detail_parts.append(product_id)

        if price is not None:
            detail_parts.append(f"${price}")
        if category:
            detail_parts.append(f"[{category}]")

        # Include other metadata not already shown
        shown_keys = {"product_name", "product_id", "price", "category"}
        extras = {k: v for k, v in meta.items() if k not in shown_keys}
        if extras:
            detail_parts.append(
                " ".join(f"{k}={v}" for k, v in extras.items())
            )

        detail = " — " + " ".join(detail_parts) if detail_parts else ""
        lines.append(f"{i}. [{time_part}] {event.type.value}{detail}")

    return "\n".join(lines)


def format_summary_for_prompt(summary: SessionSummary) -> str:
    """Format the session summary as a readable block for the LLM prompt."""
    event_counts_str = ", ".join(
        f"{k}: {v}" for k, v in sorted(summary.event_counts.items())
    )
    repeat_views_str = ", ".join(
        f"{pid}: {count}x" for pid, count in summary.repeat_product_views.items()
    ) or "none"

    return (
        "## Session Summary\n"
        f"- Total events: {summary.total_events}\n"
        f"- Duration: {summary.session_duration_minutes} minutes\n"
        f"- Event counts: {event_counts_str}\n"
        f"- Distinct products viewed: {summary.distinct_products_viewed}\n"
        f"- Distinct categories viewed: {summary.distinct_categories_viewed}\n"
        f"- Products viewed multiple times: {summary.products_viewed_multiple_times}\n"
        f"- Cart items added: {summary.cart_items_added}\n"
        f"- Cart items removed: {summary.cart_items_removed}\n"
        f"- Checkout started: {summary.has_checkout_start}\n"
        f"- Checkout completed: {summary.has_checkout_complete}\n"
        f"- Discount code lookups: {summary.discount_code_lookups}\n"
        f"- Coupon page viewed: {summary.has_coupon_page_view}\n"
        f"- Max idle time: {summary.max_idle_minutes} minutes\n"
        f"- Idle after cart: {summary.idle_after_cart}\n"
        f"- Idle after cart duration: {summary.idle_after_cart_minutes} minutes\n"
        f"- Repeat visitor: {summary.is_repeat_visitor}\n"
        f"- Direct navigation: {summary.has_direct_navigation}\n"
        f"- Repeat product views: {repeat_views_str}\n"
    )


# ---------------------------------------------------------------------------
# Rule-based classifier (deterministic fallback)
# ---------------------------------------------------------------------------

def _get_product_names(events: list[Event]) -> dict[str, str]:
    """Build product_id -> product_name mapping from events."""
    names: dict[str, str] = {}
    for event in events:
        meta = event.metadata or {}
        pid = meta.get("product_id")
        pname = meta.get("product_name")
        if pid and pname:
            names[pid] = pname
    return names


def _classify_rules(summary: SessionSummary, events: list[Event]) -> dict:
    """Apply deterministic rules to classify a session. Returns a dict with
    state, confidence, evidence, and recommended_action."""
    scores: dict[str, float] = {
        "Browser": 0,
        "Comparer": 0,
        "Discount Seeker": 0,
        "Cart Abandoner": 0,
        "Loyal Customer": 0,
    }
    evidence_map: dict[str, list[str]] = {k: [] for k in scores}
    product_names = _get_product_names(events)

    # --- Browser signals ---
    page_views = summary.event_counts.get("page_view", 0)
    cat_views = summary.event_counts.get("category_view", 0)
    product_views = summary.event_counts.get("product_view", 0)
    browse_events = page_views + cat_views

    if browse_events >= 3 and summary.cart_items_added == 0:
        scores["Browser"] += 30
        evidence_map["Browser"].append(
            f"{browse_events} browsing events (page/category views) with no cart activity"
        )
    if product_views == 0 and browse_events > 0:
        scores["Browser"] += 25
        evidence_map["Browser"].append("No product views — pure browsing behavior")
    elif product_views > 0 and summary.products_viewed_multiple_times == 0 and summary.cart_items_added == 0:
        scores["Browser"] += 15
        evidence_map["Browser"].append(
            f"Viewed {summary.distinct_products_viewed} product(s) without returning to any"
        )
    if not summary.has_checkout_start and summary.cart_items_added == 0:
        scores["Browser"] += 10

    # --- Comparer signals ---
    if summary.products_viewed_multiple_times >= 2:
        repeat_desc = ", ".join(
            f"{product_names.get(pid, pid)} ({count}x)"
            for pid, count in summary.repeat_product_views.items()
        )
        scores["Comparer"] += 35
        evidence_map["Comparer"].append(
            f"Repeat views on {summary.products_viewed_multiple_times} products: {repeat_desc}"
        )
    elif summary.products_viewed_multiple_times == 1:
        pid, count = next(iter(summary.repeat_product_views.items()))
        scores["Comparer"] += 15
        evidence_map["Comparer"].append(
            f"Viewed {product_names.get(pid, pid)} {count} times"
        )

    if summary.distinct_products_viewed >= 3 and summary.distinct_categories_viewed <= 2:
        scores["Comparer"] += 20
        evidence_map["Comparer"].append(
            f"Compared {summary.distinct_products_viewed} products within {summary.distinct_categories_viewed} categor{'y' if summary.distinct_categories_viewed == 1 else 'ies'}"
        )
    if product_views >= 5:
        scores["Comparer"] += 10
        evidence_map["Comparer"].append(f"{product_views} total product views — heavy comparison activity")

    # Reduce comparer score if checkout completed
    if summary.has_checkout_complete:
        scores["Comparer"] -= 15

    # --- Discount Seeker signals ---
    if summary.has_coupon_page_view:
        scores["Discount Seeker"] += 20
        evidence_map["Discount Seeker"].append("Visited the coupon/promotions page")
    if summary.discount_code_lookups >= 2:
        scores["Discount Seeker"] += 30
        evidence_map["Discount Seeker"].append(
            f"Looked up {summary.discount_code_lookups} discount codes"
        )
    elif summary.discount_code_lookups == 1:
        scores["Discount Seeker"] += 15
        evidence_map["Discount Seeker"].append("Looked up 1 discount code")
    if summary.has_coupon_page_view and summary.discount_code_lookups >= 1:
        scores["Discount Seeker"] += 10
        evidence_map["Discount Seeker"].append(
            "Combination of coupon page visit + code lookups — strong discount-seeking pattern"
        )
    if summary.has_checkout_start and not summary.has_checkout_complete and summary.discount_code_lookups >= 1:
        scores["Discount Seeker"] += 10
        evidence_map["Discount Seeker"].append(
            "Started checkout but did not complete — hesitation at price point"
        )
    if summary.cart_items_removed > 0 and summary.discount_code_lookups >= 1:
        scores["Discount Seeker"] += 5
        evidence_map["Discount Seeker"].append("Removed item from cart — price sensitivity")

    # --- Cart Abandoner signals ---
    # Hard rule: cart + idle >= 15 min + no checkout complete
    if summary.idle_after_cart and summary.idle_after_cart_minutes >= 15 and not summary.has_checkout_complete:
        scores["Cart Abandoner"] += 45
        evidence_map["Cart Abandoner"].append(
            f"Added to cart then went idle for {summary.idle_after_cart_minutes} minutes with no purchase — strong abandonment signal"
        )
    elif summary.cart_items_added > 0 and not summary.has_checkout_complete:
        scores["Cart Abandoner"] += 25
        evidence_map["Cart Abandoner"].append(
            f"Added {summary.cart_items_added} item(s) to cart without completing purchase"
        )
    if summary.has_checkout_start and not summary.has_checkout_complete:
        scores["Cart Abandoner"] += 10
        evidence_map["Cart Abandoner"].append("Started checkout but did not complete")
    if summary.idle_after_cart and not summary.has_checkout_complete:
        scores["Cart Abandoner"] += 10

    # --- Loyal Customer signals ---
    if summary.is_repeat_visitor:
        scores["Loyal Customer"] += 20
        evidence_map["Loyal Customer"].append("Returning visitor (repeat session)")
    if summary.has_direct_navigation:
        scores["Loyal Customer"] += 15
        evidence_map["Loyal Customer"].append("Direct navigation to product — knows what they want")
    if summary.has_checkout_complete:
        scores["Loyal Customer"] += 20
        evidence_map["Loyal Customer"].append("Completed purchase")
    if summary.is_repeat_visitor and summary.has_checkout_complete:
        scores["Loyal Customer"] += 10
        evidence_map["Loyal Customer"].append("Repeat visitor who completed checkout — loyalty pattern")
    if summary.has_checkout_complete and summary.session_duration_minutes <= 5:
        scores["Loyal Customer"] += 15
        evidence_map["Loyal Customer"].append(
            f"Fast checkout in {summary.session_duration_minutes} minutes — low-friction purchase"
        )
    if summary.has_checkout_complete and browse_events <= 2:
        scores["Loyal Customer"] += 10
        evidence_map["Loyal Customer"].append("Minimal browsing before purchase — high intent")

    # --- Pick the winner ---
    best_state = max(scores, key=lambda k: scores[k])
    best_score = scores[best_state]
    total_score = sum(scores.values())

    # Calculate confidence: ratio of best score to total, scaled to 0-100
    if total_score > 0:
        confidence = int(round((best_score / total_score) * 100))
    else:
        confidence = 50
        best_state = "Browser"
        evidence_map["Browser"].append("Insufficient signal — defaulting to Browser")

    confidence = max(25, min(95, confidence))

    # --- Recommended action ---
    actions = {
        "Browser": "Show trending products or personalized category recommendations to increase engagement",
        "Comparer": "Show a side-by-side comparison table for the products being evaluated",
        "Discount Seeker": "Surface a time-limited 10% discount to convert before the session ends",
        "Cart Abandoner": "Send a cart reminder email in 1 hour with the abandoned items",
        "Loyal Customer": "Show a loyalty perk banner with early access or free shipping",
    }

    # Try to personalize the action with product names
    if best_state == "Comparer" and summary.repeat_product_views:
        pids = list(summary.repeat_product_views.keys())[:3]
        names = [product_names.get(pid, pid) for pid in pids]
        actions["Comparer"] = f"Show comparison table for {' vs '.join(names)}"
    elif best_state == "Cart Abandoner":
        cart_products = [
            (e.metadata or {}).get("product_name", (e.metadata or {}).get("product_id", "items"))
            for e in events if e.type == EventType.ADD_TO_CART
        ]
        if cart_products:
            actions["Cart Abandoner"] = f"Send cart abandonment email in 1 hour for {', '.join(cart_products[:2])}"
    elif best_state == "Discount Seeker":
        viewed = [
            (e.metadata or {}).get("product_name")
            for e in events if e.type == EventType.PRODUCT_VIEW and (e.metadata or {}).get("product_name")
        ]
        if viewed:
            actions["Discount Seeker"] = f"Surface a time-limited 10% discount on {viewed[0]}"

    return {
        "state": best_state,
        "confidence": confidence,
        "evidence": evidence_map[best_state],
        "recommended_action": actions[best_state],
    }


# ---------------------------------------------------------------------------
# Gemini-powered classifier (primary)
# ---------------------------------------------------------------------------

def _classify_gemini(events: list[Event], summary: SessionSummary, full_prompt: str, user_message: str) -> dict:
    """Call Gemini with function calling for structured classification output.
    Retries up to 3 times on rate-limit (429) errors."""
    import re
    import time

    from google import genai
    from google.genai import types

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not set")

    client = genai.Client(api_key=api_key)
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    classify_fn = types.FunctionDeclaration(
        name="classify_shopper",
        description="Classify the shopper into a behavioral state based on session analysis.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "state": types.Schema(
                    type=types.Type.STRING,
                    enum=[
                        "Browser",
                        "Comparer",
                        "Discount Seeker",
                        "Cart Abandoner",
                        "Loyal Customer",
                    ],
                    description="The classified behavioral state.",
                ),
                "confidence": types.Schema(
                    type=types.Type.INTEGER,
                    description="Confidence score from 0 to 100.",
                ),
                "evidence": types.Schema(
                    type=types.Type.ARRAY,
                    items=types.Schema(type=types.Type.STRING),
                    description="Specific evidence items from the session.",
                ),
                "recommended_action": types.Schema(
                    type=types.Type.STRING,
                    description="A specific, actionable nudge for this shopper.",
                ),
            },
            required=["state", "confidence", "evidence", "recommended_action"],
        ),
    )

    tool = types.Tool(function_declarations=[classify_fn])
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=[tool],
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(
                mode="ANY",
                allowed_function_names=["classify_shopper"],
            )
        ),
    )

    # Retry loop for rate-limit errors
    max_retries = 1
    last_error = None
    for attempt in range(max_retries + 1):
        try:
            response = client.models.generate_content(
                model=model,
                contents=user_message,
                config=config,
            )
            break  # Success — exit retry loop
        except Exception as exc:
            last_error = exc
            error_str = str(exc)
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                # Extract retry delay from error message if present
                delay_match = re.search(r"retry in (\d+(?:\.\d+)?)s", error_str)
                wait_seconds = float(delay_match.group(1)) if delay_match else 5
                wait_seconds = min(wait_seconds + 1, 10)  # Cap at 10s to avoid UI hanging
                if attempt < max_retries:
                    logger.info(
                        "Rate limited (attempt %d/%d), waiting %.1fs before retry...",
                        attempt + 1, max_retries + 1, wait_seconds,
                    )
                    time.sleep(wait_seconds)
                    continue
            # Non-retryable error or exhausted retries
            raise last_error

    if not response.candidates:
        raise ValueError("Gemini returned no candidates.")

    parts = response.candidates[0].content.parts
    if not parts:
        raise ValueError("Gemini response contained no parts.")

    function_call = parts[0].function_call
    if not function_call or function_call.name != "classify_shopper":
        raise ValueError("Gemini did not return a classify_shopper function call.")

    result = dict(function_call.args)

    required_fields = {"state", "confidence", "evidence", "recommended_action"}
    missing = required_fields - set(result.keys())
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(sorted(missing))}")

    confidence = int(result["confidence"])
    if not (0 <= confidence <= 100):
        raise ValueError(f"Confidence {confidence} outside 0-100 range.")

    evidence = result["evidence"]
    if isinstance(evidence, str):
        evidence = [evidence]
    evidence = [str(item) for item in evidence]

    return {
        "state": result["state"],
        "confidence": confidence,
        "evidence": evidence,
        "recommended_action": str(result["recommended_action"]),
    }


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def classify(events: list[Event]) -> ClassifyResponse:
    """Classify shopper behavior. Uses Gemini when available, falls back to
    deterministic rules otherwise. Either path produces the same response shape."""
    summary = preprocess(events)
    user_message = (
        format_summary_for_prompt(summary)
        + "\n## Event Log\n"
        + format_events_for_prompt(events)
    )
    full_prompt = f"### System\n{SYSTEM_PROMPT}\n\n### User\n{user_message}"

    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    result = None
    classified_by = "rules"
    notice: str | None = None

    if api_key:
        try:
            result = _classify_gemini(events, summary, full_prompt, user_message)
            classified_by = "gemini"
            logger.info("Classification via Gemini succeeded.")
        except Exception as exc:
            logger.warning("Gemini call failed, falling back to rules: %s", exc)
            notice = (
                f"LLM classification unavailable ({_short_error(exc)}). "
                "Showing the deterministic rule-based result instead."
            )
    else:
        notice = (
            "No GEMINI_API_KEY configured. Showing the deterministic "
            "rule-based result instead of the LLM classification."
        )

    if result is None:
        result = _classify_rules(summary, events)
        logger.info("Classification via deterministic rules.")

    return ClassifyResponse(
        state=result["state"],
        confidence=result["confidence"],
        evidence=result["evidence"],
        recommended_action=result["recommended_action"],
        summary=summary,
        prompt_sent=full_prompt,
        classified_by=classified_by,
        notice=notice,
    )


def _short_error(exc: Exception) -> str:
    """Reduce a provider exception to a short, human-readable reason."""
    text = str(exc)
    if "429" in text or "RESOURCE_EXHAUSTED" in text:
        return "API quota exceeded"
    if "401" in text or "API_KEY_INVALID" in text or "PERMISSION_DENIED" in text:
        return "invalid API key"
    if "404" in text:
        return "model not found"
    # Fall back to the exception class name to avoid dumping a huge payload.
    return type(exc).__name__
