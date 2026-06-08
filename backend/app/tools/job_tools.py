"""Tools for job lookup and assignment."""
import json
from datetime import datetime
from typing import Any
from sqlalchemy.orm import Session

from app.models.schema import Job, JobStatus, Assignment, Technician, DispatchMetric


def get_open_jobs(db: Session) -> dict[str, Any]:
    """Return all unassigned service jobs."""
    jobs = db.query(Job).filter(Job.status == JobStatus.open).all()
    return {
        "open_jobs": [
            {
                "id": j.id,
                "customer_name": j.customer_name,
                "customer_tier": j.customer_tier,
                "address": j.address,
                "latitude": j.latitude,
                "longitude": j.longitude,
                "appliance_type": j.appliance_type,
                "issue_description": j.issue_description,
                "required_parts": json.loads(j.required_parts or "[]"),
                "priority": j.priority.value,
                "scheduled_time": j.scheduled_time.isoformat() if j.scheduled_time else None,
                "sla_deadline": j.sla_deadline.isoformat() if j.sla_deadline else None,
            }
            for j in jobs
        ],
        "total": len(jobs),
    }


def assign_job(
    db: Session,
    job_id: str,
    technician_id: str,
    confidence_score: float,
    reasoning: str,
    estimated_arrival_minutes: int,
) -> dict[str, Any]:
    """Assign a job to a technician and record the decision."""
    job = db.query(Job).filter(Job.id == job_id).first()
    tech = db.query(Technician).filter(Technician.id == technician_id).first()

    if not job:
        return {"success": False, "error": f"Job {job_id} not found"}
    if not tech:
        return {"success": False, "error": f"Technician {technician_id} not found"}
    if job.status != JobStatus.open:
        return {"success": False, "error": f"Job {job_id} is already {job.status.value}"}

    assignment = Assignment(
        job_id=job_id,
        technician_id=technician_id,
        confidence_score=confidence_score,
        agent_reasoning=reasoning,
        estimated_arrival_minutes=estimated_arrival_minutes,
        dispatched_by="agent",
    )
    db.add(assignment)

    job.status = JobStatus.assigned
    tech.is_available = False
    tech.jobs_completed_today += 1

    # Record metric
    sla_met = True
    if job.sla_deadline:
        eta_time = datetime.utcnow().replace(microsecond=0)
        from datetime import timedelta
        eta_arrival = eta_time + timedelta(minutes=estimated_arrival_minutes)
        sla_met = eta_arrival <= job.sla_deadline

    metric = DispatchMetric(
        jobs_dispatched=1,
        sla_met=sla_met,
        escalated=confidence_score < 0.6,
        technician_id=technician_id,
    )
    db.add(metric)
    db.commit()

    return {
        "success": True,
        "assignment_id": assignment.id,
        "job_id": job_id,
        "technician_name": tech.name,
        "estimated_arrival_minutes": estimated_arrival_minutes,
        "sla_met": sla_met,
        "message": f"Job {job_id} successfully assigned to {tech.name}",
    }
