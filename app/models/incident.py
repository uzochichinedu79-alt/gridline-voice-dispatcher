
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field


class IncidentType(str, Enum):
    POWER_OUTAGE = "power_outage"
    LOW_POWER_OUTPUT = "low_power_output"
    BATTERY_FAILURE = "battery_failure"
    INVERTER_FAILURE = "inverter_failure"
    EQUIPMENT_DAMAGE = "equipment_damage"
    UNKNOWN = "unknown"


class IncidentSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IncidentStatus(str, Enum):
    REPORTED = "reported"
    INVESTIGATING = "investigating"
    DISPATCHED = "dispatched"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CANCELLED = "cancelled"


class Incident(BaseModel):
    incident_id: str = Field(
        default_factory=lambda: f"GL-{uuid4().hex[:8].upper()}"
    )

    caller_name: str = Field(min_length=2, max_length=100)
    caller_phone: str = Field(min_length=7, max_length=20)

    site_name: str = Field(min_length=2, max_length=150)
    site_location: str = Field(min_length=2, max_length=200)

    incident_type: IncidentType = IncidentType.UNKNOWN
    description: str = Field(min_length=5, max_length=2000)

    severity: IncidentSeverity = IncidentSeverity.MEDIUM
    status: IncidentStatus = IncidentStatus.REPORTED

    affected_people: int = Field(default=0, ge=0)
    is_critical_site: bool = False

    reported_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    assigned_technician_id: str | None = None

    class Config:
        use_enum_values = True
