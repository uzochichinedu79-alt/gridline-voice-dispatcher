
from app.models.incident import (
    Incident,
    IncidentSeverity,
    IncidentType,
)
from app.models.telemetry import (
    EquipmentTelemetry,
    EquipmentType,
    EquipmentStatus,
)
from app.services.triage_engine import IncidentTriageEngine


def create_incident(**overrides):
    data = {
        "caller_name": "Test Operator",
        "caller_phone": "+2348000000000",
        "site_name": "Community Clinic",
        "site_location": "Abuja",
        "incident_type": IncidentType.UNKNOWN,
        "description": "Equipment is experiencing an operational issue.",
    }
    data.update(overrides)
    return Incident(**data)


def test_routine_incident_is_low_severity():
    incident = create_incident()

    result = IncidentTriageEngine.assess(incident)

    assert result.severity == IncidentSeverity.LOW


def test_power_outage_is_high_severity():
    incident = create_incident(
        incident_type=IncidentType.POWER_OUTAGE
    )

    result = IncidentTriageEngine.assess(incident)

    assert result.severity == IncidentSeverity.HIGH
    assert any("power outage" in reason for reason in result.reasons)


def test_critical_site_is_critical():
    incident = create_incident(
        is_critical_site=True,
        incident_type=IncidentType.POWER_OUTAGE,
    )

    result = IncidentTriageEngine.assess(incident)

    assert result.severity == IncidentSeverity.CRITICAL


def test_equipment_fault_escalates_incident():
    incident = create_incident()

    telemetry = [
        EquipmentTelemetry(
            equipment_id="INV-001",
            site_id="SITE-001",
            equipment_type=EquipmentType.INVERTER,
            status=EquipmentStatus.FAULT,
        )
    ]

    result = IncidentTriageEngine.assess(incident, telemetry)

    assert result.severity == IncidentSeverity.HIGH
    assert any("INV-001" in reason for reason in result.reasons)


def test_triage_result_contains_recommendation():
    incident = create_incident()

    result = IncidentTriageEngine.assess(incident)

    output = result.to_dict()

    assert output["severity"] == "low"
    assert output["recommended_action"]
    assert len(output["reasons"]) > 0
