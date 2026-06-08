"""FastAPI application entry point."""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.database import engine
from app.models.schema import Base
from app.routers import dispatch, jobs, metrics

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Field Service Dispatch Agent",
    description="AI-powered dispatch optimization using Claude tool-calling",
    version="1.0.0",
)

cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dispatch.router)
app.include_router(jobs.router)
app.include_router(metrics.router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "dispatch-agent-backend"}
