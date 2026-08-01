from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Candidate, Resume
from schemas import ResumeOut
from resume_analysis.parser import parse_resume
from resume_analysis.analyzer import analyze_fit

router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.post("/upload", response_model=ResumeOut)
async def upload_resume(
    candidate_id: int = Form(...),
    job_description: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    file_bytes = await file.read()
    try:
        parsed = parse_resume(file_bytes, file.filename)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    fit = analyze_fit(parsed["raw_text"], parsed["skills"], job_description)

    resume = Resume(
        candidate_id=candidate_id,
        raw_text=parsed["raw_text"],
        parsed_json={"skills": parsed["skills"], "email": parsed["email"], "word_count": parsed["word_count"]},
        fit_score=fit["fit_score"],
        fit_summary=fit["summary"],
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


@router.get("/{candidate_id}", response_model=ResumeOut)
def get_resume(candidate_id: int, db: Session = Depends(get_db)):
    resume = db.query(Resume).filter(Resume.candidate_id == candidate_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found for this candidate")
    return resume
