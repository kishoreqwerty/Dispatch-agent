from sqlalchemy import Column, String, Float, Boolean, DateTime, Integer, Text, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum as py_enum

from app.db.database import Base


class JobStatus(str, py_enum.Enum):
    open = "open"
    assigned = "assigned"
    in_progress = "in_progress"
    completed = "completed"
    cancelled = "cancelled"


class JobPriority(str, py_enum.Enum):
    low = "low"
    normal = "normal"
    high = "high"
    urgent = "urgent"


class ConfidenceLevel(str, py_enum.Enum):
    high = "high"
    medium = "medium"
    low = "low"
    escalated = "escalated"


class Technician(Base):
    __tablename__ = "technicians"

    id = Column(String, primary_key=True, default=lambda: f"T{str(uuid.uuid4())[:6].upper()}")
    name = Column(String, nullable=False)
    phone = Column(String)
    email = Column(String)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    current_address = Column(String)
    certifications = Column(Text)  # JSON array stored as string
    rating = Column(Float, default=4.5)
    is_available = Column(Boolean, default=True)
    has_safety_flag = Column(Boolean, default=False)
    van_parts = Column(Text)  # JSON array of part codes
    jobs_completed_today = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    assignments = relationship("Assignment", back_populates="technician")


class Job(Base):
    __tablename__ = "jobs"

    id = Column(String, primary_key=True, default=lambda: f"J{str(uuid.uuid4())[:6].upper()}")
    customer_name = Column(String, nullable=False)
    customer_phone = Column(String)
    customer_tier = Column(String, default="Standard")  # Standard, Premium, Premier
    address = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    appliance_type = Column(String, nullable=False)  # HVAC, Washer, Refrigerator, etc.
    issue_description = Column(Text, nullable=False)
    required_parts = Column(Text)  # JSON array
    status = Column(Enum(JobStatus), default=JobStatus.open)
    priority = Column(Enum(JobPriority), default=JobPriority.normal)
    scheduled_time = Column(DateTime(timezone=True))
    sla_deadline = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    assignments = relationship("Assignment", back_populates="job")
    audit_logs = relationship("AuditLog", back_populates="job")


class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False)
    technician_id = Column(String, ForeignKey("technicians.id"), nullable=False)
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())
    estimated_arrival_minutes = Column(Integer)
    confidence_score = Column(Float)
    agent_reasoning = Column(Text)
    dispatched_by = Column(String, default="agent")  # agent or human

    job = relationship("Job", back_populates="assignments")
    technician = relationship("Technician", back_populates="assignments")


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, nullable=False)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=True)
    user_message = Column(Text, nullable=False)
    agent_response = Column(Text, nullable=False)
    tools_called = Column(Text)  # JSON list of tool names
    confidence_level = Column(Enum(ConfidenceLevel))
    confidence_score = Column(Float)
    escalated = Column(Boolean, default=False)
    decision_time_ms = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    job = relationship("Job", back_populates="audit_logs")


class DispatchMetric(Base):
    __tablename__ = "dispatch_metrics"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    date = Column(DateTime(timezone=True), server_default=func.now())
    jobs_dispatched = Column(Integer, default=0)
    avg_dispatch_time_ms = Column(Float)
    sla_met = Column(Boolean)
    escalated = Column(Boolean, default=False)
    technician_id = Column(String)
