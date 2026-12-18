
from app.models.incident import (
    Incident,
    IncidentSeverity,
    IncidentType,
)
from app.models.telemetry import (
    EquipmentTelemetry,
    EquipmentStatus,
)


class TriageResult:
    def __init__(
        self,
        severity: IncidentSeverity,
        reasons: list[str],
        recommended_action: str,
    ):
        self.severity = severity
        self.reasons = reasons
        self.recommended_action = recommended_action

    def to_dict(self) -> dict:
        return {
            "severity": self.severity.value,
            "reasons": self.reasons,
            "recommended_action": self.recommended_action,
        }


class IncidentTriageEngine:

    LOW_BATTERY_THRESHOLD = 10.0
    HIGH_TEMPERATURE_THRESHOLD = 70.0

    @staticmethod
    def assess(
        incident: Incident,
        telemetry: list[EquipmentTelemetry] | None = None,
    ) -> TriageResult:

        telemetry = telemetry or []

        reasons = []
        severity = IncidentSeverity.LOW

        if incident.is_critical_site:
            severity = IncidentSeverity.CRITICAL
            reasons.append(
                "The affected location is designated as critical infrastructure."
            )

        if incident.affected_people >= 100:
            severity = IncidentSeverity.CRITICAL
            reasons.append(
                "At least 100 people are reported to be affected."
            )
        elif incident.affected_people >= 20:
            if severity != IncidentSeverity.CRITICAL:
                severity = IncidentSeverity.HIGH
            reasons.append(
                "A significant number of people are affected."
            )

        if incident.incident_type == IncidentType.POWER_OUTAGE:
            if severity not in (
                IncidentSeverity.CRITICAL,
                IncidentSeverity.HIGH,
            ):
                severity = IncidentSeverity.HIGH

            reasons.append(
                "A complete power outage has been reported."
            )

        elif incident.incident_type in (
            IncidentType.BATTERY_FAILURE,
            IncidentType.INVERTER_FAILURE,
            IncidentType.EQUIPMENT_DAMAGE,
        ):
            if severity == IncidentSeverity.LOW:
                severity = IncidentSeverity.MEDIUM

            reasons.append(
                f"Reported incident involves {incident.incident_type.value}."
            )

        elif incident.incident_type == IncidentType.LOW_POWER_OUTPUT:
            if severity == IncidentSeverity.LOW:
                severity = IncidentSeverity.MEDIUM

            reasons.append(
                "Reduced equipment output has been reported."
            )

        for equipment in telemetry:

            if equipment.status == EquipmentStatus.FAULT:
                if severity != IncidentSeverity.CRITICAL:
                    severity = IncidentSeverity.HIGH

                reasons.append(
                    f"Equipment {equipment.equipment_id} reports a fault."
                )

            elif equipment.status == EquipmentStatus.OFFLINE:
                if severity == IncidentSeverity.LOW:
                    severity = IncidentSeverity.MEDIUM

                reasons.append(
                    f"Equipment {equipment.equipment_id} is offline."
                )

            elif equipment.status == EquipmentStatus.DEGRADED:
                if severity == IncidentSeverity.LOW:
                    severity = IncidentSeverity.MEDIUM

                reasons.append(
                    f"Equipment {equipment.equipment_id} is degraded."
                )

            if (
                equipment.battery_charge_percent is not None
                and equipment.battery_charge_percent
                <= IncidentTriageEngine.LOW_BATTERY_THRESHOLD
            ):
                if severity != IncidentSeverity.CRITICAL:
                    severity = IncidentSeverity.HIGH

                reasons.append(
                    f"Equipment {equipment.equipment_id} battery charge "
                    f"is critically low at "
                    f"{equipment.battery_charge_percent}%."
                )

            if (
                equipment.temperature_celsius is not None
                and equipment.temperature_celsius
                >= IncidentTriageEngine.HIGH_TEMPERATURE_THRESHOLD
            ):
                if severity != IncidentSeverity.CRITICAL:
                    severity = IncidentSeverity.HIGH

                reasons.append(
                    f"Equipment {equipment.equipment_id} temperature "
                    f"is elevated at "
                    f"{equipment.temperature_celsius}°C."
                )

        if not reasons:
            reasons.append(
                "No elevated-risk indicators were identified from the available information."
            )

        recommendations = {
            IncidentSeverity.CRITICAL:
                "Immediate human escalation and priority technician dispatch.",
            IncidentSeverity.HIGH:
                "Urgent technician dispatch and active incident monitoring.",
            IncidentSeverity.MEDIUM:
                "Schedule technician assessment and monitor equipment.",
            IncidentSeverity.LOW:
                "Record incident and arrange routine investigation.",
        }

        return TriageResult(
            severity=severity,
            reasons=reasons,
            recommended_action=recommendations[severity],
        )


def test_low_battery_escalates_incident():
    incident = create_incident()

    telemetry = [
        EquipmentTelemetry(
            equipment_id="BAT-001",
            site_id="SITE-001",
            equipment_type=EquipmentType.BATTERY,
            battery_charge_percent=8.0,
        )
    ]

    result = IncidentTriageEngine.assess(incident, telemetry)

    assert result.severity == IncidentSeverity.HIGH
    assert any("critically low" in reason for reason in result.reasons)


def test_high_temperature_escalates_incident():
    incident = create_incident()

    telemetry = [
        EquipmentTelemetry(
            equipment_id="INV-002",
            site_id="SITE-001",
            equipment_type=EquipmentType.INVERTER,
            temperature_celsius=75.0,
        )
    ]

    result = IncidentTriageEngine.assess(incident, telemetry)

    assert result.severity == IncidentSeverity.HIGH
    assert any("elevated" in reason for reason in result.reasons)
