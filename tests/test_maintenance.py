
import os
import tempfile
import unittest

from logic.services.maintenance_service import MaintenanceService
from logic.models.maintenance import Maintenance

from data.repositories.category_repository import CategoryRepository

from logic.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError
)


class TestMaintenanceService(unittest.TestCase):
    """Test maintenance creation, completion, and retrieval."""

    def setUp(self):
        """Create a temporary database and prepare test data."""

        # Create a temporary directory.
        self.temp_dir = tempfile.TemporaryDirectory()

        # Define the temporary database path.
        db_path = os.path.join(
            self.temp_dir.name,
            "test_maintenance.db"
        )

        # Initialize the maintenance service.
        self.service = MaintenanceService(db_path=db_path)

        # Create the database tables.
        self.service.database.init_schema()

        # Create a category.
        self.category_repository = CategoryRepository(
            self.service.database
        )

        self.category_id = self.category_repository.add_category(
            "Test Category",
            "Category for maintenance tests"
        )

        # Create a researcher user.
        self.user_id = self.service.user_repository.add_user(
            "researcher_test",
            "researcher_hash",
            "Test Researcher",
            "Researcher"
        )

        # Create available equipment.
        self.equipment_id = (
            self.service.equipment_repository.add_equipment(
                "Test Equipment",
                self.category_id,
                "TEST-M-001",
                "Test Lab",
                "Equipment for maintenance tests",
                "Available"
            )
        )

    def tearDown(self):
        """Close the database and remove temporary files."""

        self.service.database.close()
        self.temp_dir.cleanup()

    def create_test_maintenance(self):
        """Create a maintenance record using valid test data."""

        return self.service.create_maintenance({
            "equipment_id": self.equipment_id,
            "reported_by": self.user_id,
            "description": "Equipment needs repair."
        })

    # --------------------------------------------------
    # Maintenance Creation Tests
    # --------------------------------------------------

    def test_create_maintenance_success(self):
        """Test successful creation of a maintenance request."""

        maintenance = self.create_test_maintenance()

        # Check the returned object.
        self.assertIsInstance(maintenance, Maintenance)

        # Check maintenance information.
        self.assertEqual(maintenance.equipment_id, self.equipment_id)
        self.assertEqual(maintenance.reported_by, self.user_id)
        self.assertEqual(maintenance.status, "Open")

        # Check that the equipment status changed.
        equipment = self.service.equipment_repository.get_equipment(
            self.equipment_id
        )

        self.assertEqual(equipment["status"], "Under Maintenance")

        # Check that the record was saved.
        saved_record = (
            self.service.maintenance_repository.get_maintenance(
                maintenance.maintenance_id
            )
        )

        self.assertIsNotNone(saved_record)

    def test_create_maintenance_empty_description(self):
        """Test that an empty description is rejected."""

        with self.assertRaises(ValidationError):
            self.service.create_maintenance({
                "equipment_id": self.equipment_id,
                "reported_by": self.user_id,
                "description": "   "
            })

    def test_create_maintenance_non_existing_equipment(self):
        """Test maintenance creation with missing equipment."""

        with self.assertRaises(NotFoundError):
            self.service.create_maintenance({
                "equipment_id": 999999,
                "reported_by": self.user_id,
                "description": "Equipment needs repair."
            })

    def test_create_maintenance_non_existing_user(self):
        """Test maintenance creation with missing reporting user."""

        with self.assertRaises(NotFoundError):
            self.service.create_maintenance({
                "equipment_id": self.equipment_id,
                "reported_by": 999999,
                "description": "Equipment needs repair."
            })

    def test_create_maintenance_retired_equipment(self):
        """Test that retired equipment cannot be maintained."""

        self.service.equipment_repository.update_status(
            self.equipment_id,
            "Retired"
        )

        with self.assertRaises(ValidationError):
            self.create_test_maintenance()

    # --------------------------------------------------
    # Maintenance Completion Tests
    # --------------------------------------------------

    def test_complete_maintenance_success(self):
        """Test successful completion of a maintenance request."""

        maintenance = self.create_test_maintenance()

        completed = self.service.complete_maintenance(
            maintenance.maintenance_id
        )

        # Check the returned object.
        self.assertIsInstance(completed, Maintenance)
        self.assertEqual(completed.status, "Completed")
        self.assertIsNotNone(completed.completed_at)

        # Check that equipment became available.
        equipment = self.service.equipment_repository.get_equipment(
            self.equipment_id
        )

        self.assertEqual(equipment["status"], "Available")

    def test_complete_non_existing_maintenance(self):
        """Test completion of a non-existing maintenance request."""

        with self.assertRaises(NotFoundError):
            self.service.complete_maintenance(999999)

    def test_complete_maintenance_twice(self):
        """Test that completed maintenance cannot be completed again."""

        maintenance = self.create_test_maintenance()

        self.service.complete_maintenance(
            maintenance.maintenance_id
        )

        with self.assertRaises(ValidationError):
            self.service.complete_maintenance(
                maintenance.maintenance_id
            )

    def test_complete_maintenance_with_another_open_record(self):
        """Test that equipment stays under maintenance if another open record exists."""

        maintenance = self.create_test_maintenance()

        # Create another open maintenance record for the same equipment.
        self.service.maintenance_repository.add_maintenance(
            self.equipment_id,
            self.user_id,
            "Another maintenance request."
        )

        # Complete the first maintenance request.
        self.service.complete_maintenance(
            maintenance.maintenance_id
        )

        # Equipment should remain under maintenance.
        equipment = self.service.equipment_repository.get_equipment(
            self.equipment_id
        )

        self.assertEqual(equipment["status"], "Under Maintenance")

    # --------------------------------------------------
    # Maintenance Retrieval Tests
    # --------------------------------------------------

    def test_get_all_maintenance(self):
        """Test retrieving all maintenance records."""

        self.create_test_maintenance()

        maintenance_list = self.service.get_all_maintenance()

        self.assertEqual(len(maintenance_list), 1)
        self.assertIsInstance(maintenance_list[0], Maintenance)


if __name__ == "__main__":
    unittest.main()
