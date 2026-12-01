from data.database import Database
from data.repositories.equipment_repository import EquipmentRepository
from data.repositories.category_repository import CategoryRepository
from logic.models.equipment import Equipment
from logic.models.category import Category

from logic.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError
)

from logic.validators import validate_required

class EquipmentService:
    """Handle equipment and category business rules."""

    def __init__(self, db_path=None):
        """Initialize the database and required repositories."""

        self.database = Database(db_path=db_path)

        self.equipment_repository = EquipmentRepository(
            self.database
        )

        self.category_repository = CategoryRepository(
            self.database
        )
    def create_equipment(self, data):
        """Create a new equipment after validating its data."""
        name = validate_required(data.get("name"), "name")
        category_id = data.get("category_id")
        category = self.category_repository.get_category(category_id)
        if category is None:
            raise NotFoundError("Category not found.")
        serial_number = data.get("serial_number")
        location = data.get("location")
        description = data.get("description")
        equipment_id = self.equipment_repository.add_equipment(
            name=name,
            category_id=category_id,
            serial_number=serial_number,
            location=location,
            description=description,
            status="Available"
        )
        equipment_data = self.equipment_repository.get_equipment(equipment_id)
        return Equipment.from_dict(equipment_data)
    def get_equipment(self, equipment_id):
        """Retrieve an equipment item by its ID."""
        equipment_data = self.equipment_repository.get_equipment(
            equipment_id
        )
        if equipment_data is None:
            raise NotFoundError("Equipment not found.")
        
        return Equipment.from_dict(equipment_data)
    def get_all_equipment(self):
        """Retrieve all equipment items."""
        equipment_list = self.equipment_repository.get_all_equipment()
        return [
            Equipment.from_dict(equipment)
            for equipment in equipment_list
        ]
    
    def update_equipment(self, equipment_id, data):
        """Update an existing equipment item after validation."""

        equipment = self.get_equipment(equipment_id)

        if equipment.is_retired():
            raise ValidationError("Retired equipment cannot be updated.")

        name = validate_required(data.get("name"), "name")

        category_id = data.get("category_id")
        category = self.category_repository.get_category(category_id)

        if category is None:
            raise NotFoundError("Category not found.")

        serial_number = data.get("serial_number")
        location = data.get("location")
        description = data.get("description")

        self.equipment_repository.update_equipment(
            equipment_id=equipment_id,
            name=name,
            category_id=category_id,
            serial_number=serial_number,
            location=location,
            description=description
        )

        return self.get_equipment(equipment_id)
    
    def retire_equipment(self, equipment_id):
        """Retire an equipment item without deleting it."""

        equipment = self.get_equipment(equipment_id)

        if equipment.is_retired():
            raise ValidationError("Equipment is already retired.")

        self.equipment_repository.update_status(
            equipment_id,
            "Retired"
        )

        return self.get_equipment(equipment_id)

    def search_equipment(self, keyword):
        """Search equipment by its name or category."""

        keyword = keyword.strip()

        if not keyword:
            return self.get_all_equipment()

        equipment_list = self.equipment_repository.search_equipment(keyword)

        return [
            Equipment.from_dict(equipment)
            for equipment in equipment_list
        ]
    
    def create_category(self, name, description=None):
        """Create a new category after validating its name."""
        name = validate_required(name, "name")
        existing_category = self.category_repository.get_by_name(name)
        if existing_category is not None:
            raise ConflictError("Category name already exists.")
        category_id = self.category_repository.add_category(
            name=name,
            description=description
        )
        category_data = self.category_repository.get_category(category_id)
        return Category.from_dict(category_data)

    def update_category(self, category_id, name, description=None):
        """Update an existing category after validating its data."""
        category = self.category_repository.get_category(category_id)
        if category is None:
            raise NotFoundError("Category not found.")
        name = validate_required(name, "name")
        existing_category = self.category_repository.get_by_name(name)

        if (
            existing_category is not None
            and existing_category["category_id"] != category_id
        ):
            raise ConflictError("Category name already exists.")

        self.category_repository.update_category(
            category_id=category_id,
            name=name,
            description=description
        )

        updated_category = self.category_repository.get_category(category_id)

        return Category.from_dict(updated_category)

    def get_all_categories(self):
        """Retrieve all categories."""
        categories = self.category_repository.get_all_categories()
        return [
            Category.from_dict(category)
            for category in categories
        ]
    
    