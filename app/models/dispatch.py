
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field


class DispatchStatus(str, Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    ACCEPTED = "accepted"
    EN_ROUTE = "en_route"
    ARRIVED = "arrived"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class DispatchJob(BaseModel):
    dispatch_id: str = Field(
        default_factory=lambda: f"DSP-{uuid4().hex[:8].upper()}"
    )

    incident_id: str
    technician_id: str

    status: DispatchStatus = DispatchStatus.PENDING

    priority: int = Field(default=3, ge=1, le=5)
    estimated_response_minutes: int = Field(default=60, ge=0)

    assignment_reason: str = Field(
        min_length=5,
        max_length=500
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    assigned_at: datetime | None = None
    completed_at: datetime | None = None

    class Config:
        use_enum_values = True
