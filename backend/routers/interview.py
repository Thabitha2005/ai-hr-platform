from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Candidate, Resume, InterviewSession, InterviewTurn, Score
from schemas import (
    StartInterviewRequest, StartInterviewResponse,
    AnswerRequest, AnswerResponse, TechnicalSubmission, ScoreOut,
)
from interview.session import start_session, submit_answer
from scoring.communication import score_communication
from scoring.technical import score_technical

router = APIRouter(prefix="/interview", tags=["interview"])


@router.post("/start", response_model=StartInterviewResponse)
def start(payload: StartInterviewRequest, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == payload.candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    resume = db.query(Resume).filter(Resume.candidate_id == payload.candidate_id).first()
    resume_summary = {
        "skills": resume.parsed_json.get("skills", []) if resume and resume.parsed_json else [],
        "fit_summary": resume.fit_summary if resume else "No resume on file",
    }

    session = InterviewSession(candidate_id=payload.candidate_id, job_description=payload.job_description)
    db.add(session)
    db.commit()
    db.refresh(session)

    first_question = start_session(db, session, resume_summary)
    return StartInterviewResponse(session_id=session.id, first_question=first_question)


@router.post("/answer", response_model=AnswerResponse)
def answer(payload: AnswerRequest, db: Session = Depends(get_db)):
    session = db.query(InterviewSession).filter(InterviewSession.id == payload.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    next_question, is_complete = submit_answer(db, session, payload.answer)

    if is_complete:
        _finalize_communication_score(db, session)

    return AnswerResponse(next_question=next_question, is_complete=is_complete)


@router.post("/technical-submit", response_model=ScoreOut)
def technical_submit(payload: TechnicalSubmission, db: Session = Depends(get_db)):
    session = db.query(InterviewSession).filter(InterviewSession.id == payload.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    result = score_technical(payload.code, payload.language, payload.test_cases)

    score = db.query(Score).filter(Score.session_id == session.id).first()
    if not score:
        score = Score(session_id=session.id)
        db.add(score)

    score.technical_score = result["score"]
    score.technical_breakdown = result["breakdown"]
    db.commit()
    db.refresh(score)
    return score


@router.get("/{session_id}/score", response_model=ScoreOut)
def get_score(session_id: int, db: Session = Depends(get_db)):
    score = db.query(Score).filter(Score.session_id == session_id).first()
    if not score:
        raise HTTPException(status_code=404, detail="Score not available yet")
    return score


def _finalize_communication_score(db: Session, session: InterviewSession):
    turns = (
        db.query(InterviewTurn)
        .filter(InterviewTurn.session_id == session.id)
        .order_by(InterviewTurn.turn_index)
        .all()
    )
    turn_dicts = [{"question": t.question, "answer": t.answer} for t in turns]
    result = score_communication(turn_dicts)

    score = db.query(Score).filter(Score.session_id == session.id).first()
    if not score:
        score = Score(session_id=session.id)
        db.add(score)

    score.communication_score = result["score"]
    score.communication_breakdown = result["breakdown"]
    db.commit()
