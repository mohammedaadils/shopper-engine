from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class EventType(str, Enum):
    """Supported shopper event types within an ecommerce session."""

    PAGE_VIEW = "page_view"
    PRODUCT_VIEW = "product_view"
    CATEGORY_VIEW = "category_view"
    ADD_TO_CART = "add_to_cart"
    REMOVE_FROM_CART = "remove_from_cart"
    CHECKOUT_START = "checkout_start"
    CHECKOUT_COMPLETE = "checkout_complete"
    DISCOUNT_CODE_LOOKUP = "discount_code_lookup"
    COUPON_PAGE_VIEW = "coupon_page_view"
    SEARCH = "search"
    IDLE = "idle"


class Event(BaseModel):
    """A single behavioural event recorded during a shopper session."""

    type: EventType
    timestamp: str
    metadata: dict[str, Any] | None = None


class Session(BaseModel):
    """A complete shopper session containing an ordered list of events."""

    id: str
    label: str
    events: list[Event]


class SessionListItem(BaseModel):
    """Lightweight session descriptor used in list endpoints."""

    id: str
    label: str
    event_count: int


class ShopperState(str, Enum):
    """Mutually-exclusive behavioural states a shopper can be classified as."""

    BROWSER = "Browser"
    COMPARER = "Comparer"
    DISCOUNT_SEEKER = "Discount Seeker"
    CART_ABANDONER = "Cart Abandoner"
    LOYAL_CUSTOMER = "Loyal Customer"


class SessionSummary(BaseModel):
    """Pre-processed statistical summary of a shopper session."""

    total_events: int
    session_duration_minutes: float
    event_counts: dict[str, int]
    distinct_products_viewed: int
    distinct_categories_viewed: int
    products_viewed_multiple_times: int
    cart_items_added: int
    cart_items_removed: int
    has_checkout_start: bool
    has_checkout_complete: bool
    discount_code_lookups: int
    has_coupon_page_view: bool
    max_idle_minutes: float
    idle_after_cart: bool
    idle_after_cart_minutes: float
    is_repeat_visitor: bool
    has_direct_navigation: bool
    repeat_product_views: dict[str, int]


class ClassifyRequest(BaseModel):
    """Incoming request payload for the classification endpoint."""

    events: list[Event]


class ClassifyResponse(BaseModel):
    """Classification result returned by the engine."""

    state: str
    confidence: int = Field(ge=0, le=100)
    evidence: list[str]
    recommended_action: str
    summary: SessionSummary
    prompt_sent: str
    classified_by: str = Field(
        description="Which engine produced this result: 'gemini' or 'rules'."
    )
    notice: str | None = Field(
        default=None,
        description=(
            "Explanation shown to the user when the LLM path was unavailable "
            "and the deterministic fallback was used."
        ),
    )
