
from app.models.incident import Incident, IncidentType
from app.models.telemetry import EquipmentTelemetry, EquipmentType
from app.models.technician import Technician, TechnicianSkill
from app.models.dispatch import DispatchJob


def test_incident_model():
    incident = Incident(
        caller_name="Test Operator",
        caller_phone="+2348000000000",
        site_name="Community Clinic",
        site_location="Abuja",
        incident_type=IncidentType.POWER_OUTAGE,
        description="Complete power outage at the clinic",
    )

    assert incident.incident_id.startswith("GL-")
    assert incident.status == "reported"


def test_telemetry_model():
    telemetry = EquipmentTelemetry(
        equipment_id="INV-001",
        site_id="SITE-001",
        equipment_type=EquipmentType.INVERTER,
        power_output_kw=0,
    )

    assert telemetry.equipment_id == "INV-001"
    assert telemetry.power_output_kw == 0


def test_technician_model():
    technician = Technician(
        technician_id="TECH-001",
        full_name="Samuel Okafor",
        phone_number="+2348012345678",
        location="Abuja",
        skills=[TechnicianSkill.INVERTERS],
    )

    assert technician.status == "available"
    assert "inverters" in technician.skills


def test_dispatch_model():
    dispatch = DispatchJob(
        incident_id="GL-12345678",
        technician_id="TECH-001",
        assignment_reason="Technician has the required inverter skills",
    )

    assert dispatch.dispatch_id.startswith("DSP-")
    assert dispatch.status == "pending"
