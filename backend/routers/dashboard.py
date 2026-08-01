from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Candidate, Resume, InterviewSession, Score
from schemas import DashboardCandidate

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/candidates", response_model=list[DashboardCandidate])
def list_candidates(db: Session = Depends(get_db)):
    candidates = db.query(Candidate).all()
    rows = []

    for candidate in candidates:
        resume = db.query(Resume).filter(Resume.candidate_id == candidate.id).first()
        session = (
            db.query(InterviewSession)
            .filter(InterviewSession.candidate_id == candidate.id)
            .order_by(InterviewSession.id.desc())
            .first()
        )
        score = None
        if session:
            score = db.query(Score).filter(Score.session_id == session.id).first()

        rows.append(DashboardCandidate(
            candidate_id=candidate.id,
            name=candidate.name,
            role_applied=candidate.role_applied,
            fit_score=resume.fit_score if resume else None,
            communication_score=score.communication_score if score else None,
            technical_score=score.technical_score if score else None,
            status=session.status if session else "not_started",
        ))

    # Best candidates first
    rows.sort(key=lambda r: (r.fit_score or 0) + (r.communication_score or 0) + (r.technical_score or 0), reverse=True)
    return rows
