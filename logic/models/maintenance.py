from Config import MAINTENANCE_STATUSES
from logic.exceptions import ValidationError

class Maintenance:
    def __init__(
        self,
        maintenance_id,
        equipment_id,
        reported_by,
        description,
        status="Open",
        reported_at=None,
        completed_at=None
    ):

        if status not in MAINTENANCE_STATUSES:
            raise ValidationError(
            f"Invalid status: {status}. "
            f"Must be one of {MAINTENANCE_STATUSES}."
                    )

        self.maintenance_id = maintenance_id
        self.equipment_id = equipment_id
        self.reported_by = reported_by
        self.description = description
        self.status = status
        self.reported_at = reported_at
        self.completed_at = completed_at


    @classmethod
    def from_dict(cls, row):
        data = dict(row)

        return cls(
        maintenance_id=data["maintenance_id"],
        equipment_id=data["equipment_id"],
        reported_by=data["reported_by"],
        description=data["description"],
        status=data["status"],
        reported_at=data["reported_at"],
        completed_at=data.get("completed_at")
    )
  