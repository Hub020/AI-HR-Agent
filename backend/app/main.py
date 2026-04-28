from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .models import (
    AnswerRequest,
    AnswerResponse,
    ReportResponse,
    SessionCreateRequest,
    SessionStateResponse,
)
from .orchestrator import InterviewEngine

app = FastAPI(title="AI HR Travel MVP API", version="0.1.0")
engine = InterviewEngine()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root() -> dict:
    return {
        "message": "AI Interview MVP API is running",
        "health": "/health",
        "session_api": "/api/session",
    }


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/session", response_model=SessionStateResponse)
def create_session(payload: SessionCreateRequest) -> SessionStateResponse:
    session = engine.create_session(
        candidate_name=payload.candidate_name,
        role=payload.role,
        language=payload.language,
        mode=payload.mode,
    )
    return SessionStateResponse(
        session_id=session.session_id,
        stage=session.stage,
        round_index=session.round_index,
        current_question=engine.current_question(session),
        done=session.done,
    )


@app.post("/api/answer", response_model=AnswerResponse)
def answer(payload: AnswerRequest) -> AnswerResponse:
    try:
        session = engine.get_session(payload.session_id)
    except KeyError as err:
        raise HTTPException(status_code=404, detail="session not found") from err

    next_question, done, feedback = engine.answer_and_next(session, payload.answer)
    return AnswerResponse(
        session_id=session.session_id,
        next_question=next_question,
        done=done,
        realtime_feedback=feedback,
    )


@app.get("/api/report/{session_id}", response_model=ReportResponse)
def report(session_id: str) -> ReportResponse:
    try:
        session = engine.get_session(session_id)
    except KeyError as err:
        raise HTTPException(status_code=404, detail="session not found") from err
    if not session.done:
        raise HTTPException(status_code=400, detail="interview not finished")
    return ReportResponse(**engine.build_report(session))
