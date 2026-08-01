import os
import json
from anthropic import Anthropic

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
_client = Anthropic(api_key=ANTHROPIC_API_KEY) if ANTHROPIC_API_KEY else None

MODEL = "claude-sonnet-4-5"


def analyze_fit(resume_text: str, skills: list[str], job_description: str) -> dict:
    """Returns {"fit_score": float 0-100, "summary": str}.

    Uses Claude when an API key is configured; otherwise falls back to a
    simple keyword-overlap heuristic so the app still works out of the box.
    """
    if _client is None:
        return _heuristic_fit(skills, job_description)

    prompt = f"""You are an HR screening assistant. Compare this candidate's resume
against the job description and return ONLY valid JSON, no other text, in this exact shape:
{{"fit_score": <number 0-100>, "summary": "<2-3 sentence explanation>", "gaps": ["<gap 1>", "<gap 2>"]}}

Job description:
{job_description}

Candidate resume:
{resume_text[:6000]}
"""

    try:
        response = _client.messages.create(
            model=MODEL,
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text.strip()
        # Guard against accidental markdown fencing
        text = text.replace("```json", "").replace("```", "").strip()
        data = json.loads(text)
        return {
            "fit_score": float(data.get("fit_score", 0)),
            "summary": data.get("summary", ""),
            "gaps": data.get("gaps", []),
        }
    except Exception:
        # Any parsing/API failure falls back to heuristic rather than crashing
        return _heuristic_fit(skills, job_description)


def _heuristic_fit(skills: list[str], job_description: str) -> dict:
    jd_lower = job_description.lower()
    matched = [s for s in skills if s in jd_lower]
    score = min(100.0, (len(matched) / max(len(skills), 1)) * 100) if skills else 0.0
    summary = (
        f"Heuristic match: {len(matched)} of {len(skills)} extracted skills "
        f"appear in the job description."
    )
    return {"fit_score": round(score, 1), "summary": summary, "gaps": []}
