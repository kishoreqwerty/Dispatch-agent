"""Jobs CRUD endpoints."""
import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.schema import Job, JobStatus, Assignment, Technician

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.get("/open")
def get_open_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Job).filter(Job.status == JobStatus.open).all()
    return [_job_to_dict(j) for j in jobs]


@router.get("/all")
def get_all_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Job).order_by(Job.created_at.desc()).limit(100).all()
    return [_job_to_dict(j, db) for j in jobs]


@router.get("/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        from fastapi import HTTPException
        raise HTTPException(404, f"Job {job_id} not found")
    return _job_to_dict(job, db)


def _job_to_dict(job: Job, db: Session | None = None) -> dict:
    assigned_tech = None
    if db and job.status != JobStatus.open:
        assignment = db.query(Assignment).filter(Assignment.job_id == job.id).first()
        if assignment:
            tech = db.query(Technician).filter(Technician.id == assignment.technician_id).first()
            assigned_tech = tech.name if tech else None

    return {
        "id": job.id,
        "customer_name": job.customer_name,
        "customer_tier": job.customer_tier,
        "address": job.address,
        "appliance_type": job.appliance_type,
        "issue_description": job.issue_description,
        "required_parts": json.loads(job.required_parts or "[]"),
        "status": job.status.value,
        "priority": job.priority.value,
        "scheduled_time": job.scheduled_time.isoformat() if job.scheduled_time else None,
        "sla_deadline": job.sla_deadline.isoformat() if job.sla_deadline else None,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "assigned_technician": assigned_tech,
    }
