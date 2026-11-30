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
        """Create a Maintenance object from a dictionary or database row."""
        return cls(**dict(row))
    
    def to_dict(self):
        """Convert the Maintenance object into a dictionary."""
        return dict(self.__dict__)
    
    def is_completed(self):
        return self.status == "Completed"

  