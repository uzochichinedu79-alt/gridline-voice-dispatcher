
from enum import Enum

from pydantic import BaseModel, Field


class TechnicianSkill(str, Enum):
    SOLAR_PV = "solar_pv"
    BATTERY_SYSTEMS = "battery_systems"
    INVERTERS = "inverters"
    GENERATORS = "generators"
    MINI_GRIDS = "mini_grids"
    ELECTRICAL_SYSTEMS = "electrical_systems"


class TechnicianStatus(str, Enum):
    AVAILABLE = "available"
    ASSIGNED = "assigned"
    OFF_DUTY = "off_duty"
    UNAVAILABLE = "unavailable"


class Technician(BaseModel):
    technician_id: str

    full_name: str = Field(min_length=2, max_length=100)
    phone_number: str = Field(min_length=7, max_length=20)

    location: str
    skills: list[TechnicianSkill] = Field(min_length=1)

    status: TechnicianStatus = TechnicianStatus.AVAILABLE

    years_experience: int = Field(default=0, ge=0)
    estimated_response_minutes: int = Field(default=60, ge=0)

    class Config:
        use_enum_values = True
