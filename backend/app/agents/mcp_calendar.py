"""
MCP integration — uses Google Calendar MCP server to schedule technician
arrival windows when a job is assigned.

This demonstrates MCP tool usage via the Anthropic API's mcp_servers parameter,
a key preferred skill for the FDE role.
"""
import os
from datetime import datetime, timedelta
import anthropic

MCP_CALENDAR_URL = "https://calendarmcp.googleapis.com/mcp/v1"


def schedule_job_via_mcp(
    technician_name: str,
    customer_name: str,
    customer_address: str,
    appliance_type: str,
    scheduled_time: datetime,
    eta_minutes: int,
) -> dict:
    """
    Use Claude + Google Calendar MCP to create a technician appointment event.
    Returns the created event details or an error.
    """
    client = anthropic.Anthropic()

    arrival = scheduled_time
    end_time = arrival + timedelta(hours=2)  # standard 2hr service window

    prompt = f"""Create a Google Calendar event for a field service appointment:
- Title: "Service: {appliance_type} repair @ {customer_name}"
- Start: {arrival.isoformat()}
- End: {end_time.isoformat()}
- Description: Technician {technician_name} dispatched to {customer_address}. ETA {eta_minutes} min. Appliance: {appliance_type}.
- Add a reminder 30 minutes before.

Create this event now."""

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
            mcp_servers=[
                {
                    "type": "url",
                    "url": MCP_CALENDAR_URL,
                    "name": "google-calendar",
                }
            ],
        )

        text = " ".join(
            block.text for block in response.content if hasattr(block, "text")
        )

        return {
            "success": True,
            "message": text,
            "technician": technician_name,
            "scheduled_at": arrival.isoformat(),
            "end_at": end_time.isoformat(),
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "note": "Calendar scheduling failed — job assignment still confirmed",
        }


def get_technician_schedule(technician_name: str, date: datetime) -> dict:
    """
    Query Google Calendar MCP to check a technician's existing appointments
    for conflict detection before assigning a new job.
    """
    client = anthropic.Anthropic()

    prompt = f"""Check my Google Calendar for any events on {date.strftime('%Y-%m-%d')} 
that mention technician '{technician_name}'. List all events with their times. 
If none found, say 'No existing appointments found for {technician_name} today.'"""

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
            mcp_servers=[
                {
                    "type": "url",
                    "url": MCP_CALENDAR_URL,
                    "name": "google-calendar",
                }
            ],
        )

        text = " ".join(
            block.text for block in response.content if hasattr(block, "text")
        )

        return {"success": True, "schedule": text, "technician": technician_name}

    except Exception as e:
        return {"success": False, "error": str(e)}
