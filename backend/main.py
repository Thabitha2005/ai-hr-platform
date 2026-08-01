import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from database import Base, engine
import models  # noqa: F401 - ensures models are registered before create_all
from routers import candidates, resumes, interview, dashboard

load_dotenv()

app = FastAPI(title="AI HR Interview Platform API")

FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(candidates.router)
app.include_router(resumes.router)
app.include_router(interview.router)
app.include_router(dashboard.router)
