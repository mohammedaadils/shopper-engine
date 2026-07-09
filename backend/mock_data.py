from __future__ import annotations

from models import Event, EventType, Session

SESSIONS: list[Session] = [
    # ------------------------------------------------------------------
    # Session 1 — Casual Browser (Women's Fashion)
    # Expected classification: Browser
    # ------------------------------------------------------------------
    Session(
        id="session-1",
        label="Casual Browser — Women's Fashion",
        events=[
            Event(
                type=EventType.PAGE_VIEW,
                timestamp="2024-01-15T10:00:00Z",
                metadata={"page": "/", "referrer": "google.com"},
            ),
            Event(
                type=EventType.CATEGORY_VIEW,
                timestamp="2024-01-15T10:01:30Z",
                metadata={"category": "women-clothing"},
            ),
            Event(
                type=EventType.PAGE_VIEW,
                timestamp="2024-01-15T10:03:00Z",
                metadata={"page": "/about"},
            ),
            Event(
                type=EventType.CATEGORY_VIEW,
                timestamp="2024-01-15T10:05:15Z",
                metadata={"category": "accessories"},
            ),
            Event(
                type=EventType.PAGE_VIEW,
                timestamp="2024-01-15T10:06:45Z",
                metadata={"page": "/blog/summer-trends"},
            ),
            Event(
                type=EventType.CATEGORY_VIEW,
                timestamp="2024-01-15T10:08:00Z",
                metadata={"category": "shoes"},
            ),
        ],
    ),
    # ------------------------------------------------------------------
    # Session 2 — Running Shoe Comparison
    # Expected classification: Comparer
    # ------------------------------------------------------------------
    Session(
        id="session-2",
        label="Running Shoe Comparison",
        events=[
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-15T11:00:00Z",
                metadata={
                    "product_id": "sku-201",
                    "product_name": "Nike Air Max 90",
                    "category": "running-shoes",
                    "price": 129.99,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-15T11:02:30Z",
                metadata={
                    "product_id": "sku-202",
                    "product_name": "Adidas Ultraboost",
                    "category": "running-shoes",
                    "price": 179.99,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-15T11:05:00Z",
                metadata={
                    "product_id": "sku-201",
                    "product_name": "Nike Air Max 90",
                    "category": "running-shoes",
                    "price": 129.99,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-15T11:07:30Z",
                metadata={
                    "product_id": "sku-203",
                    "product_name": "New Balance 574",
                    "category": "running-shoes",
                    "price": 89.99,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-15T11:10:00Z",
                metadata={
                    "product_id": "sku-202",
                    "product_name": "Adidas Ultraboost",
                    "category": "running-shoes",
                    "price": 179.99,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-15T11:12:00Z",
                metadata={
                    "product_id": "sku-201",
                    "product_name": "Nike Air Max 90",
                    "category": "running-shoes",
                    "price": 129.99,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-15T11:15:00Z",
                metadata={
                    "product_id": "sku-203",
                    "product_name": "New Balance 574",
                    "category": "running-shoes",
                    "price": 89.99,
                },
            ),
        ],
    ),
    # ------------------------------------------------------------------
    # Session 3 — Coupon Hunter (Leather Jacket)
    # Expected classification: Discount Seeker
    # ------------------------------------------------------------------
    Session(
        id="session-3",
        label="Coupon Hunter — Leather Jacket",
        events=[
            Event(
                type=EventType.PAGE_VIEW,
                timestamp="2024-01-15T14:00:00Z",
                metadata={"page": "/"},
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-15T14:01:30Z",
                metadata={
                    "product_id": "sku-301",
                    "product_name": "Classic Leather Jacket",
                    "category": "outerwear",
                    "price": 249.99,
                },
            ),
            Event(
                type=EventType.COUPON_PAGE_VIEW,
                timestamp="2024-01-15T14:03:00Z",
                metadata={"page": "/coupons"},
            ),
            Event(
                type=EventType.DISCOUNT_CODE_LOOKUP,
                timestamp="2024-01-15T14:04:30Z",
                metadata={"code": "SAVE20", "valid": False},
            ),
            Event(
                type=EventType.DISCOUNT_CODE_LOOKUP,
                timestamp="2024-01-15T14:06:00Z",
                metadata={
                    "code": "WINTER15",
                    "valid": True,
                    "discount_percent": 15,
                },
            ),
            Event(
                type=EventType.ADD_TO_CART,
                timestamp="2024-01-15T14:07:00Z",
                metadata={
                    "product_id": "sku-301",
                    "product_name": "Classic Leather Jacket",
                    "category": "outerwear",
                    "price": 249.99,
                },
            ),
            Event(
                type=EventType.CHECKOUT_START,
                timestamp="2024-01-15T14:08:30Z",
                metadata={},
            ),
            Event(
                type=EventType.DISCOUNT_CODE_LOOKUP,
                timestamp="2024-01-15T14:10:00Z",
                metadata={"code": "FIRST10", "valid": False},
            ),
        ],
    ),
    # ------------------------------------------------------------------
    # Session 4 — Abandoned Audio Cart
    # Expected classification: Cart Abandoner
    # ------------------------------------------------------------------
    Session(
        id="session-4",
        label="Abandoned Audio Cart",
        events=[
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-15T16:00:00Z",
                metadata={
                    "product_id": "sku-401",
                    "product_name": "Sony WH-1000XM5",
                    "category": "headphones",
                    "price": 349.99,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-15T16:03:00Z",
                metadata={
                    "product_id": "sku-402",
                    "product_name": "JBL Charge 5",
                    "category": "speakers",
                    "price": 179.99,
                },
            ),
            Event(
                type=EventType.ADD_TO_CART,
                timestamp="2024-01-15T16:05:00Z",
                metadata={
                    "product_id": "sku-401",
                    "product_name": "Sony WH-1000XM5",
                    "category": "headphones",
                    "price": 349.99,
                },
            ),
            Event(
                type=EventType.ADD_TO_CART,
                timestamp="2024-01-15T16:06:00Z",
                metadata={
                    "product_id": "sku-402",
                    "product_name": "JBL Charge 5",
                    "category": "speakers",
                    "price": 179.99,
                },
            ),
            Event(
                type=EventType.IDLE,
                timestamp="2024-01-15T16:06:30Z",
                metadata={"duration_minutes": 22},
            ),
        ],
    ),
    # ------------------------------------------------------------------
    # Session 5 — Repeat Coffee Order
    # Expected classification: Loyal Customer
    # ------------------------------------------------------------------
    Session(
        id="session-5",
        label="Repeat Coffee Order",
        events=[
            Event(
                type=EventType.PAGE_VIEW,
                timestamp="2024-01-15T09:00:00Z",
                metadata={
                    "page": "/product/sku-501",
                    "is_repeat_visitor": True,
                    "direct_navigation": True,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-15T09:00:15Z",
                metadata={
                    "product_id": "sku-501",
                    "product_name": "Ethiopian Yirgacheffe Beans",
                    "category": "coffee",
                    "price": 18.99,
                },
            ),
            Event(
                type=EventType.ADD_TO_CART,
                timestamp="2024-01-15T09:00:45Z",
                metadata={
                    "product_id": "sku-501",
                    "product_name": "Ethiopian Yirgacheffe Beans",
                    "category": "coffee",
                    "price": 18.99,
                },
            ),
            Event(
                type=EventType.CHECKOUT_START,
                timestamp="2024-01-15T09:01:30Z",
                metadata={},
            ),
            Event(
                type=EventType.CHECKOUT_COMPLETE,
                timestamp="2024-01-15T09:02:45Z",
                metadata={"order_total": 18.99, "payment_method": "saved_card"},
            ),
        ],
    ),
    # ------------------------------------------------------------------
    # Session 6 — Laptop Research Session
    # Expected classification: Comparer (edge case: started as Browser)
    # ------------------------------------------------------------------
    Session(
        id="session-6",
        label="Laptop Research Session",
        events=[
            Event(
                type=EventType.PAGE_VIEW,
                timestamp="2024-01-16T10:00:00Z",
                metadata={
                    "page": "/",
                    "referrer": "google.com/search?q=best+laptops+2024",
                },
            ),
            Event(
                type=EventType.CATEGORY_VIEW,
                timestamp="2024-01-16T10:01:30Z",
                metadata={"category": "electronics"},
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-16T10:03:00Z",
                metadata={
                    "product_id": "sku-601",
                    "product_name": "MacBook Air M3",
                    "category": "laptops",
                    "price": 1099.00,
                },
            ),
            Event(
                type=EventType.CATEGORY_VIEW,
                timestamp="2024-01-16T10:05:00Z",
                metadata={"category": "laptops"},
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-16T10:07:00Z",
                metadata={
                    "product_id": "sku-602",
                    "product_name": "Dell XPS 13",
                    "category": "laptops",
                    "price": 999.00,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-16T10:10:00Z",
                metadata={
                    "product_id": "sku-601",
                    "product_name": "MacBook Air M3",
                    "category": "laptops",
                    "price": 1099.00,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-16T10:13:00Z",
                metadata={
                    "product_id": "sku-603",
                    "product_name": "ThinkPad X1 Carbon",
                    "category": "laptops",
                    "price": 1249.00,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-16T10:16:00Z",
                metadata={
                    "product_id": "sku-602",
                    "product_name": "Dell XPS 13",
                    "category": "laptops",
                    "price": 999.00,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-16T10:18:00Z",
                metadata={
                    "product_id": "sku-601",
                    "product_name": "MacBook Air M3",
                    "category": "laptops",
                    "price": 1099.00,
                },
            ),
        ],
    ),
    # ------------------------------------------------------------------
    # Session 7 — Price-Sensitive Runner
    # Expected classification: Discount Seeker or Cart Abandoner (ambiguous)
    # ------------------------------------------------------------------
    Session(
        id="session-7",
        label="Price-Sensitive Runner",
        events=[
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-16T14:00:00Z",
                metadata={
                    "product_id": "sku-701",
                    "product_name": "Brooks Ghost 15",
                    "category": "running-shoes",
                    "price": 139.99,
                },
            ),
            Event(
                type=EventType.ADD_TO_CART,
                timestamp="2024-01-16T14:02:00Z",
                metadata={
                    "product_id": "sku-701",
                    "product_name": "Brooks Ghost 15",
                    "category": "running-shoes",
                    "price": 139.99,
                },
            ),
            Event(
                type=EventType.COUPON_PAGE_VIEW,
                timestamp="2024-01-16T14:04:00Z",
                metadata={"page": "/coupons"},
            ),
            Event(
                type=EventType.DISCOUNT_CODE_LOOKUP,
                timestamp="2024-01-16T14:06:00Z",
                metadata={"code": "RUN25", "valid": False},
            ),
            Event(
                type=EventType.CHECKOUT_START,
                timestamp="2024-01-16T14:08:00Z",
                metadata={},
            ),
            Event(
                type=EventType.REMOVE_FROM_CART,
                timestamp="2024-01-16T14:10:00Z",
                metadata={
                    "product_id": "sku-701",
                    "product_name": "Brooks Ghost 15",
                    "category": "running-shoes",
                    "price": 139.99,
                },
            ),
            Event(
                type=EventType.DISCOUNT_CODE_LOOKUP,
                timestamp="2024-01-16T14:12:00Z",
                metadata={"code": "NEWUSER", "valid": False},
            ),
            Event(
                type=EventType.IDLE,
                timestamp="2024-01-16T14:13:00Z",
                metadata={"duration_minutes": 18},
            ),
        ],
    ),
    # ------------------------------------------------------------------
    # Session 8 — Desk Comparison to Purchase
    # Expected classification: Comparer or Loyal Customer (edge case)
    # ------------------------------------------------------------------
    Session(
        id="session-8",
        label="Desk Comparison to Purchase",
        events=[
            Event(
                type=EventType.PAGE_VIEW,
                timestamp="2024-01-16T11:00:00Z",
                metadata={
                    "page": "/category/office",
                    "is_repeat_visitor": True,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-16T11:02:00Z",
                metadata={
                    "product_id": "sku-801",
                    "product_name": "Uplift V2 Standing Desk",
                    "category": "office-furniture",
                    "price": 599.00,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-16T11:05:00Z",
                metadata={
                    "product_id": "sku-802",
                    "product_name": "Flexispot E7",
                    "category": "office-furniture",
                    "price": 479.00,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-16T11:08:00Z",
                metadata={
                    "product_id": "sku-801",
                    "product_name": "Uplift V2 Standing Desk",
                    "category": "office-furniture",
                    "price": 599.00,
                },
            ),
            Event(
                type=EventType.PRODUCT_VIEW,
                timestamp="2024-01-16T11:11:00Z",
                metadata={
                    "product_id": "sku-802",
                    "product_name": "Flexispot E7",
                    "category": "office-furniture",
                    "price": 479.00,
                },
            ),
            Event(
                type=EventType.ADD_TO_CART,
                timestamp="2024-01-16T11:14:00Z",
                metadata={
                    "product_id": "sku-801",
                    "product_name": "Uplift V2 Standing Desk",
                    "category": "office-furniture",
                    "price": 599.00,
                },
            ),
            Event(
                type=EventType.CHECKOUT_START,
                timestamp="2024-01-16T11:16:00Z",
                metadata={},
            ),
            Event(
                type=EventType.CHECKOUT_COMPLETE,
                timestamp="2024-01-16T11:19:00Z",
                metadata={"order_total": 599.00},
            ),
        ],
    ),
]
