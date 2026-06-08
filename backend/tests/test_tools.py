"""Tests for dispatch agent tools."""
import json
import pytest
from unittest.mock import MagicMock, patch

from app.tools.technician_tools import get_available_technicians, get_travel_time, _haversine_miles
from app.tools.support_tools import check_parts_availability
from app.agents.guardrails import evaluate_dispatch_decision, score_dispatch_recommendation
from app.models.schema import Technician


def test_haversine_distance():
    # Chicago downtown to O'Hare — roughly 17 miles
    dist = _haversine_miles(41.8781, -87.6298, 41.9742, -87.9073)
    assert 15 < dist < 20


def test_travel_time_returns_expected_keys():
    result = get_travel_time(41.8781, -87.6298, 41.8827, -87.6233)
    assert "distance_miles" in result
    assert "estimated_minutes" in result
    assert "traffic_condition" in result
    assert result["estimated_minutes"] > 0


def test_score_dispatch_recommendation_high():
    score = score_dispatch_recommendation(
        technician_rating=4.9,
        distance_miles=1.5,
        parts_coverage_percent=100,
        is_preferred_technician=True,
        jobs_completed_today=2,
    )
    assert score >= 0.80


def test_score_dispatch_recommendation_low():
    score = score_dispatch_recommendation(
        technician_rating=3.1,
        distance_miles=18.0,
        parts_coverage_percent=40,
        is_preferred_technician=False,
        jobs_completed_today=8,
    )
    assert score < 0.50


def test_guardrail_hard_block_safety_flag():
    result = evaluate_dispatch_decision(
        proposed_technician_id="T001",
        confidence_score=0.95,
        appliance_type="HVAC",
        technician_certifications=["HVAC"],
        technician_has_safety_flag=True,
        parts_all_available=True,
        customer_tier="Standard",
        job_priority="normal",
        total_available_technicians=3,
    )
    assert result.should_escalate is True
    assert result.confidence_level == "escalated"


def test_guardrail_hard_block_uncertified():
    result = evaluate_dispatch_decision(
        proposed_technician_id="T001",
        confidence_score=0.90,
        appliance_type="HVAC",
        technician_certifications=["Washer", "Dryer"],
        technician_has_safety_flag=False,
        parts_all_available=True,
        customer_tier="Standard",
        job_priority="normal",
        total_available_technicians=3,
    )
    assert result.should_escalate is True


def test_guardrail_low_confidence_escalation():
    result = evaluate_dispatch_decision(
        proposed_technician_id="T001",
        confidence_score=0.45,
        appliance_type="HVAC",
        technician_certifications=["HVAC"],
        technician_has_safety_flag=False,
        parts_all_available=True,
        customer_tier="Standard",
        job_priority="normal",
        total_available_technicians=3,
    )
    assert result.should_escalate is True
    assert result.confidence_level in ("low", "escalated")


def test_guardrail_passes_clean():
    result = evaluate_dispatch_decision(
        proposed_technician_id="T002",
        confidence_score=0.88,
        appliance_type="HVAC",
        technician_certifications=["HVAC", "Washer"],
        technician_has_safety_flag=False,
        parts_all_available=True,
        customer_tier="Standard",
        job_priority="normal",
        total_available_technicians=4,
    )
    assert result.should_escalate is False
    assert result.confidence_level == "high"
