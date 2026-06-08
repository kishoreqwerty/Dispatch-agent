"""KPI metrics endpoint for the dashboard."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from app.db.database import get_db
from app.models.schema import DispatchMetric, AuditLog, Assignment, Technician, Job, JobStatus

router = APIRouter(prefix="/api/metrics", tags=["metrics"])


@router.get("/kpis")
def get_kpis(db: Session = Depends(get_db)):
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    # Jobs dispatched today
    jobs_today = (
        db.query(DispatchMetric)
        .filter(DispatchMetric.date >= today_start)
        .count()
    )

    # Average dispatch decision time (ms → seconds)
    avg_time = (
        db.query(func.avg(AuditLog.decision_time_ms))
        .filter(AuditLog.created_at >= today_start)
        .scalar()
    )
    avg_time_s = round((avg_time or 0) / 1000, 1)

    # SLA compliance rate
    total_metrics = db.query(DispatchMetric).count()
    sla_met = db.query(DispatchMetric).filter(DispatchMetric.sla_met == True).count()
    sla_rate = round(sla_met / max(total_metrics, 1), 2)

    # Escalation rate
    escalated = db.query(DispatchMetric).filter(DispatchMetric.escalated == True).count()
    escalation_rate = round(escalated / max(total_metrics, 1), 2)

    # Technician utilization (% unavailable = on a job)
    total_techs = db.query(Technician).count()
    busy_techs = db.query(Technician).filter(Technician.is_available == False).count()
    utilization = round(busy_techs / max(total_techs, 1), 2)

    # Open vs assigned jobs
    open_jobs = db.query(Job).filter(Job.status == JobStatus.open).count()
    assigned_jobs = db.query(Job).filter(Job.status == JobStatus.assigned).count()

    # Trend data (last 7 days)
    trend = []
    for i in range(6, -1, -1):
        day = today_start - timedelta(days=i)
        day_end = day + timedelta(days=1)
        count = db.query(DispatchMetric).filter(
            DispatchMetric.date >= day,
            DispatchMetric.date < day_end,
        ).count()
        sla_day = db.query(DispatchMetric).filter(
            DispatchMetric.date >= day,
            DispatchMetric.date < day_end,
            DispatchMetric.sla_met == True,
        ).count()
        trend.append({
            "date": day.strftime("%b %d"),
            "jobs": count,
            "sla_rate": round(sla_day / max(count, 1), 2),
        })

    return {
        "jobs_dispatched_today": jobs_today,
        "avg_dispatch_time_seconds": avg_time_s,
        "sla_compliance_rate": sla_rate,
        "escalation_rate": escalation_rate,
        "technician_utilization_rate": utilization,
        "open_jobs": open_jobs,
        "assigned_jobs": assigned_jobs,
        "trend": trend,
    }
