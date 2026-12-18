
from app.models.incident import Incident
from app.services.infrastructure_service import InfrastructureService
from app.services.triage_engine import IncidentTriageEngine


class IncidentInvestigationService:

    def __init__(self):
        self.infrastructure = InfrastructureService()
        self.triage_engine = IncidentTriageEngine()

    def investigate(self, incident: Incident) -> dict:

        # Find the infrastructure site.
        site = self.infrastructure.find_site_by_name(
            incident.site_name
        )

        if site is None:
            return {
                "success": False,
                "incident_id": incident.incident_id,
                "message": (
                    "The reported infrastructure site could not "
                    "be identified."
                ),
                "site_found": False,
                "telemetry": [],
                "triage": None,
            }

        # Retrieve site equipment and telemetry.
        telemetry = self.infrastructure.get_site_telemetry(
            site["site_id"]
        )

        # Use registered site information rather than relying only
        # on the caller's description.
        incident.is_critical_site = site["critical_site"]

        incident.affected_people = max(
            incident.affected_people,
            site["people_served"],
        )

        # Assess the incident using the available evidence.
        triage_result = self.triage_engine.assess(
            incident,
            telemetry,
        )

        # Return a structured investigation report.
        return {
            "success": True,
            "incident_id": incident.incident_id,
            "site_found": True,
            "site": {
                "site_id": site["site_id"],
                "name": site["name"],
                "location": site["location"],
                "site_type": site["site_type"],
                "critical_site": site["critical_site"],
                "people_served": site["people_served"],
            },
            "telemetry": [
                item.model_dump(mode="json")
                for item in telemetry
            ],
            "triage": triage_result.to_dict(),
        }
