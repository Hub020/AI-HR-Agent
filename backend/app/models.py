from typing import Dict, List, Literal

from pydantic import BaseModel, Field


RoleType = Literal["frontend", "product", "operations"]
InterviewMode = Literal["normal", "challenge", "stress"]


class SessionCreateRequest(BaseModel):
    candidate_name: str = Field(..., min_length=1, max_length=30)
    role: RoleType
    language: Literal["zh", "en"] = "zh"
    mode: InterviewMode = "normal"


class AnswerRequest(BaseModel):
    session_id: str
    answer: str = Field(..., min_length=1, max_length=3000)


class SessionStateResponse(BaseModel):
    session_id: str
    stage: str
    round_index: int
    current_question: str
    done: bool


class AnswerResponse(BaseModel):
    session_id: str
    next_question: str
    done: bool
    realtime_feedback: List[str]


class ReportResponse(BaseModel):
    session_id: str
    candidate_name: str
    role: str
    total_score: float
    radar: Dict[str, float]
    highlights: List[str]
    risks: List[str]
    seven_day_plan: List[str]
