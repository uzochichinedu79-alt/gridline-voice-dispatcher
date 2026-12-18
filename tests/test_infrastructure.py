
from app.models.incident import Incident, IncidentType
from app.services.infrastructure_service import InfrastructureService
from app.services.incident_investigation import IncidentInvestigationService


def make_incident(site_name: str) -> Incident:
    return Incident.model_construct(
        incident_id="GL-TEST-001",
        caller_name="Test Caller",
        caller_phone="+2348000000000",
        site_name=site_name,
        incident_type=IncidentType.POWER_OUTAGE,
        description="The site has lost power.",
        affected_people=1,
        is_critical_site=False,
    )


def test_infrastructure_loads_sites():
    service = InfrastructureService()

    sites = service.get_all_sites()

    assert len(sites) == 3
    assert service.get_site("SITE-001") is not None


def test_infrastructure_loads_site_telemetry():
    service = InfrastructureService()

    telemetry = service.get_site_telemetry("SITE-001")

    assert len(telemetry) == 3
    assert all(item.site_id == "SITE-001" for item in telemetry)


def test_investigation_identifies_critical_clinic():
    service = IncidentInvestigationService()
    incident = make_incident("Kubwa Community Health Centre")

    result = service.investigate(incident)

    assert result["success"] is True
    assert result["site_found"] is True
    assert result["site"]["critical_site"] is True
    assert result["triage"]["severity"] == "critical"


def test_investigation_handles_unknown_site():
    service = IncidentInvestigationService()
    incident = make_incident("Unknown Facility")

    result = service.investigate(incident)

    assert result["success"] is False
    assert result["site_found"] is False
    assert result["triage"] is None
