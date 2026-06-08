"""Seed the database with realistic demo data."""
import json
import sys
import os
from datetime import datetime, timedelta
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.db.database import SessionLocal, engine
from app.models.schema import Base, Technician, Job, JobStatus, JobPriority


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Skip if already seeded
    if db.query(Technician).count() > 0:
        print("Database already seeded, skipping.")
        db.close()
        return

    print("Seeding database...")

    technicians = [
        Technician(
            id="T001",
            name="Marcus Johnson",
            phone="555-0101",
            email="mjohnson@service.com",
            latitude=41.8781,
            longitude=-87.6298,
            current_address="123 N Michigan Ave, Chicago, IL",
            certifications=json.dumps(["HVAC", "Refrigerator", "Dishwasher", "EPA 608"]),
            rating=4.8,
            is_available=True,
            van_parts=json.dumps(["AC-COMPRESSOR-R410", "FILTER-HVAC-16x20", "CAPACITOR-45-5MFD", "CONTACTOR-2P"]),
            jobs_completed_today=2,
        ),
        Technician(
            id="T002",
            name="Sarah Chen",
            phone="555-0102",
            email="schen@service.com",
            latitude=41.8827,
            longitude=-87.6233,
            current_address="456 W Adams St, Chicago, IL",
            certifications=json.dumps(["HVAC", "Washer", "Dryer", "Oven", "EPA 608"]),
            rating=4.9,
            is_available=True,
            van_parts=json.dumps(["AC-COMPRESSOR-R410", "DRAIN-PUMP-WH23X", "DRIVE-BELT-341241", "IGNITER-WB13K10014"]),
            jobs_completed_today=3,
        ),
        Technician(
            id="T003",
            name="DeShawn Williams",
            phone="555-0103",
            email="dwilliams@service.com",
            latitude=41.8650,
            longitude=-87.6350,
            current_address="789 S Wabash Ave, Chicago, IL",
            certifications=json.dumps(["Washer", "Dryer", "Refrigerator", "Dishwasher"]),
            rating=4.6,
            is_available=True,
            van_parts=json.dumps(["DRAIN-PUMP-WH23X", "WATER-INLET-WH13X", "DOOR-LATCH-WH01X", "COMPRESSOR-R134A"]),
            jobs_completed_today=1,
        ),
        Technician(
            id="T004",
            name="Linda Kowalski",
            phone="555-0104",
            email="lkowalski@service.com",
            latitude=41.8900,
            longitude=-87.6100,
            current_address="321 E Ohio St, Chicago, IL",
            certifications=json.dumps(["Oven", "Dishwasher", "Microwave", "Refrigerator"]),
            rating=4.7,
            is_available=False,  # On a job
            van_parts=json.dumps(["IGNITER-WB13K10014", "CONTROL-BOARD-WB27K5179", "PUMP-MOTOR-WD26X10015"]),
            jobs_completed_today=4,
        ),
        Technician(
            id="T005",
            name="Raj Patel",
            phone="555-0105",
            email="rpatel@service.com",
            latitude=41.8750,
            longitude=-87.6450,
            current_address="654 W Congress Pkwy, Chicago, IL",
            certifications=json.dumps(["HVAC", "Oven", "Refrigerator", "EPA 608"]),
            rating=4.5,
            is_available=True,
            has_safety_flag=False,
            van_parts=json.dumps(["CAPACITOR-45-5MFD", "FILTER-HVAC-16x20", "THERMOSTAT-HONEYWELL"]),
            jobs_completed_today=0,
        ),
    ]
    db.add_all(technicians)

    now = datetime.utcnow()
    jobs = [
        Job(
            id="J001",
            customer_name="Alice Nguyen",
            customer_phone="555-1001",
            customer_tier="Premier",
            address="850 N Lake Shore Dr, Chicago, IL",
            latitude=41.8950,
            longitude=-87.6155,
            appliance_type="HVAC",
            issue_description="AC unit not cooling. Makes grinding noise on startup. Temperature stuck at 82F.",
            required_parts=json.dumps(["AC-COMPRESSOR-R410", "CAPACITOR-45-5MFD"]),
            status=JobStatus.open,
            priority=JobPriority.urgent,
            scheduled_time=now + timedelta(hours=2),
            sla_deadline=now + timedelta(hours=4),
        ),
        Job(
            id="J002",
            customer_name="Bob Martinez",
            customer_phone="555-1002",
            customer_tier="Standard",
            address="1200 W Jackson Blvd, Chicago, IL",
            latitude=41.8780,
            longitude=-87.6530,
            appliance_type="Washer",
            issue_description="Washer won't drain. Water sitting at bottom after cycle. Error code E21.",
            required_parts=json.dumps(["DRAIN-PUMP-WH23X"]),
            status=JobStatus.open,
            priority=JobPriority.normal,
            scheduled_time=now + timedelta(hours=3),
            sla_deadline=now + timedelta(hours=6),
        ),
        Job(
            id="J003",
            customer_name="Carol Thompson",
            customer_phone="555-1003",
            customer_tier="Premium",
            address="400 E Randolph St, Chicago, IL",
            latitude=41.8848,
            longitude=-87.6218,
            appliance_type="Refrigerator",
            issue_description="Refrigerator not cooling. Freezer works but fridge section is warm. Food spoiling.",
            required_parts=json.dumps(["COMPRESSOR-R134A"]),
            status=JobStatus.open,
            priority=JobPriority.high,
            scheduled_time=now + timedelta(hours=1),
            sla_deadline=now + timedelta(hours=3),
        ),
        Job(
            id="J004",
            customer_name="David Kim",
            customer_phone="555-1004",
            customer_tier="Standard",
            address="2100 S Indiana Ave, Chicago, IL",
            latitude=41.8540,
            longitude=-87.6230,
            appliance_type="Oven",
            issue_description="Gas oven won't ignite. Clicking sound but no flame. Burners work fine.",
            required_parts=json.dumps(["IGNITER-WB13K10014"]),
            status=JobStatus.open,
            priority=JobPriority.normal,
            scheduled_time=now + timedelta(hours=4),
            sla_deadline=now + timedelta(hours=8),
        ),
        Job(
            id="J005",
            customer_name="Emma Wilson",
            customer_phone="555-1005",
            customer_tier="Premier",
            address="737 N Michigan Ave, Chicago, IL",
            latitude=41.8960,
            longitude=-87.6244,
            appliance_type="Dishwasher",
            issue_description="Dishwasher leaving dishes dirty. Spray arms not rotating. Possible blockage.",
            required_parts=json.dumps(["PUMP-MOTOR-WD26X10015"]),
            status=JobStatus.open,
            priority=JobPriority.low,
            scheduled_time=now + timedelta(hours=5),
            sla_deadline=now + timedelta(hours=10),
        ),
    ]
    db.add_all(jobs)
    db.commit()
    print(f"Seeded {len(technicians)} technicians and {len(jobs)} jobs.")
    db.close()


if __name__ == "__main__":
    seed()
