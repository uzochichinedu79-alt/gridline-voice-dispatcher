
import json
from pathlib import Path

from app.models.telemetry import (
    EquipmentTelemetry,
    EquipmentType,
    EquipmentStatus,
)


class InfrastructureService:

    def __init__(self, data_path: str | None = None):
        project_root = Path(__file__).resolve().parents[2]

        self.data_path = (
            Path(data_path)
            if data_path
            else project_root / "data" / "infrastructure.json"
        )

        self.data = self._load_data()

    def _load_data(self) -> dict:
        if not self.data_path.exists():
            raise FileNotFoundError(
                f"Infrastructure dataset not found: {self.data_path}"
            )

        with self.data_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def get_operator(self) -> dict:
        return self.data["operator"]

    def get_all_sites(self) -> list[dict]:
        return self.data["sites"]

    def get_site(self, site_id: str) -> dict | None:
        for site in self.data["sites"]:
            if site["site_id"].lower() == site_id.lower():
                return site

        return None

    def find_site_by_name(self, name: str) -> dict | None:
        search_name = name.strip().lower()

        for site in self.data["sites"]:
            if search_name in site["name"].lower():
                return site

        return None

    def get_equipment(self, equipment_id: str) -> dict | None:
        for equipment in self.data["equipment"]:
            if equipment["equipment_id"].lower() == equipment_id.lower():
                return equipment

        return None

    def get_site_equipment(self, site_id: str) -> list[dict]:
        site = self.get_site(site_id)

        if site is None:
            return []

        equipment_ids = set(site["equipment_ids"])

        return [
            equipment
            for equipment in self.data["equipment"]
            if equipment["equipment_id"] in equipment_ids
        ]

    def get_site_telemetry(
        self,
        site_id: str,
    ) -> list[EquipmentTelemetry]:

        equipment_records = self.get_site_equipment(site_id)

        return [
            EquipmentTelemetry(
                equipment_id=record["equipment_id"],
                site_id=record["site_id"],
                equipment_type=EquipmentType(record["equipment_type"]),
                status=EquipmentStatus(record["status"]),
                power_output_kw=record.get("power_output_kw"),
                battery_charge_percent=record.get(
                    "battery_charge_percent"
                ),
                temperature_celsius=record.get("temperature_celsius"),
                fault_code=record.get("fault_code"),
            )
            for record in equipment_records
        ]

    def get_site_summary(self, site_id: str) -> dict | None:
        site = self.get_site(site_id)

        if site is None:
            return None

        equipment = self.get_site_equipment(site_id)

        return {
            "site": site,
            "equipment_count": len(equipment),
            "equipment_statuses": {
                "operational": sum(
                    item["status"] == "operational" for item in equipment
                ),
                "degraded": sum(
                    item["status"] == "degraded" for item in equipment
                ),
                "offline": sum(
                    item["status"] == "offline" for item in equipment
                ),
                "fault": sum(
                    item["status"] == "fault" for item in equipment
                ),
            },
        }
