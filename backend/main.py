from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import classifier
import mock_data
from models import ClassifyRequest, ClassifyResponse, Session, SessionListItem

app = FastAPI(
    title="Shopper Classification Engine",
    description="Classify ecommerce shopper sessions into behavioral states using Gemini-powered analysis.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_sessions_by_id: dict[str, Session] = {
    session.id: session for session in mock_data.SESSIONS
}


@app.get("/sessions", response_model=list[SessionListItem])
async def list_sessions() -> list[SessionListItem]:
    """Return a lightweight list of all available mock sessions."""
    return [
        SessionListItem(
            id=session.id,
            label=session.label,
            event_count=len(session.events),
        )
        for session in mock_data.SESSIONS
    ]


@app.get("/sessions/{session_id}", response_model=Session)
async def get_session(session_id: str) -> Session:
    """Return full session details including all events."""
    session = _sessions_by_id.get(session_id)
    if session is None:
        raise HTTPException(
            status_code=404,
            detail=f"Session '{session_id}' not found.",
        )
    return session


@app.post("/classify", response_model=ClassifyResponse)
async def classify_session(request: ClassifyRequest) -> ClassifyResponse:
    """Classify a list of shopper events into a behavioral state."""
    try:
        return classifier.classify(request.events)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Classification failed: {exc}",
        ) from exc
