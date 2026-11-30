
import unittest
import sqlite3
from logic.models.history import ReservationHistory


class TestReservationHistory(unittest.TestCase):

    def setUp(self):
        """Set up sample reservation history data."""

        self.history_data = {
            "history_id": 1,
            "reservation_id": 10,
            "old_status": "Pending",
            "new_status": "Approved",
            "changed_by": 5,
            "changed_at": "2026-11-30 12:00:00",
            "notes": "Reservation approved."
        }

    def test_create_history(self):
        """Test creating a reservation history object."""

        history = ReservationHistory(**self.history_data)

        self.assertEqual(history.history_id, 1)
        self.assertEqual(history.reservation_id, 10)
        self.assertEqual(history.old_status, "Pending")
        self.assertEqual(history.new_status, "Approved")
        self.assertEqual(history.changed_by, 5)
        self.assertEqual(history.changed_at, "2026-11-30 12:00:00")
        self.assertEqual(history.notes, "Reservation approved.")

    def test_create_history_default_values(self):
        """Test default values for optional attributes."""

        history = ReservationHistory(
            1, 10, "Pending", "Approved", 5
        )

        self.assertIsNone(history.changed_at)
        self.assertIsNone(history.notes)

    def test_from_dict(self):
        """Test converting a dictionary into a history object."""

        history = ReservationHistory.from_dict(self.history_data)

        self.assertIsInstance(history, ReservationHistory)
        self.assertEqual(history.history_id, 1)
        self.assertEqual(history.new_status, "Approved")

    def test_to_dict(self):
        """Test converting a history object into a dictionary."""

        history = ReservationHistory(**self.history_data)

        result = history.to_dict()

        self.assertEqual(result, self.history_data)


    def test_from_dict_database_row(self):
        """Test creating a history object from a SQLite Row."""

        connection = sqlite3.connect(":memory:")
        connection.row_factory = sqlite3.Row

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE history (
                history_id INTEGER,
                reservation_id INTEGER,
                old_status TEXT,
                new_status TEXT,
                changed_by INTEGER,
                changed_at TEXT,
                notes TEXT
            )
        """)

        cursor.execute("""
            INSERT INTO history VALUES (?, ?, ?, ?, ?, ?, ?)
        """, tuple(self.history_data.values()))

        row = cursor.execute(
            "SELECT * FROM history"
        ).fetchone()

        history = ReservationHistory.from_dict(row)

        self.assertIsInstance(history, ReservationHistory)
        self.assertEqual(history.history_id, 1)
        self.assertEqual(history.new_status, "Approved")

        connection.close()

if __name__ == "__main__":
    unittest.main()
