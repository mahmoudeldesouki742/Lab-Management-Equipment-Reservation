from Config import EQUIPMENT_STATUSES
from logic.exceptions import ValidationError

class Equipment:
    def __init__(
        self,
        equipment_id,
        name,
        category_id,
        serial_number=None,
        location=None,
        description=None,
        status="Available",
        created_at=None,
        category_name=None
    ):

        if not name or not str(name).strip():
            raise ValidationError("Equipment name is required.")

        if status not in EQUIPMENT_STATUSES:
            raise ValidationError(
            f"Invalid status: {status}. "
            f"Must be one of {EQUIPMENT_STATUSES}."
            )

        self.equipment_id=equipment_id
        self.name=str(name).strip()
        self.category_id=category_id
        self.serial_number=serial_number
        self.location=location
        self.description=description
        self.status=status
        self.created_at=created_at
        self.category_name=category_name


    @classmethod
    def from_dict(cls, row):
        """Create an Equipment object from a dictionary or database row."""
        return cls(**dict(row))
        
    def to_dict(self):
        """Convert the equipment object into a dictionary."""
        return dict(self.__dict__)
        
    def is_available(self):
        return self.status == "Available"

    def is_retired(self):
        return self.status == "Retired"