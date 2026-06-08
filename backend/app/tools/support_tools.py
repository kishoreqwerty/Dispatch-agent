"""Tools for parts inventory check and customer history lookup."""
import json
from typing import Any
from sqlalchemy.orm import Session

from app.models.schema import Technician, Job, Assignment


def check_parts_availability(db: Session, technician_id: str, required_parts: list[str]) -> dict[str, Any]:
    """Check if a technician has the required parts in their van."""
    tech = db.query(Technician).filter(Technician.id == technician_id).first()
    if not tech:
        return {"error": f"Technician {technician_id} not found"}

    van_parts = json.loads(tech.van_parts or "[]")
    van_parts_upper = [p.upper() for p in van_parts]

    available = []
    missing = []
    for part in required_parts:
        if part.upper() in van_parts_upper:
            available.append(part)
        else:
            missing.append(part)

    return {
        "technician_id": technician_id,
        "technician_name": tech.name,
        "required_parts": required_parts,
        "parts_available": available,
        "parts_missing": missing,
        "all_parts_available": len(missing) == 0,
        "coverage_percent": round(len(available) / max(len(required_parts), 1) * 100),
    }


def get_customer_history(db: Session, customer_name: str) -> dict[str, Any]:
    """Look up a customer's service history and tier information."""
    jobs = (
        db.query(Job)
        .filter(Job.customer_name.ilike(f"%{customer_name}%"))
        .order_by(Job.created_at.desc())
        .limit(5)
        .all()
    )

    if not jobs:
        return {
            "customer_found": False,
            "message": f"No history found for {customer_name}",
        }

    latest = jobs[0]
    past_jobs = []
    for j in jobs:
        assignment = db.query(Assignment).filter(Assignment.job_id == j.id).first()
        tech_name = None
        if assignment:
            tech = db.query(Technician).filter(Technician.id == assignment.technician_id).first()
            tech_name = tech.name if tech else None
        past_jobs.append({
            "job_id": j.id,
            "appliance_type": j.appliance_type,
            "status": j.status.value,
            "technician": tech_name,
            "date": j.created_at.isoformat(),
        })

    return {
        "customer_found": True,
        "customer_name": latest.customer_name,
        "customer_tier": latest.customer_tier,
        "phone": latest.customer_phone,
        "total_service_visits": len(jobs),
        "is_repeat_customer": len(jobs) > 1,
        "recent_jobs": past_jobs,
        "preferred_technician": _find_preferred_tech(jobs, db),
    }


def _find_preferred_tech(jobs: list, db: Session) -> str | None:
    """Find most frequently used technician for this customer."""
    tech_counts: dict[str, int] = {}
    for job in jobs:
        assignment = db.query(Assignment).filter(Assignment.job_id == job.id).first()
        if assignment:
            tech_counts[assignment.technician_id] = tech_counts.get(assignment.technician_id, 0) + 1
    if not tech_counts:
        return None
    top_id = max(tech_counts, key=tech_counts.__getitem__)
    tech = db.query(Technician).filter(Technician.id == top_id).first()
    return tech.name if tech else None
