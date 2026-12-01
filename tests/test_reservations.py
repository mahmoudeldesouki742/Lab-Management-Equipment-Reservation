
import os
import tempfile
import unittest

from datetime import datetime, timedelta

from Config import DATETIME_FORMAT, MAX_RESERVATION_DAYS

from logic.services.reservation_service import ReservationService
from logic.models.reservation import Reservation

from data.repositories.category_repository import CategoryRepository

from logic.exceptions import (
    ValidationError,
    NotFoundError,
    PermissionError,
    ConflictError
)


class TestReservationService(unittest.TestCase):
    """Test reservation creation, status changes, permissions, and history."""

    def setUp(self):
        """Create a temporary database and prepare test data."""

        # Create a temporary directory.
        self.temp_dir = tempfile.TemporaryDirectory()

        # Define the temporary database path.
        db_path = os.path.join(
            self.temp_dir.name,
            "test_reservations.db"
        )

        # Initialize the reservation service.
        self.service = ReservationService(db_path=db_path)

        # Create the database tables.
        self.service.database.init_schema()

        # Create a category.
        self.category_repository = CategoryRepository(
            self.service.database
        )

        self.category_id = self.category_repository.add_category(
            "Test Category",
            "Category for reservation tests"
        )

        # Create an admin user.
        self.admin_id = self.service.user_repository.add_user(
            "admin_test",
            "admin_hash",
            "Test Admin",
            "Admin"
        )

        # Create a researcher user.
        self.researcher_id = self.service.user_repository.add_user(
            "researcher_test",
            "researcher_hash",
            "Test Researcher",
            "Researcher"
        )

        # Create another researcher.
        self.other_researcher_id = self.service.user_repository.add_user(
            "researcher_test_2",
            "researcher_hash_2",
            "Other Researcher",
            "Researcher"
        )

        # Create available equipment.
        self.equipment_id = (
            self.service.equipment_repository.add_equipment(
                "Test Equipment",
                self.category_id,
                "TEST-001",
                "Test Lab",
                "Equipment for reservation tests",
                "Available"
            )
        )

    def tearDown(self):
        """Close the database and remove temporary files."""

        # Close the database connection.
        self.service.database.close()

        # Remove the temporary directory.
        self.temp_dir.cleanup()

    def get_future_times(self, days=1, duration_hours=2):
        """Generate valid future reservation start and end times."""

        # Generate a future start time.
        start_dt = datetime.now() + timedelta(days=days)

        # Generate the end time.
        end_dt = start_dt + timedelta(hours=duration_hours)

        # Convert datetime objects to the required format.
        start_time = start_dt.strftime(DATETIME_FORMAT)
        end_time = end_dt.strftime(DATETIME_FORMAT)

        return start_time, end_time

    def create_test_reservation(self, user_id=None):
        """Create a reservation using valid test data."""

        # Generate valid reservation times.
        start_time, end_time = self.get_future_times()

        # Create the reservation.
        return self.service.create_reservation(
            user_id or self.researcher_id,
            self.equipment_id,
            start_time,
            end_time,
            "Research project"
        )

    # --------------------------------------------------
    # Reservation Creation Tests
    # --------------------------------------------------

    def test_create_reservation_success(self):
        """Test successful creation of a new reservation."""

        # Generate valid reservation times.
        start_time, end_time = self.get_future_times()

        # Create the reservation.
        reservation = self.service.create_reservation(
            self.researcher_id,
            self.equipment_id,
            start_time,
            end_time,
            "Research project"
        )

        # Check the returned object.
        self.assertIsInstance(reservation, Reservation)

        # Check reservation information.
        self.assertEqual(reservation.user_id, self.researcher_id)
        self.assertEqual(reservation.equipment_id, self.equipment_id)
        self.assertEqual(reservation.status, "Pending")
        self.assertEqual(reservation.purpose, "Research project")

        # Retrieve the saved reservation.
        saved_reservation = (
            self.service.reservation_repository.get_reservation(
                reservation.reservation_id
            )
        )

        # Make sure the reservation was saved.
        self.assertIsNotNone(saved_reservation)

        # Check the initial history record.
        history = (
            self.service.history_repository.get_history_for_reservation(
                reservation.reservation_id
            )
        )

        self.assertEqual(len(history), 1)
        self.assertIsNone(history[0]["old_status"])
        self.assertEqual(history[0]["new_status"], "Pending")

    def test_create_reservation_non_existing_user(self):
        """Test reservation creation with a non-existing user."""

        # Generate valid reservation times.
        start_time, end_time = self.get_future_times()

        # Check that a non-existing user raises NotFoundError.
        with self.assertRaises(NotFoundError):
            self.service.create_reservation(
                999999,
                self.equipment_id,
                start_time,
                end_time,
                "Research project"
            )

    def test_create_reservation_empty_purpose(self):
        """Test reservation creation with an empty purpose."""

        # Generate valid reservation times.
        start_time, end_time = self.get_future_times()

        # Check that an empty purpose raises ValidationError.
        with self.assertRaises(ValidationError):
            self.service.create_reservation(
                self.researcher_id,
                self.equipment_id,
                start_time,
                end_time,
                "   "
            )

    def test_create_reservation_invalid_datetime_format(self):
        """Test reservation creation with an invalid datetime format."""

        # Check that an invalid start time raises ValidationError.
        with self.assertRaises(ValidationError):
            self.service.create_reservation(
                self.researcher_id,
                self.equipment_id,
                "invalid-date",
                "invalid-date",
                "Research project"
            )

    def test_create_reservation_start_time_in_past(self):
        """Test that reservations cannot start in the past."""

        # Generate a past start time.
        start_dt = datetime.now() - timedelta(days=1)
        end_dt = start_dt + timedelta(hours=2)

        # Convert times to strings.
        start_time = start_dt.strftime(DATETIME_FORMAT)
        end_time = end_dt.strftime(DATETIME_FORMAT)

        # Check that a past start time raises ValidationError.
        with self.assertRaises(ValidationError):
            self.service.create_reservation(
                self.researcher_id,
                self.equipment_id,
                start_time,
                end_time,
                "Research project"
            )

    def test_create_reservation_end_before_start(self):
        """Test that the end time must be after the start time."""

        # Generate future times.
        start_dt = datetime.now() + timedelta(days=1)
        end_dt = start_dt - timedelta(hours=1)

        # Convert times to strings.
        start_time = start_dt.strftime(DATETIME_FORMAT)
        end_time = end_dt.strftime(DATETIME_FORMAT)

        # Check that an invalid time range raises ValidationError.
        with self.assertRaises(ValidationError):
            self.service.create_reservation(
                self.researcher_id,
                self.equipment_id,
                start_time,
                end_time,
                "Research project"
            )

    def test_create_reservation_exceeds_maximum_duration(self):
        """Test that reservation duration cannot exceed the allowed limit."""

        # Generate a future start time.
        start_dt = datetime.now() + timedelta(days=1)

        # Generate an end time exceeding the maximum duration.
        end_dt = start_dt + timedelta(
            days=MAX_RESERVATION_DAYS,
            hours=1
        )

        # Convert times to strings.
        start_time = start_dt.strftime(DATETIME_FORMAT)
        end_time = end_dt.strftime(DATETIME_FORMAT)

        # Check that an excessive duration raises ValidationError.
        with self.assertRaises(ValidationError):
            self.service.create_reservation(
                self.researcher_id,
                self.equipment_id,
                start_time,
                end_time,
                "Research project"
            )

    def test_create_reservation_non_existing_equipment(self):
        """Test reservation creation with non-existing equipment."""

        # Generate valid reservation times.
        start_time, end_time = self.get_future_times()

        # Check that missing equipment raises NotFoundError.
        with self.assertRaises(NotFoundError):
            self.service.create_reservation(
                self.researcher_id,
                999999,
                start_time,
                end_time,
                "Research project"
            )

    def test_create_reservation_unavailable_equipment(self):
        """Test reservation creation when equipment is unavailable."""

        # Change equipment status to unavailable.
        self.service.equipment_repository.update_status(
            self.equipment_id,
            "Retired"
        )

        # Generate valid reservation times.
        start_time, end_time = self.get_future_times()

        # Check that unavailable equipment raises ValidationError.
        with self.assertRaises(ValidationError):
            self.service.create_reservation(
                self.researcher_id,
                self.equipment_id,
                start_time,
                end_time,
                "Research project"
            )

    def test_create_reservation_conflict(self):
        """Test that overlapping reservations are rejected."""

        # Create the first reservation.
        first_reservation = self.create_test_reservation()

        # Retrieve its reservation times.
        first_data = (
            self.service.reservation_repository.get_reservation(
                first_reservation.reservation_id
            )
        )

        # Check that an overlapping reservation raises ConflictError.
        with self.assertRaises(ConflictError):
            self.service.create_reservation(
                self.other_researcher_id,
                self.equipment_id,
                first_data["start_time"],
                first_data["end_time"],
                "Another research project"
            )

    # --------------------------------------------------
    # Reservation Status Tests
    # --------------------------------------------------

    def test_admin_approve_reservation(self):
        """Test that an admin can approve a pending reservation."""

        # Create a pending reservation.
        reservation = self.create_test_reservation()

        # Approve the reservation.
        updated = self.service._change_status(
            reservation.reservation_id,
            "Approved",
            self.admin_id
        )

        # Check the updated reservation.
        self.assertEqual(updated.status, "Approved")

        # Check the history record.
        history = (
            self.service.history_repository.get_history_for_reservation(
                reservation.reservation_id
            )
        )

        self.assertEqual(len(history), 2)
        self.assertEqual(history[1]["old_status"], "Pending")
        self.assertEqual(history[1]["new_status"], "Approved")

    def test_admin_reject_reservation(self):
        """Test that an admin can reject a reservation with a reason."""

        # Create a pending reservation.
        reservation = self.create_test_reservation()

        # Reject the reservation.
        updated = self.service._change_status(
            reservation.reservation_id,
            "Rejected",
            self.admin_id,
            reason="Equipment is not suitable."
        )

        # Check the updated status.
        self.assertEqual(updated.status, "Rejected")

        # Check the rejection reason.
        self.assertEqual(
            updated.rejection_reason,
            "Equipment is not suitable."
        )

    def test_reject_reservation_without_reason(self):
        """Test that rejection requires a reason."""

        # Create a pending reservation.
        reservation = self.create_test_reservation()

        # Check that rejection without a reason raises ValidationError.
        with self.assertRaises(ValidationError):
            self.service._change_status(
                reservation.reservation_id,
                "Rejected",
                self.admin_id
            )

    def test_researcher_cancel_own_reservation(self):
        """Test that a researcher can cancel their own reservation."""

        # Create a reservation.
        reservation = self.create_test_reservation()

        # Cancel the reservation.
        updated = self.service._change_status(
            reservation.reservation_id,
            "Cancelled",
            self.researcher_id
        )

        # Check the updated status.
        self.assertEqual(updated.status, "Cancelled")

    def test_researcher_cannot_cancel_other_reservation(self):
        """Test that a researcher cannot cancel another user's reservation."""

        # Create a reservation for the first researcher.
        reservation = self.create_test_reservation(
            self.researcher_id
        )

        # Check that another researcher cannot cancel it.
        with self.assertRaises(PermissionError):
            self.service._change_status(
                reservation.reservation_id,
                "Cancelled",
                self.other_researcher_id
            )

    def test_researcher_cannot_approve_reservation(self):
        """Test that researchers cannot approve reservations."""

        # Create a pending reservation.
        reservation = self.create_test_reservation()

        # Check that a researcher cannot approve it.
        with self.assertRaises(PermissionError):
            self.service._change_status(
                reservation.reservation_id,
                "Approved",
                self.researcher_id
            )

    def test_change_status_non_existing_user(self):
        """Test status change with a non-existing user."""

        # Create a pending reservation.
        reservation = self.create_test_reservation()

        # Check that a missing user raises NotFoundError.
        with self.assertRaises(NotFoundError):
            self.service._change_status(
                reservation.reservation_id,
                "Approved",
                999999
            )

    def test_invalid_status_transition(self):
        """Test that invalid reservation status transitions are rejected."""

        # Create a pending reservation.
        reservation = self.create_test_reservation()

        # Check that Pending cannot transition directly to Completed.
        with self.assertRaises(ValidationError):
            self.service._change_status(
                reservation.reservation_id,
                "Completed",
                self.admin_id
            )

    def test_completed_reservation_cannot_be_cancelled(self):
        """Test that completed reservations cannot be cancelled."""

        # Create a pending reservation.
        reservation = self.create_test_reservation()

        # Approve the reservation.
        self.service._change_status(
            reservation.reservation_id,
            "Approved",
            self.admin_id
        )

        # Complete the reservation.
        self.service._change_status(
            reservation.reservation_id,
            "Completed",
            self.admin_id
        )

        # Check that a completed reservation cannot be cancelled.
        with self.assertRaises(ValidationError):
            self.service._change_status(
                reservation.reservation_id,
                "Cancelled",
                self.admin_id
            )

    def test_change_status_non_existing_reservation(self):
        """Test status change for a non-existing reservation."""

        # Check that a missing reservation raises NotFoundError.
        with self.assertRaises(NotFoundError):
            self.service._change_status(
                999999,
                "Approved",
                self.admin_id
            )

    # --------------------------------------------------
    # Additional Reservation Status Tests
    # --------------------------------------------------

    def test_admin_cancel_reservation(self):
        """Test that an admin can cancel a pending reservation."""

        # Create a pending reservation.
        reservation = self.create_test_reservation()

        # Cancel the reservation as admin.
        updated = self.service._change_status(
            reservation.reservation_id,
            "Cancelled",
            self.admin_id
        )

        # Check the updated status.
        self.assertEqual(updated.status, "Cancelled")

    def test_admin_complete_reservation(self):
        """Test that an admin can complete an approved reservation."""

        # Create a pending reservation.
        reservation = self.create_test_reservation()

        # Approve the reservation.
        self.service._change_status(
            reservation.reservation_id,
            "Approved",
            self.admin_id
        )

        # Complete the reservation.
        updated = self.service._change_status(
            reservation.reservation_id,
            "Completed",
            self.admin_id
        )

        # Check the updated status.
        self.assertEqual(updated.status, "Completed")

    def test_researcher_cannot_reject_reservation(self):
        """Test that a researcher cannot reject a reservation."""

        # Create a pending reservation.
        reservation = self.create_test_reservation()

        # Check that a researcher cannot reject it.
        with self.assertRaises(PermissionError):
            self.service._change_status(
                reservation.reservation_id,
                "Rejected",
                self.researcher_id,
                reason="Test rejection"
            )

    def test_researcher_cancel_approved_reservation(self):
        """Test that a researcher can cancel their own approved reservation."""

        # Create a reservation.
        reservation = self.create_test_reservation()

        # Approve the reservation.
        self.service._change_status(
            reservation.reservation_id,
            "Approved",
            self.admin_id
        )

        # Cancel the reservation as its owner.
        updated = self.service._change_status(
            reservation.reservation_id,
            "Cancelled",
            self.researcher_id
        )

        # Check the updated status.
        self.assertEqual(updated.status, "Cancelled")

    # --------------------------------------------------
    # Reservation Conflict Tests
    # --------------------------------------------------

    def test_cancelled_reservation_does_not_create_conflict(self):
        """Test that cancelled reservations do not block new reservations."""

        # Create the first reservation.
        reservation = self.create_test_reservation()

        # Retrieve its reservation times.
        saved_data = (
            self.service.reservation_repository.get_reservation(
                reservation.reservation_id
            )
        )

        # Cancel the first reservation.
        self.service._change_status(
            reservation.reservation_id,
            "Cancelled",
            self.admin_id
        )

        # Create another reservation during the same period.
        new_reservation = self.service.create_reservation(
            self.other_researcher_id,
            self.equipment_id,
            saved_data["start_time"],
            saved_data["end_time"],
            "Another research project"
        )

        # Make sure the new reservation was created.
        self.assertIsInstance(new_reservation, Reservation)
        self.assertEqual(new_reservation.status, "Pending")

    def test_rejected_reservation_does_not_create_conflict(self):
        """Test that rejected reservations do not block new reservations."""

        # Create the first reservation.
        reservation = self.create_test_reservation()

        # Retrieve its reservation times.
        saved_data = (
            self.service.reservation_repository.get_reservation(
                reservation.reservation_id
            )
        )

        # Reject the first reservation.
        self.service._change_status(
            reservation.reservation_id,
            "Rejected",
            self.admin_id,
            reason="Equipment is not suitable."
        )

        # Create another reservation during the same period.
        new_reservation = self.service.create_reservation(
            self.other_researcher_id,
            self.equipment_id,
            saved_data["start_time"],
            saved_data["end_time"],
            "Another research project"
        )

        # Make sure the new reservation was created.
        self.assertIsInstance(new_reservation, Reservation)
        self.assertEqual(new_reservation.status, "Pending")
    def test_admin_create_reservation(self):
        """Test that an admin can create a reservation."""

        start_time, end_time = self.get_future_times()

        reservation = self.service.create_reservation(
            self.admin_id,
            self.equipment_id,
            start_time,
            end_time,
            "Admin research project"
        )

        self.assertIsInstance(reservation, Reservation)
        self.assertEqual(reservation.user_id, self.admin_id)
        self.assertEqual(reservation.status, "Pending")
    def test_create_reservation_invalid_purpose_type(self):
        """Test that purpose must be a string."""

        start_time, end_time = self.get_future_times()

        with self.assertRaises(ValidationError):
            self.service.create_reservation(
            self.researcher_id,
            self.equipment_id,
            start_time,
            end_time,
            123
        )        
    def test_researcher_cannot_complete_reservation(self):
        """Test that a researcher cannot complete a reservation."""

        reservation = self.create_test_reservation()

        # Admin approves the reservation first.
        self.service._change_status(
            reservation.reservation_id,
            "Approved",
            self.admin_id
        )

            # Researcher cannot complete the reservation.
        with self.assertRaises(PermissionError):
            self.service._change_status(
            reservation.reservation_id,
            "Completed",
            self.researcher_id
        )        

if __name__ == "__main__":
    unittest.main()
