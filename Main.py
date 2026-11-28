
from data.database import Database
from data.repositories.equipment_repository import EquipmentRepository
from logic.exceptions import DataAccessError

database = Database()
database.init_schema()

equipment_repo = EquipmentRepository(database)

try:
    # Get an existing category
    categories = database.db.execute(
        "SELECT category_id FROM Categories LIMIT 1"
    ).fetchone()

    if categories is None:
        raise Exception("No categories found.")

    category_id = categories["category_id"]

    print("\n========== 1. ADD EQUIPMENT ==========")

    serial_1 = "FINAL-TEST-001"
    serial_2 = "FINAL-TEST-002"

    equipment_id_1 = equipment_repo.add_equipment(
        category_id,
        "Final Test Microscope",
        serial_1,
        "Lab A",
        "Testing equipment",
        "Available"
    )

    equipment_id_2 = equipment_repo.add_equipment(
        category_id,
        "Final Test Balance",
        serial_2,
        "Lab B",
        "Testing equipment",
        "Available"
    )

    print("Add equipment:", equipment_id_1)
    print("Add second equipment:", equipment_id_2)

    # Duplicate serial number
    try:
        equipment_repo.add_equipment(
            category_id,
            "Duplicate Equipment",
            serial_1,
            "Lab A",
            "Duplicate test",
            "Available"
        )
    except DataAccessError as error:
        print("Duplicate serial test:", error)

    print("\n========== 2. UPDATE EQUIPMENT ==========")

    print(
        "Update existing:",
        equipment_repo.update_equipment(
            equipment_id_1,
            "Updated Final Microscope",
            category_id,
            serial_1,
            "Lab C",
            "Updated description"
        )
    )

    print(
        "Update non-existing:",
        equipment_repo.update_equipment(
            999999,
            "Missing Equipment",
            category_id,
            "MISSING-999",
            "Lab X",
            "Not found"
        )
    )

    print("\n========== 3. GET EQUIPMENT ==========")

    print(
        "Existing equipment:",
        equipment_repo.get_equipment(equipment_id_1)
    )

    print(
        "Non-existing equipment:",
        equipment_repo.get_equipment(999999)
    )

    print("\n========== 4. GET ALL EQUIPMENT ==========")

    all_equipment = equipment_repo.get_all_equipment()

    print("Total equipment:", len(all_equipment))

    for item in all_equipment:
        print(item["equipment_id"], item["name"], item["category_name"])

    print("\n========== 5. SEARCH EQUIPMENT ==========")

    print(
        "Search by full name:",
        equipment_repo.search_equipment("Updated Final Microscope")
    )

    print(
        "Search by partial name:",
        equipment_repo.search_equipment("Final")
    )

    print(
        "Search by category:",
        equipment_repo.search_equipment(
            categories["category_id"] and
            database.db.execute(
                "SELECT name FROM Categories WHERE category_id = ?",
                (category_id,)
            ).fetchone()["name"]
        )
    )

    print(
        "Search non-existing:",
        equipment_repo.search_equipment("NoSuchEquipment")
    )

    print("\n========== 6. UPDATE STATUS ==========")

    print(
        "Update existing status:",
        equipment_repo.update_status(
            equipment_id_1,
            "Under Maintenance"
        )
    )

    print(
        "Update non-existing status:",
        equipment_repo.update_status(999999, "Available")
    )

    try:
        equipment_repo.update_status(equipment_id_1, "Broken")
    except DataAccessError as error:
        print("Invalid status test:", error)

    print(
        "Status after invalid update:",
        equipment_repo.get_equipment(equipment_id_1)["status"]
    )

    print("\n========== 7. HAS RELATED RECORDS ==========")

    print(
        "Equipment with related records:",
        equipment_repo.has_related_records(equipment_id_1)
    )

    print(
        "Equipment without related records:",
        equipment_repo.has_related_records(equipment_id_2)
    )

    print(
        "Non-existing equipment:",
        equipment_repo.has_related_records(999999)
    )

    print("\n========== TEST COMPLETED ==========")

finally:
    database.close()
