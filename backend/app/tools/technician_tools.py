"""Tools for technician lookup and travel time estimation."""
import json
import math
from typing import Any
from sqlalchemy.orm import Session

from app.models.schema import Technician


def get_available_technicians(db: Session, appliance_type: str, job_lat: float, job_lng: float) -> dict[str, Any]:
    """
    Get all available technicians certified for a given appliance type,
    sorted by distance from the job location.
    """
    technicians = (
        db.query(Technician)
        .filter(Technician.is_available == True)
        .filter(Technician.has_safety_flag == False)
        .all()
    )

    results = []
    for tech in technicians:
        certs = json.loads(tech.certifications or "[]")
        if appliance_type.upper() not in [c.upper() for c in certs]:
            continue

        distance_miles = _haversine_miles(tech.latitude, tech.longitude, job_lat, job_lng)
        eta_minutes = int(distance_miles * 3.5 + 5)  # realistic urban estimate

        results.append({
            "id": tech.id,
            "name": tech.name,
            "rating": tech.rating,
            "distance_miles": round(distance_miles, 2),
            "eta_minutes": eta_minutes,
            "current_address": tech.current_address,
            "certifications": certs,
            "jobs_completed_today": tech.jobs_completed_today,
            "van_parts": json.loads(tech.van_parts or "[]"),
        })

    results.sort(key=lambda x: (x["distance_miles"], -x["rating"]))
    return {"available_technicians": results, "total_available": len(results)}


def get_travel_time(origin_lat: float, origin_lng: float, dest_lat: float, dest_lng: float) -> dict[str, Any]:
    """Estimate travel time between two coordinates (urban driving model)."""
    distance = _haversine_miles(origin_lat, origin_lng, dest_lat, dest_lng)
    # Urban speed model: ~15mph average with traffic
    eta_minutes = int(distance * 4 + random_traffic_factor(distance))
    return {
        "distance_miles": round(distance, 2),
        "estimated_minutes": eta_minutes,
        "traffic_condition": _traffic_label(eta_minutes, distance),
    }


def _haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 3958.8  # Earth radius in miles
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def random_traffic_factor(distance: float) -> int:
    import random
    base = int(distance * 0.5)
    return random.randint(max(0, base - 2), base + 4)


def _traffic_label(eta: int, distance: float) -> str:
    ratio = eta / max(distance, 0.1)
    if ratio < 4:
        return "light"
    if ratio < 6:
        return "moderate"
    return "heavy"
