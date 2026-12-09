import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from .database import Base, engine
from .routers import auth, boards, tasks

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure database tables exist on startup
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="TaskFlow v2 — Collaborative Kanban API",
    description="High-performance FastAPI backend for TaskFlow Kanban Workspace with JWT auth, SQLAlchemy ORM, and drag-and-drop card ordering.",
    version="2.0.0",
    lifespan=lifespan,
)

# CORS configuration
allowed_origins = [
    origin
    for origin in [
        os.getenv("CLIENT_URL"),
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]
    if origin
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(auth.router)
app.include_router(boards.router)
app.include_router(tasks.router)


@app.get("/", tags=["Health"])
def root():
    return {
        "status": "online",
        "project": "TaskFlow v2 Collaborative Kanban API (FastAPI)",
        "version": "2.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/api/health", tags=["Health"])
def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}
