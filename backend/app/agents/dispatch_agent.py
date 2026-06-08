"""
Core dispatch agent — wraps Claude with tool-calling, guardrails, and audit logging.
"""
import json
import time
from typing import Any, Generator
from sqlalchemy.orm import Session
import anthropic

from app.tools.technician_tools import get_available_technicians, get_travel_time
from app.tools.job_tools import get_open_jobs, assign_job
from app.tools.support_tools import check_parts_availability, get_customer_history
from app.agents.guardrails import evaluate_dispatch_decision, score_dispatch_recommendation
from app.models.schema import AuditLog, ConfidenceLevel

CLAUDE_MODEL = "claude-sonnet-4-20250514"

SYSTEM_PROMPT = """You are an AI field service dispatch agent for Sears Home Services.
Your job is to help human dispatchers assign the right technician to each service job.

You have access to the following tools:
- get_available_technicians: Find certified, available technicians near a job location
- get_travel_time: Estimate travel time between two points
- check_parts_availability: Verify a technician has the required parts in their van
- get_customer_history: Look up a customer's service history and tier
- get_open_jobs: List all unassigned service jobs
- assign_job: Officially assign a job to a technician

When making a dispatch recommendation:
1. Always check available technicians first
2. Verify parts availability for the top candidates
3. Check customer history for preferred technician or tier info
4. Score your top recommendation and explain your reasoning clearly
5. Call assign_job only when you are confident (score >= 0.60)
6. If confidence is low or there's a rule violation, clearly state the issue and recommend human review

Be concise, data-driven, and transparent about your confidence level.
Format your final recommendation clearly: Technician name, ETA, confidence, key reasons."""


TOOL_DEFINITIONS = [
    {
        "name": "get_available_technicians",
        "description": "Get all available technicians certified for a given appliance type, sorted by proximity to the job.",
        "input_schema": {
            "type": "object",
            "properties": {
                "appliance_type": {"type": "string", "description": "Type of appliance (HVAC, Washer, Dryer, Refrigerator, Oven, Dishwasher, Microwave)"},
                "job_lat": {"type": "number", "description": "Job location latitude"},
                "job_lng": {"type": "number", "description": "Job location longitude"},
            },
            "required": ["appliance_type", "job_lat", "job_lng"],
        },
    },
    {
        "name": "get_travel_time",
        "description": "Estimate driving travel time between two lat/lng coordinates.",
        "input_schema": {
            "type": "object",
            "properties": {
                "origin_lat": {"type": "number"},
                "origin_lng": {"type": "number"},
                "dest_lat": {"type": "number"},
                "dest_lng": {"type": "number"},
            },
            "required": ["origin_lat", "origin_lng", "dest_lat", "dest_lng"],
        },
    },
    {
        "name": "check_parts_availability",
        "description": "Check if a specific technician has all required parts in their van.",
        "input_schema": {
            "type": "object",
            "properties": {
                "technician_id": {"type": "string"},
                "required_parts": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["technician_id", "required_parts"],
        },
    },
    {
        "name": "get_customer_history",
        "description": "Get service history and tier information for a customer.",
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_name": {"type": "string"},
            },
            "required": ["customer_name"],
        },
    },
    {
        "name": "get_open_jobs",
        "description": "List all currently open (unassigned) service jobs.",
        "input_schema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "assign_job",
        "description": "Officially assign a job to a technician. Only call this when confidence >= 0.60.",
        "input_schema": {
            "type": "object",
            "properties": {
                "job_id": {"type": "string"},
                "technician_id": {"type": "string"},
                "confidence_score": {"type": "number", "minimum": 0.0, "maximum": 1.0},
                "reasoning": {"type": "string"},
                "estimated_arrival_minutes": {"type": "integer"},
            },
            "required": ["job_id", "technician_id", "confidence_score", "reasoning", "estimated_arrival_minutes"],
        },
    },
]


def _execute_tool(tool_name: str, tool_input: dict, db: Session) -> Any:
    """Route tool calls to the appropriate function."""
    if tool_name == "get_available_technicians":
        return get_available_technicians(db, **tool_input)
    elif tool_name == "get_travel_time":
        return get_travel_time(**tool_input)
    elif tool_name == "check_parts_availability":
        return check_parts_availability(db, **tool_input)
    elif tool_name == "get_customer_history":
        return get_customer_history(db, **tool_input)
    elif tool_name == "get_open_jobs":
        return get_open_jobs(db)
    elif tool_name == "assign_job":
        return assign_job(db, **tool_input)
    else:
        return {"error": f"Unknown tool: {tool_name}"}


def run_dispatch_agent(
    user_message: str,
    session_id: str,
    db: Session,
    conversation_history: list[dict] | None = None,
    job_id: str | None = None,
) -> dict[str, Any]:
    """
    Run the dispatch agent for a single turn.
    Returns the agent's response, tools called, and audit info.
    """
    client = anthropic.Anthropic()
    start_time = time.time()

    messages = list(conversation_history or [])
    messages.append({"role": "user", "content": user_message})

    tools_called = []
    final_response = ""
    confidence_score = None
    escalated = False

    # Agentic loop — continues until Claude stops calling tools
    max_iterations = 10
    for _ in range(max_iterations):
        response = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=TOOL_DEFINITIONS,
            messages=messages,
        )

        # Collect text from response
        for block in response.content:
            if block.type == "text":
                final_response = block.text

        # If Claude is done, break
        if response.stop_reason == "end_turn":
            break

        # Process tool calls
        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tools_called.append(block.name)
                    result = _execute_tool(block.name, block.input, db)

                    # Extract confidence from assign_job calls
                    if block.name == "assign_job":
                        confidence_score = block.input.get("confidence_score")

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(result),
                    })

            # Add assistant turn + tool results to history
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})
        else:
            break

    decision_time_ms = int((time.time() - start_time) * 1000)

    # Determine confidence level for audit
    if confidence_score is None:
        confidence_score = 0.5  # informational response
        escalated = False
    else:
        escalated = confidence_score < 0.60

    if confidence_score >= 0.85:
        conf_level = ConfidenceLevel.high
    elif confidence_score >= 0.60:
        conf_level = ConfidenceLevel.medium
    elif confidence_score > 0.0:
        conf_level = ConfidenceLevel.low
    else:
        conf_level = ConfidenceLevel.escalated

    # Write audit log
    log = AuditLog(
        session_id=session_id,
        job_id=job_id,
        user_message=user_message,
        agent_response=final_response,
        tools_called=json.dumps(tools_called),
        confidence_level=conf_level,
        confidence_score=confidence_score,
        escalated=escalated,
        decision_time_ms=decision_time_ms,
    )
    db.add(log)
    db.commit()

    return {
        "response": final_response,
        "tools_called": tools_called,
        "confidence_score": confidence_score,
        "confidence_level": conf_level.value,
        "escalated": escalated,
        "decision_time_ms": decision_time_ms,
        "session_id": session_id,
    }
