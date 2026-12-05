from datetime import datetime

from Config import DATETIME_FORMAT, MAINTENANCE_STATUSES
from data.database import Database
from data.repositories.maintenance_repository import MaintenanceRepository
from data.repositories.equipment_repository import EquipmentRepository
from data.repositories.user_repository import UserRepository
from data.repositories.reservation_repository import ReservationRepository
from data.repositories.history_repository import HistoryRepository

from logic.models.maintenance import Maintenance
from logic.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError
)

from logic.validators import (
    validate_required,
    validate_positive_int
)


class MaintenanceService:

    def __init__(self, db_path=None):
        """Initialize the database and required repositories."""

        self.database = Database(db_path=db_path)

        self.maintenance_repository = MaintenanceRepository(
            self.database
        )

        self.equipment_repository = EquipmentRepository(
            self.database
        )

        self.user_repository = UserRepository(
            self.database
        )

        self.history_repository = HistoryRepository(
            self.database
        )

        self.reservation_repository = ReservationRepository(
            self.database,
            self.history_repository
        )

    def create_maintenance(self, data):
        """Create a maintenance request and update equipment status."""

        # 1. Validate input data
        equipment_id = validate_positive_int(
            data.get("equipment_id"),
            "Equipment ID"
        )

        reported_by = validate_positive_int(
            data.get("reported_by"),
            "Reported by"
        )

        description = validate_required(
            data.get("description"),
            "Description"
        )

        # 2. Check whether equipment exists
        equipment = self.equipment_repository.get_equipment(
            equipment_id
        )

        if equipment is None:
            raise NotFoundError("Equipment not found.")

        # 3. Prevent maintenance for retired equipment
        if equipment["status"] == "Retired":
            raise ValidationError(
                "Retired equipment cannot be maintained."
            )

        # 4. Check whether the reporting user exists
        user = self.user_repository.get_by_id(reported_by)

        if user is None:
            raise NotFoundError("User not found.")

        # 5. Check for approved reservations
        now = datetime.now().strftime(DATETIME_FORMAT)

        future = "9999-12-31 23:59"

        has_reservations = self.reservation_repository.has_approved_overlap(
            equipment_id,
            now,
            future
        )

        if has_reservations:
            raise ConflictError(
                "Equipment has approved reservations. Cancel them first."
            )

        # 6. Create maintenance record
        maintenance_id = self.maintenance_repository.add_maintenance(
            equipment_id,
            reported_by,
            description
        )

        # 7. Update equipment status
        self.equipment_repository.update_status(
            equipment_id,
            "Under Maintenance"
        )

        # 8. Return the created maintenance object
        maintenance_data = self.maintenance_repository.get_maintenance(
            maintenance_id
        )

        return Maintenance.from_dict(maintenance_data)

    def complete_maintenance(self, maintenance_id):
        """Complete a maintenance request and update equipment status."""

        # 1. Get the maintenance record
        maintenance_data = self.maintenance_repository.get_maintenance(
            maintenance_id
        )

        if maintenance_data is None:
            raise NotFoundError("Maintenance not found.")

        # 2. Prevent completing an already completed request
        if maintenance_data["status"] == "Completed":
            raise ValidationError("Maintenance already completed.")

        equipment_id = maintenance_data["equipment_id"]

        # 3. Get the equipment
        equipment = self.equipment_repository.get_equipment(
            equipment_id
        )

        if equipment is None:
            raise NotFoundError("Equipment not found.")

        # 4. Complete the maintenance record
        completed_at = datetime.now().strftime(DATETIME_FORMAT)

        updated = self.maintenance_repository.update_status(
            maintenance_id,
            "Completed",
            completed_at
        )

        if not updated:
            raise NotFoundError("Maintenance not found.")

        # 5. Check for other open maintenance records
        open_maintenance = (
            self.maintenance_repository.get_open_by_equipment(
                equipment_id
            )
        )

        # 6. Update equipment status if necessary
        if not open_maintenance and equipment["status"] != "Retired":
            self.equipment_repository.update_status(
                equipment_id,
                "Available"
            )

        # 7. Return the updated maintenance object
        updated_data = self.maintenance_repository.get_maintenance(
            maintenance_id
        )

        return Maintenance.from_dict(updated_data)

    def update_maintenance_status(self, maintenance_id, new_status):
        """Change the status of a maintenance request."""

        # 1. Validate the new status
        if new_status not in MAINTENANCE_STATUSES:
            raise ValidationError(
                f"Invalid status: {new_status}."
            )

        # 2. Get the maintenance record
        maintenance_data = self.maintenance_repository.get_maintenance(
            maintenance_id
        )

        if maintenance_data is None:
            raise NotFoundError("Maintenance not found.")

        current_status = maintenance_data["status"]

        if current_status == "Completed":
            raise ValidationError(
                "A completed maintenance request cannot be changed."
            )

        if current_status == new_status:
            raise ValidationError(
                "The selected status is already current."
            )

        # 3. Completing has its own logic (completed_at + equipment status)
        if new_status == "Completed":
            return self.complete_maintenance(maintenance_id)

        # 4. Update status (completed_at stays empty)
        updated = self.maintenance_repository.update_status(
            maintenance_id,
            new_status,
            None
        )

        if not updated:
            raise NotFoundError("Maintenance not found.")

        # 5. Equipment stays under maintenance while the request is active
        self.equipment_repository.update_status(
            maintenance_data["equipment_id"],
            "Under Maintenance"
        )

        # 6. Return the updated maintenance object
        updated_data = self.maintenance_repository.get_maintenance(
            maintenance_id
        )

        return Maintenance.from_dict(updated_data)

    def get_all_maintenance(self):
        """Return all maintenance records."""

        maintenance_records = self.maintenance_repository.get_all()

        return [
            Maintenance(
                maintenance_id=record["maintenance_id"],
                equipment_id=record["equipment_id"],
                reported_by=record["reported_by"],
                description=record["description"],
                status=record["status"],
                reported_at=record["reported_at"],
                completed_at=record["completed_at"]
            )
            for record in maintenance_records
        ]