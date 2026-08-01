from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class CandidateCreate(BaseModel):
    name: str
    email: str
    role_applied: str


class CandidateOut(BaseModel):
    id: int
    name: str
    email: str
    role_applied: str

    class Config:
        from_attributes = True


class ResumeOut(BaseModel):
    id: int
    candidate_id: int
    parsed_json: Optional[Dict[str, Any]]
    fit_score: Optional[float]
    fit_summary: Optional[str]

    class Config:
        from_attributes = True


class StartInterviewRequest(BaseModel):
    candidate_id: int
    job_description: str


class StartInterviewResponse(BaseModel):
    session_id: int
    first_question: str


class AnswerRequest(BaseModel):
    session_id: int
    answer: str


class AnswerResponse(BaseModel):
    next_question: Optional[str]
    is_complete: bool


class ScoreOut(BaseModel):
    communication_score: Optional[float]
    communication_breakdown: Optional[Dict[str, Any]]
    technical_score: Optional[float]
    technical_breakdown: Optional[Dict[str, Any]]
    overall_recommendation: Optional[str]

    class Config:
        from_attributes = True


class TechnicalSubmission(BaseModel):
    session_id: int
    code: str
    language: str = "python"
    test_cases: List[Dict[str, Any]]  # [{"input": "...", "expected_output": "..."}]


class DashboardCandidate(BaseModel):
    candidate_id: int
    name: str
    role_applied: str
    fit_score: Optional[float]
    communication_score: Optional[float]
    technical_score: Optional[float]
    status: Optional[str]
