"""Dispatch endpoints — chat with agent and retrieve audit logs."""
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.agents.dispatch_agent import run_dispatch_agent
from app.agents.mcp_calendar import schedule_job_via_mcp, get_technician_schedule
from app.models.schema import AuditLog, Job, Assignment, Technician

router = APIRouter(prefix="/api/dispatch", tags=["dispatch"])


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None
    job_id: str | None = None
    conversation_history: list[dict] | None = None


class ChatResponse(BaseModel):
    response: str
    tools_called: list[str]
    confidence_score: float
    confidence_level: str
    escalated: bool
    decision_time_ms: int
    session_id: str
    calendar_event: dict | None = None


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    session_id = request.session_id or str(uuid.uuid4())
    try:
        result = run_dispatch_agent(
            user_message=request.message,
            session_id=session_id,
            db=db,
            conversation_history=request.conversation_history,
            job_id=request.job_id,
        )

        # If agent assigned a job, also schedule via MCP calendar
        calendar_event = None
        if "assign_job" in result.get("tools_called", []) and request.job_id:
            job = db.query(Job).filter(Job.id == request.job_id).first()
            assignment = (
                db.query(Assignment)
                .filter(Assignment.job_id == request.job_id)
                .order_by(Assignment.assigned_at.desc())
                .first()
            )
            if job and assignment:
                tech = db.query(Technician).filter(
                    Technician.id == assignment.technician_id
                ).first()
                if tech:
                    scheduled = job.scheduled_time or datetime.utcnow()
                    calendar_event = schedule_job_via_mcp(
                        technician_name=tech.name,
                        customer_name=job.customer_name,
                        customer_address=job.address,
                        appliance_type=job.appliance_type,
                        scheduled_time=scheduled,
                        eta_minutes=assignment.estimated_arrival_minutes or 30,
                    )

        return ChatResponse(**result, calendar_event=calendar_event)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/schedule/{technician_id}")
def get_schedule(technician_id: str, db: Session = Depends(get_db)):
    """Check a technician's calendar for today via MCP."""
    tech = db.query(Technician).filter(Technician.id == technician_id).first()
    if not tech:
        raise HTTPException(404, f"Technician {technician_id} not found")
    result = get_technician_schedule(tech.name, datetime.utcnow())
    return result


@router.get("/audit")
def get_audit_log(limit: int = 50, db: Session = Depends(get_db)):
    logs = (
        db.query(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": log.id,
            "session_id": log.session_id,
            "job_id": log.job_id,
            "user_message": log.user_message,
            "agent_response": log.agent_response,
            "tools_called": log.tools_called,
            "confidence_level": log.confidence_level.value if log.confidence_level else None,
            "confidence_score": log.confidence_score,
            "escalated": log.escalated,
            "decision_time_ms": log.decision_time_ms,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        }
        for log in logs
    ]
