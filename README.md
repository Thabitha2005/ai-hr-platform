# AI HR Interview Platform

A working starter build covering: resume upload + fit analysis, AI-generated
interview questions, a text-first interview loop (voice-ready), communication
scoring, and a sandboxed technical assessment grader — plus a recruiter
dashboard tying it all together.

Both the backend and frontend in this repo have been installed and run
successfully as part of building this project; the full flow (create
candidate → upload resume → get fit score → start interview → answer
questions) has been tested end to end.

## What's included

- **backend/** — FastAPI app
  - `resume_analysis/` — PDF/DOCX parsing + LLM-based (or heuristic) fit scoring
  - `question_generation/` — LLM-based question generation + adaptive follow-ups
  - `interview/` — session/turn state machine
  - `scoring/` — communication scoring (transcript analysis) + technical scoring (sandboxed code execution)
  - `routers/` — REST API endpoints
- **frontend/** — React + Vite + TypeScript app with three pages: upload resume, run interview, recruiter dashboard

## Running it locally

### 1. Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env             # add your ANTHROPIC_API_KEY if you have one
uvicorn main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for interactive API docs (Swagger UI),
generated automatically by FastAPI.

**No API key required to run it** — every LLM-backed module (fit scoring,
question generation, follow-ups) has a heuristic fallback, so you can develop
and test the whole flow for free. Add `ANTHROPIC_API_KEY` in `.env` to switch
on the real AI behavior.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`.

## What's NOT included (and why)

- **Voice (STT/TTS)**: the interview module is text-first by design (see the
  build roadmap — get the conversation logic right before adding audio
  latency). To add voice: wire Whisper/Deepgram into the "answer" input and
  ElevenLabs/Azure TTS into the "question" output — the session state machine
  in `interview/session.py` doesn't need to change.
- **Production-grade code sandboxing**: `scoring/technical.py` runs
  submissions via `subprocess` for local development. For production, replace
  this with a locked-down Docker container or a service like Judge0/Piston —
  never execute untrusted code directly on your API host.
- **Auth**: no login/session auth is included. Add this before deploying
  anywhere real candidate data will be collected.
- **Postgres**: defaults to SQLite for zero-setup local dev. Swap
  `DATABASE_URL` in `.env` to a Postgres connection string for production.

## Next steps

See the build roadmap discussed earlier in this conversation for the
suggested order: voice integration, then hardening (auth, sandboxing,
compliance/consent, bias auditing) before any real pilot.
