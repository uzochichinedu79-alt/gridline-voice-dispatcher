
from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field


class EquipmentType(str, Enum):
    SOLAR_PANEL = "solar_panel"
    BATTERY = "battery"
    INVERTER = "inverter"
    GENERATOR = "generator"
    MINI_GRID = "mini_grid"


class EquipmentStatus(str, Enum):
    OPERATIONAL = "operational"
    DEGRADED = "degraded"
    OFFLINE = "offline"
    FAULT = "fault"
    UNKNOWN = "unknown"


class EquipmentTelemetry(BaseModel):
    equipment_id: str
    site_id: str

    equipment_type: EquipmentType
    status: EquipmentStatus = EquipmentStatus.UNKNOWN

    voltage: float | None = Field(default=None, ge=0)
    current: float | None = Field(default=None, ge=0)
    power_output_kw: float | None = Field(default=None, ge=0)
    battery_charge_percent: float | None = Field(
        default=None, ge=0, le=100
    )
    temperature_celsius: float | None = None

    fault_code: str | None = None
    last_updated: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    class Config:
        use_enum_values = True
