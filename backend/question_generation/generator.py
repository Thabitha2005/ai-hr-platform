import os
import json
from anthropic import Anthropic

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
_client = Anthropic(api_key=ANTHROPIC_API_KEY) if ANTHROPIC_API_KEY else None

MODEL = "claude-sonnet-4-5"

FALLBACK_QUESTIONS = [
    "Tell me about a project you're proud of and your specific role in it.",
    "Describe a time you disagreed with a teammate. How did you handle it?",
    "What's the most challenging technical problem you've solved recently?",
    "How do you prioritize when you have multiple competing deadlines?",
    "Why are you interested in this particular role?",
]


def generate_question_set(resume_summary: dict, job_description: str, count: int = 5) -> list[str]:
    """Generate an initial batch of interview questions tailored to the
    candidate's resume and the job description. Falls back to a static
    bank if no LLM is configured or the call fails.
    """
    if _client is None:
        return FALLBACK_QUESTIONS[:count]

    prompt = f"""Generate {count} interview questions for this candidate, tailored to their
background and the job they're applying for. Mix behavioral and role-specific questions.
Return ONLY a JSON array of strings, no other text.

Job description:
{job_description}

Candidate skills: {resume_summary.get('skills', [])}
Candidate fit summary: {resume_summary.get('fit_summary', 'N/A')}
"""

    try:
        response = _client.messages.create(
            model=MODEL,
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text.strip().replace("```json", "").replace("```", "")
        questions = json.loads(text)
        if isinstance(questions, list) and questions:
            return questions[:count]
    except Exception:
        pass

    return FALLBACK_QUESTIONS[:count]


def generate_followup(question: str, answer: str, job_description: str) -> str | None:
    """Optionally generate a probing follow-up based on the candidate's answer.
    Returns None if no follow-up is warranted or if the LLM is unavailable.
    """
    if _client is None:
        return None

    prompt = f"""An interview candidate was asked: "{question}"
They answered: "{answer}"

Job context: {job_description[:500]}

If their answer is vague or could use a natural probing follow-up, write ONE short
follow-up question. If the answer is already thorough, respond with exactly: NONE
Return only the follow-up question text or NONE, nothing else."""

    try:
        response = _client.messages.create(
            model=MODEL,
            max_tokens=150,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text.strip()
        return None if text.upper() == "NONE" else text
    except Exception:
        return None
