# Shopper Session Classifier

A focused classification tool that ingests ecommerce shopper event streams and classifies sessions into behavioral states using LLM-powered analysis with deterministic pre-processing.

## What it does

Given a stream of timestamped shopper events (page views, product views, cart activity, checkout actions, discount lookups, idle periods), the engine:

1. **Pre-processes** the raw event stream into a compact statistical summary (event counts, time gaps, product view patterns, idle analysis)
2. **Classifies** the shopper into one of five behavioral states via a single Gemini API call using function calling for structured output
3. **Returns** the state, a calibrated confidence score (0–100), specific evidence tied to events, and a recommended site action

The computed summary is surfaced in the UI as a **Signals** panel, and every result reports whether it came from the LLM or the deterministic fallback — so nothing about how the model is used is hidden.

### Behavioral States

| State | Description |
|-------|-------------|
| **Browser** | Early-stage, low signal, exploring broadly |
| **Comparer** | Viewing multiple products/variants repeatedly |
| **Discount Seeker** | Searching for codes, visiting coupon pages, price-hesitant |
| **Cart Abandoner** | Added to cart, then went idle or left |
| **Loyal Customer** | Repeat visitor, direct navigation, fast checkout |

## How to run

### Prerequisites
- Python 3.10+
- Node.js 18+
- A free Gemini API key from [aistudio.google.com](https://aistudio.google.com)

### Backend

```bash
cd backend
cp .env.example .env
# Add your GEMINI_API_KEY to .env
pip install -r requirements.txt
uvicorn main:app --reload
```

Runs on `http://localhost:8000`. API docs at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Runs on `http://localhost:5173`.

## Design decisions

### LLM usage (the important part)

**Hybrid, not pure LLM guessing.** The system prompt defines the five-state taxonomy with explicit evidentiary rules (e.g., "add_to_cart followed by 15+ minutes of inactivity is strong Cart Abandoner evidence"). The LLM's job is to weigh ambiguous/overlapping signals and produce a calibrated confidence score + natural-language justification — not to invent the classification scheme.

**Deterministic pre-processing.** Before the LLM sees anything, the raw event stream is reduced to a `SessionSummary` with: event counts by type, distinct products viewed, repeat view counts, cart activity flags, idle period analysis (both explicit idle events and implicit time gaps > 15 min), checkout funnel state, discount-related signals, and repeat visitor / direct navigation flags. This summary is what the LLM classifies against — not just the raw log.

**Structured output via function calling.** The Gemini API is called with a function declaration (`classify_shopper`) that enforces a strict schema: state (enum), confidence (integer 0-100), evidence (string array), recommended_action (string). If the model returns anything malformed, the system raises an explicit error — nothing is silently swallowed.

**One call per session.** No multi-step agent chain. One pre-processing pass, one LLM call, one validated result. The architecture is intentionally legible.

**Transparent fallback.** The LLM is the primary classifier; a deterministic rule-based classifier (`_classify_rules`) is the fallback if no key is set or the API call fails. Rather than hide this, every response includes a `classified_by` field (`gemini` or `rules`) and a `notice` explaining any fallback — both shown in the UI. The reviewer always knows which engine produced the verdict.

**Prompt inspectability.** The exact prompt sent to the model (system instruction + pre-processed summary + event log) is returned in every classification response and viewable in the UI via a collapsible "View prompt sent to model" section.

> **Provider note.** The assignment suggests Claude (or OpenAI). This build uses Google Gemini 2.0/2.5 Flash because a free-tier key was available in the dev environment — the structured-output approach (function calling with an enforced schema) is identical across providers, and the design deliberately avoids a multi-provider abstraction layer. Swapping to Anthropic tool-use would touch only `_classify_gemini` in `classifier.py`.

### Frontend

The UI is a two-panel layout: session list on the left, classification detail on the right. Design is intentionally restrained — dark, muted palette with one teal accent color, Inter typeface, dense spacing. It looks like an internal analytics tool, not a marketing page.

The detail panel is ordered for a reviewer reading top-to-bottom: the **verdict** (state badge + which engine produced it + a one-line plain-language description) → **confidence** → **evidence** → **recommended action** → the **Signals** panel (the deterministic summary the model actually saw) → the raw **event stream** → the simulator and prompt inspector.

The **live simulator** (bonus feature) lets you add/remove events from a session and re-classify in real time. It demonstrates that the classification isn't hardcoded — modifying the event stream changes the output.

### What's not built (and why)

- **No auth / persistence / multi-tenancy** — this is a demo tool, not a production service
- **No multi-provider abstraction** — one LLM provider (Gemini), used consistently, no unnecessary indirection
- **No database** — mock sessions are loaded from a Python fixture file at startup
- **No Docker** — two terminal commands to run

## Tech stack

- **Backend:** Python, FastAPI, Pydantic, google-genai SDK
- **Frontend:** React 18, Vite, vanilla CSS
- **LLM:** Google Gemini 2.5 Flash (free tier) with function calling

## Project structure

```
backend/
  main.py           # FastAPI app, endpoints
  classifier.py     # Pre-processing + Gemini classification
  models.py         # Pydantic models
  prompts.py        # System prompt with taxonomy + rules
  mock_data.py      # 8 hand-authored session fixtures
  .env.example      # Environment variable template

frontend/
  src/
    App.jsx          # Root layout, state management
    App.css          # Complete design system
    components/
      SessionList.jsx      # Sidebar session list
      SessionDetail.jsx    # Classification result display
      Signals.jsx          # Deterministic pre-processed summary panel
      EventTimeline.jsx    # Compact event log
      Simulator.jsx        # Live event editor (bonus)
      PromptInspector.jsx  # Raw prompt viewer
```
