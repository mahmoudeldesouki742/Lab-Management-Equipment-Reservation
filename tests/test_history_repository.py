
import unittest
import tempfile
import os

from datetime import datetime, timedelta

from logic.services.reservation_service import ReservationService
from logic.models.reservation import Reservation
from Config import DATETIME_FORMAT
from logic.exceptions import DataAccessError


class TestHistoryRepository(unittest.TestCase):

    def setUp(self):
        """Create a temporary database and prepare test data."""

        # Create a temporary database.
        self.temp_dir = tempfile.TemporaryDirectory()

        db_path = os.path.join(
            self.temp_dir.name,
            "test_history.db"
        )

        # Initialize the reservation service.
        self.service = ReservationService(db_path=db_path)

        # Create database tables.
        self.service.database.init_schema()

        # Create an admin user.
        self.admin_id = self.service.user_repository.add_user(
            "admin_history",
            "admin_hash",
            "History Admin",
            "Admin"
        )

        # Create a researcher.
        self.researcher_id = self.service.user_repository.add_user(
            "researcher_history",
            "researcher_hash",
            "History Researcher",
            "Researcher"
        )

        # Create a category.
        from data.repositories.category_repository import CategoryRepository

        self.category_repository = CategoryRepository(
            self.service.database
        )

        self.category_id = self.category_repository.add_category(
            "History Category",
            "Category for history tests"
        )

        # Create equipment.
        self.equipment_id = (
            self.service.equipment_repository.add_equipment(
                "History Equipment",
                self.category_id,
                "HIST-001",
                "History Lab",
                "Equipment for history tests",
                "Available"
            )
        )

        # Create a reservation.
        start_dt = datetime.now() + timedelta(days=2)
        end_dt = start_dt + timedelta(hours=2)

        self.reservation = self.service.create_reservation(
            self.researcher_id,
            self.equipment_id,
            start_dt.strftime(DATETIME_FORMAT),
            end_dt.strftime(DATETIME_FORMAT),
            "History test reservation"
        )

        # Initialize the history repository.
        self.repository = self.service.history_repository

    def tearDown(self):
        """Close the database and clean up temporary files."""

        self.service.database.close()
        self.temp_dir.cleanup()

    def test_add_history_record(self):
        """Test successfully adding a history record."""

        history_id = self.repository.add_history_record(
            self.reservation.reservation_id,
            "Pending",
            "Approved",
            self.admin_id
        )

        self.assertIsInstance(history_id, int)
        self.assertGreater(history_id, 0)

    def test_add_history_record_with_notes(self):
        """Test adding a history record with notes."""

        history_id = self.repository.add_history_record(
            self.reservation.reservation_id,
            "Pending",
            "Rejected",
            self.admin_id,
            "Equipment is unavailable."
        )

        history = self.repository.get_history_for_reservation(
            self.reservation.reservation_id
        )

        saved_record = next(
            item for item in history
            if item["history_id"] == history_id
        )

        self.assertEqual(
            saved_record["notes"],
            "Equipment is unavailable."
        )

    def test_add_history_record_with_connection(self):
        """Test adding a history record using an external connection."""

        connection = self.service.database.db

        history_id = self.repository.add_history_record(
            self.reservation.reservation_id,
            "Pending",
            "Approved",
            self.admin_id,
            "External transaction",
            conn=connection
        )

        # The repository should not commit an external transaction.
        self.assertTrue(connection.in_transaction)

        # Roll back the transaction.
        connection.rollback()

        history = self.repository.get_history_for_reservation(
            self.reservation.reservation_id
        )

        self.assertNotIn(
            history_id,
            [item["history_id"] for item in history]
        )

    def test_get_history_for_reservation(self):
        """Test retrieving history records for a reservation."""

        history = self.repository.get_history_for_reservation(
            self.reservation.reservation_id
        )

        self.assertIsInstance(history, list)

        # A new reservation should have an initial history record.
        self.assertGreaterEqual(len(history), 1)

        self.assertEqual(
            history[0]["new_status"],
            "Pending"
        )

    def test_get_history_empty_result(self):
        """Test retrieving history for a reservation without records."""

        history = self.repository.get_history_for_reservation(
            999999
        )

        self.assertEqual(history, [])


    def test_get_history_order(self):
        """Test that history records are returned in chronological order."""

        first_id = self.repository.add_history_record(
            self.reservation.reservation_id,
            "Pending",
            "Approved",
            self.admin_id
        )

        second_id = self.repository.add_history_record(
            self.reservation.reservation_id,
            "Approved",
            "Completed",
            self.admin_id
        )

        # Assign fixed timestamps to ensure deterministic ordering.
        connection = self.service.database.db

        connection.execute(
            """
            UPDATE Reservation_History
            SET changed_at = CASE
                WHEN history_id = ? THEN '2026-11-29 10:00:00'
                WHEN history_id = ? THEN '2026-11-29 11:00:00'
            END
            WHERE history_id IN (?, ?)
            """,
            (first_id, second_id, first_id, second_id)
        )

        connection.commit()

        history = self.repository.get_history_for_reservation(
            self.reservation.reservation_id
        )

        history_ids = [
            item["history_id"] for item in history
        ]

        self.assertLess(
            history_ids.index(first_id),
            history_ids.index(second_id)
        )


    def test_add_history_invalid_reservation(self):
        """Test adding history for a non-existing reservation."""

        with self.assertRaises(DataAccessError):
            self.repository.add_history_record(
                999999,
                "Pending",
                "Approved",
                self.admin_id
            )


if __name__ == "__main__":
    unittest.main()
