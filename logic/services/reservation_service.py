from datetime import datetime, timedelta

from Config import DATETIME_FORMAT, MAX_RESERVATION_DAYS

from data.database import Database

from data.repositories.history_repository import HistoryRepository
from data.repositories.reservation_repository import ReservationRepository
from data.repositories.user_repository import UserRepository
from data.repositories.equipment_repository import EquipmentRepository

from logic.exceptions import (
    ValidationError,
    NotFoundError,
    PermissionError,
    ConflictError
)

from logic.models.reservation import Reservation
from logic.validators import validate_required


class ReservationService:
    def __init__(self, db_path=None):
        self.database = Database(db_path=db_path)

        self.history_repository = HistoryRepository(self.database)

        self.reservation_repository = ReservationRepository(
            self.database,
            self.history_repository
        )

        self.user_repository = UserRepository(self.database)
        self.equipment_repository = EquipmentRepository(self.database)

    ALLOWED_TRANSITIONS = {
        "Pending": {"Approved", "Rejected", "Cancelled"},
        "Approved": {"Cancelled", "Completed"},
        "Rejected": set(),
        "Cancelled": set(),
        "Completed": set()
    }    
    
    def _get_or_raise(self, reservation_id):
        reservation_data = self.reservation_repository.get_reservation(
            reservation_id
        )

        if reservation_data is None:
            raise NotFoundError("Reservation not found.")

        return Reservation.from_dict(reservation_data)  

    def _change_status(
        self, reservation_id, new_status, changed_by,
        notes=None, reason=None
    ):
        reservation = self._get_or_raise(reservation_id)
        actor = self.user_repository.get_by_id(changed_by)
        if actor is None:
            raise NotFoundError("User not found.")
        if actor["role"] != "Admin":
            if new_status != "Cancelled":
                raise PermissionError("Only admins can change this reservation status.")
            if reservation.user_id != changed_by:
                raise PermissionError("You can only cancel your own reservation.")
        
        if new_status not in self.ALLOWED_TRANSITIONS[reservation.status]:
            raise ValidationError("Invalid reservation status transition.")
        if new_status == "Rejected":
            reason = validate_required(reason, "Rejection reason")

        updated = self.reservation_repository.update_status_with_history(
            reservation_id,
            new_status,
            changed_by,
            notes=notes,
            rejection_reason=reason
        )

        if not updated:
            raise NotFoundError("Reservation not found.")

        return self._get_or_raise(reservation_id)

    def get_all_reservations(self):
        """Return all reservations."""

        reservations = self.reservation_repository.get_all()

        return [
            Reservation.from_dict(item)
            for item in reservations
        ]


    def get_user_reservations(self, user_id):
        """Return reservations belonging to a specific user."""

        reservations = self.reservation_repository.get_by_user(user_id)

        return [
            Reservation.from_dict(item)
            for item in reservations
        ]
    
    def _parse_time(self, value, field_name):
        try:
            return datetime.strptime(value, DATETIME_FORMAT)

        except (ValueError, TypeError):
            raise ValidationError(
                f"{field_name} must be in format {DATETIME_FORMAT}."
            )

    def create_reservation(
        self, 
        user_id, 
        equipment_id, 
        start_time, 
        end_time, 
        purpose
    ):
        # Both Admin and Researcher are allowed to create reservations.
        
        # 1. Check if user exists
        user = self.user_repository.get_by_id(user_id)

        if user is None:
            raise NotFoundError("User not found.")

        # 2. Validate purpose
        purpose = validate_required(purpose, "Purpose")
        if not isinstance(purpose, str):
            raise ValidationError("Purpose must be text.")

        # 3. Parse datetime strings
        start_dt = self._parse_time(start_time, "Start time")
        end_dt = self._parse_time(end_time, "End time")

        # 4. Validate start time
        if start_dt <= datetime.now():
            raise ValidationError("Start time must be in the future.")

        # 5. Validate end time
        if end_dt <= start_dt:
            raise ValidationError("End time must be after start time.")

        # 6. Validate reservation duration
        if end_dt - start_dt > timedelta(days=MAX_RESERVATION_DAYS):
            raise ValidationError(
                f"Reservation cannot exceed {MAX_RESERVATION_DAYS} days."
            )

        # 7. Check equipment
        equipment = self.equipment_repository.get_equipment(equipment_id)

        if equipment is None:
            raise NotFoundError("Equipment not found.")

        if equipment["status"] != "Available":
            raise ValidationError("Equipment is not available for reservation.")

        # 8. Check reservation conflicts
        conflicts = self.reservation_repository.find_conflicts(
            equipment_id,
            start_time,
            end_time
        )

        if conflicts:
            raise ConflictError(
                "Equipment is already reserved during this period."
            )

        # 9. Create reservation with history
        reservation_id = self.reservation_repository.add_reservation_with_history(
            user_id,
            equipment_id,
            start_time,
            end_time,
            purpose
        )

        # 10. Return Reservation object
        return self._get_or_raise(reservation_id)
       # ---------- Public status actions ----------

    def approve(self, reservation_id, admin_id, notes=None):
        return self._change_status(
            reservation_id, "Approved", admin_id, notes=notes
        )

    def reject(self, reservation_id, admin_id, reason, notes=None):
        return self._change_status(
            reservation_id, "Rejected", admin_id,
            notes=notes, reason=reason
        )

    def cancel(self, reservation_id, user_id, notes=None):
        return self._change_status(
            reservation_id, "Cancelled", user_id, notes=notes
        )

    def complete(self, reservation_id, admin_id, notes=None):
        return self._change_status(
            reservation_id, "Completed", admin_id, notes=notes
        )

    # ---------- Lookups used by the UI ----------

    def get_user_name(self, user_id):
        user = self.user_repository.get_by_id(user_id)

        if user is None:
            return f"User #{user_id}"

        for key in ("full_name", "name", "username"):
            if user[key] if key in user.keys() else None:
                return user[key]

        return f"User #{user_id}"

    def get_equipment_name(self, equipment_id):
        equipment = self.equipment_repository.get_equipment(equipment_id)

        if equipment is None:
            return f"Equipment #{equipment_id}"

        return equipment["name"]

    def get_equipment_options(self):
        """قائمة المعدات (id, name, status) لاستخدامها في الفلاتر وفورم الحجز."""

        # الاسم المتفق عليه get_all_equipment في الأول
        for method_name in ("get_all_equipment", "get_all", "list_equipment"):
            method = getattr(self.equipment_repository, method_name, None)

            if method:
                return [
                    {
                        # اسم العمود في جدول Equipment هو equipment_id
                        "id": item["equipment_id"],
                        "name": item["name"],
                        "status": item["status"],
                    }
                    for item in method()
                ]

        return []