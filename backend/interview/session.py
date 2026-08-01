from sqlalchemy.orm import Session as DBSession
from models import InterviewSession, InterviewTurn
from question_generation.generator import generate_question_set, generate_followup

# In-memory queue of "planned" questions per session (not yet asked).
# Keyed by session_id. This is fine for a single-process dev server;
# for production, persist this in the DB or a Redis-backed queue instead.
_planned_questions: dict[int, list[str]] = {}


def start_session(db: DBSession, session: InterviewSession, resume_summary: dict) -> str:
    questions = generate_question_set(resume_summary, session.job_description, count=5)
    _planned_questions[session.id] = questions[1:]

    first_turn = InterviewTurn(session_id=session.id, turn_index=0, question=questions[0])
    db.add(first_turn)
    db.commit()
    return questions[0]


def submit_answer(db: DBSession, session: InterviewSession, answer: str) -> tuple[str | None, bool]:
    """Records the candidate's answer to the most recent turn, then decides
    the next question: a follow-up if warranted, otherwise the next planned
    question, otherwise ends the interview.
    """
    last_turn = (
        db.query(InterviewTurn)
        .filter(InterviewTurn.session_id == session.id)
        .order_by(InterviewTurn.turn_index.desc())
        .first()
    )
    if last_turn is None:
        return None, True

    last_turn.answer = answer
    db.commit()

    followup = generate_followup(last_turn.question, answer, session.job_description)

    next_question = None
    if followup:
        next_question = followup
    else:
        remaining = _planned_questions.get(session.id, [])
        if remaining:
            next_question = remaining.pop(0)
            _planned_questions[session.id] = remaining

    if next_question is None:
        session.status = "completed"
        db.commit()
        return None, True

    new_turn = InterviewTurn(
        session_id=session.id,
        turn_index=last_turn.turn_index + 1,
        question=next_question,
    )
    db.add(new_turn)
    db.commit()
    return next_question, False
