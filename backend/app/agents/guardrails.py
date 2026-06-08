"""Guardrails: confidence scoring, rule checks, and escalation logic."""
from dataclasses import dataclass
from enum import Enum


class EscalationReason(str, Enum):
    LOW_CONFIDENCE = "low_confidence"
    UNCERTIFIED_TECHNICIAN = "uncertified_technician"
    SAFETY_FLAG = "safety_flag"
    NO_TECHNICIANS_AVAILABLE = "no_technicians_available"
    PARTS_UNAVAILABLE = "parts_unavailable"
    URGENT_PREMIER = "urgent_premier_requires_review"


@dataclass
class GuardrailResult:
    should_escalate: bool
    confidence_level: str  # high, medium, low, escalated
    confidence_score: float
    reasons: list[str]
    warnings: list[str]


def evaluate_dispatch_decision(
    proposed_technician_id: str | None,
    confidence_score: float,
    appliance_type: str,
    technician_certifications: list[str],
    technician_has_safety_flag: bool,
    parts_all_available: bool,
    customer_tier: str,
    job_priority: str,
    total_available_technicians: int,
) -> GuardrailResult:
    """
    Apply rule-based guardrails to a proposed dispatch decision.
    Returns escalation recommendation and confidence classification.
    """
    reasons = []
    warnings = []
    hard_block = False

    # Hard rules — always escalate
    if technician_has_safety_flag:
        reasons.append(f"Technician has an active safety flag")
        hard_block = True

    if appliance_type.upper() not in [c.upper() for c in technician_certifications]:
        reasons.append(f"Technician not certified for {appliance_type}")
        hard_block = True

    if total_available_technicians == 0:
        reasons.append("No technicians currently available")
        hard_block = True

    # Soft warnings — reduce confidence
    if not parts_all_available:
        warnings.append("Some required parts are not in technician's van — may need warehouse pickup")
        confidence_score = max(0.0, confidence_score - 0.15)

    if customer_tier == "Premier" and job_priority in ("urgent", "high"):
        warnings.append("Premier customer with urgent job — consider notifying account manager")

    if confidence_score < 0.60 and not hard_block:
        reasons.append(f"Confidence score {confidence_score:.2f} below threshold of 0.60")

    # Final determination
    should_escalate = hard_block or confidence_score < 0.60

    if hard_block:
        level = "escalated"
        confidence_score = 0.0
    elif confidence_score >= 0.85:
        level = "high"
    elif confidence_score >= 0.60:
        level = "medium"
    else:
        level = "low"

    return GuardrailResult(
        should_escalate=should_escalate,
        confidence_level=level,
        confidence_score=round(confidence_score, 3),
        reasons=reasons,
        warnings=warnings,
    )


def score_dispatch_recommendation(
    technician_rating: float,
    distance_miles: float,
    parts_coverage_percent: float,
    is_preferred_technician: bool,
    jobs_completed_today: int,
) -> float:
    """
    Score a dispatch recommendation on a 0.0–1.0 scale.
    Weights: proximity > parts > rating > workload > preference
    """
    # Proximity score (closer = better, capped at 20 miles)
    proximity = max(0.0, 1.0 - (distance_miles / 20.0))

    # Parts score
    parts = parts_coverage_percent / 100.0

    # Rating score (normalized 3–5 scale)
    rating = max(0.0, (technician_rating - 3.0) / 2.0)

    # Workload penalty (penalize if > 5 jobs today)
    workload = max(0.0, 1.0 - max(0, jobs_completed_today - 5) * 0.15)

    # Preference bonus
    preference = 0.1 if is_preferred_technician else 0.0

    score = (
        proximity * 0.35
        + parts * 0.30
        + rating * 0.20
        + workload * 0.10
        + preference * 0.05
    )
    return round(min(1.0, score), 3)
