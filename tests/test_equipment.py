
import os
import tempfile
import unittest

from data.database import Database
from logic.services.equipment_service import EquipmentService
from logic.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError,
    DataAccessError
)


class TestEquipment(unittest.TestCase):

    def setUp(self):
        """Create a fresh temporary database for each test."""

        self.tmp = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".db"
        )
        self.tmp.close()

        database = Database(db_path=self.tmp.name)
        database.init_schema()
        database.close()

        self.service = EquipmentService(db_path=self.tmp.name)

        self.category = self.service.create_category(
            name="Computers",
            description="Computer equipment"
        )

        self.category_id = self.category.category_id

    def tearDown(self):
        """Close the database and remove the temporary file."""

        self.service.database.close()
        os.remove(self.tmp.name)

    def create_sample_equipment(self):
        """Create a sample equipment item for testing."""

        data = {
            "name": "Dell Laptop",
            "category_id": self.category_id,
            "serial_number": "DELL-001",
            "location": "Lab A",
            "description": "Test laptop"
        }

        return self.service.create_equipment(data)

    def test_create_equipment(self):
        """Test successfully creating equipment."""

        data = {
            "name": "Dell Laptop",
            "category_id": self.category_id,
            "serial_number": "DELL-001",
            "location": "Lab A",
            "description": "Test laptop"
        }

        equipment = self.service.create_equipment(data)

        self.assertEqual(equipment.name, "Dell Laptop")
        self.assertEqual(equipment.status, "Available")

    def test_create_equipment_with_empty_name(self):
        """Test creating equipment with an empty name."""

        data = {
            "name": "   ",
            "category_id": self.category_id,
            "serial_number": "DELL-001",
            "location": "Lab A",
            "description": "Test laptop"
        }

        with self.assertRaises(ValidationError):
            self.service.create_equipment(data)

    def test_create_equipment_with_invalid_category(self):
        """Test creating equipment with a nonexistent category."""

        data = {
            "name": "Dell Laptop",
            "category_id": 9999,
            "serial_number": "DELL-001",
            "location": "Lab A",
            "description": "Test laptop"
        }

        with self.assertRaises(NotFoundError):
            self.service.create_equipment(data)

    def test_create_equipment_with_duplicate_serial(self):
        """Test creating equipment with a duplicate serial number."""

        self.create_sample_equipment()

        data = {
            "name": "HP Laptop",
            "category_id": self.category_id,
            "serial_number": "DELL-001",
            "location": "Lab B",
            "description": "Another laptop"
        }

        with self.assertRaises(DataAccessError):
            self.service.create_equipment(data)

    def test_get_equipment(self):
        """Test retrieving an existing equipment item."""

        created = self.create_sample_equipment()

        equipment = self.service.get_equipment(
            created.equipment_id
        )

        self.assertEqual(equipment.name, "Dell Laptop")

    def test_get_equipment_not_found(self):
        """Test retrieving equipment that does not exist."""

        with self.assertRaises(NotFoundError):
            self.service.get_equipment(9999)

    def test_get_all_equipment(self):
        """Test retrieving all equipment items."""

        self.create_sample_equipment()

        equipment_list = self.service.get_all_equipment()

        self.assertEqual(len(equipment_list), 1)
        self.assertEqual(equipment_list[0].name, "Dell Laptop")

    def test_update_equipment(self):
        """Test successfully updating equipment."""

        equipment = self.create_sample_equipment()

        updated_data = {
            "name": "Updated Dell Laptop",
            "category_id": self.category_id,
            "serial_number": "DELL-002",
            "location": "Lab B",
            "description": "Updated description"
        }

        updated = self.service.update_equipment(
            equipment.equipment_id,
            updated_data
        )

        self.assertEqual(updated.name, "Updated Dell Laptop")
        self.assertEqual(updated.serial_number, "DELL-002")
        self.assertEqual(updated.location, "Lab B")

    def test_update_equipment_not_found(self):
        """Test updating equipment that does not exist."""

        updated_data = {
            "name": "Updated Laptop",
            "category_id": self.category_id,
            "serial_number": "DELL-002",
            "location": "Lab B",
            "description": "Updated description"
        }

        with self.assertRaises(NotFoundError):
            self.service.update_equipment(9999, updated_data)

    def test_retire_equipment(self):
        """Test retiring equipment without deleting it."""

        equipment = self.create_sample_equipment()

        retired = self.service.retire_equipment(
            equipment.equipment_id
        )

        self.assertEqual(retired.status, "Retired")

        retrieved = self.service.get_equipment(
            equipment.equipment_id
        )

        self.assertEqual(retrieved.status, "Retired")

    def test_retire_equipment_already_retired(self):
        """Test retiring an already retired equipment item."""

        equipment = self.create_sample_equipment()

        self.service.retire_equipment(equipment.equipment_id)

        with self.assertRaises(ValidationError):
            self.service.retire_equipment(equipment.equipment_id)

    def test_update_retired_equipment(self):
        """Test that retired equipment cannot be updated."""

        equipment = self.create_sample_equipment()

        self.service.retire_equipment(equipment.equipment_id)

        updated_data = {
            "name": "Updated Laptop",
            "category_id": self.category_id,
            "serial_number": "DELL-002",
            "location": "Lab B",
            "description": "Updated description"
        }

        with self.assertRaises(ValidationError):
            self.service.update_equipment(
                equipment.equipment_id,
                updated_data
            )

    def test_search_equipment_by_name(self):
        """Test searching equipment by its name."""

        self.create_sample_equipment()

        results = self.service.search_equipment("Dell")

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "Dell Laptop")

    def test_search_equipment_by_category(self):
        """Test searching equipment by its category."""

        self.create_sample_equipment()

        results = self.service.search_equipment("Computers")

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "Dell Laptop")

    def test_search_equipment_with_no_results(self):
        """Test searching with a keyword that does not exist."""

        self.create_sample_equipment()

        results = self.service.search_equipment("Printer")

        self.assertEqual(results, [])

    def test_search_equipment_with_empty_keyword(self):
        """Test that an empty keyword returns all equipment."""

        self.create_sample_equipment()

        results = self.service.search_equipment("   ")

        self.assertEqual(len(results), 1)

    def test_create_category(self):
        """Test successfully creating a category."""

        category = self.service.create_category(
            name="Printers",
            description="Printing devices"
        )

        self.assertEqual(category.name, "Printers")

    def test_create_category_with_empty_name(self):
        """Test creating a category with an empty name."""

        with self.assertRaises(ValidationError):
            self.service.create_category("   ")

    def test_create_duplicate_category(self):
        """Test that duplicate category names are rejected."""

        with self.assertRaises(ConflictError):
            self.service.create_category("Computers")

    def test_update_category(self):
        """Test successfully updating a category."""

        updated = self.service.update_category(
            self.category_id,
            name="Laptops",
            description="Laptop devices"
        )

        self.assertEqual(updated.name, "Laptops")
        self.assertEqual(updated.description, "Laptop devices")

    def test_update_category_not_found(self):
        """Test updating a category that does not exist."""

        with self.assertRaises(NotFoundError):
            self.service.update_category(
                9999,
                name="Laptops"
            )

    def test_get_all_categories(self):
        """Test retrieving all categories."""

        self.service.create_category("Printers")

        categories = self.service.get_all_categories()

        self.assertEqual(len(categories), 2)


if __name__ == "__main__":
    unittest.main()
