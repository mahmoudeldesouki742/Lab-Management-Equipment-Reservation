
import os
import hmac
import hashlib
import sqlite3

from datetime import datetime, timedelta

from data.database import Database


# ==========================================
# Configuration
# ==========================================

DEFAULT_PASSWORD = "123456"
ITERATIONS = 100_000

db = None
cursor = None


# ==========================================
# Password Hashing
# Same format used by AuthService
# ==========================================

def hash_password(password):
    salt = os.urandom(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )

    return (
        f"pbkdf2${ITERATIONS}$"
        f"{salt.hex()}${digest.hex()}"
    )


# ==========================================
# Users
# ==========================================

ADMINS = [
    ("mahmoud_eldesouki", "Mahmoud EL Desouki", "Admin"),
    ("marwan", "Marwan Messllam", "Admin"),
    ("sayed", "Mahmoud Sayed", "Admin"),
    ("nader", "Mahmoud Nader", "Admin"),
    ("alsadany", "Marwan Alasdany", "Admin"),
]

RESEARCHERS = [
    ("ahmed", "Ahmed Mohamed", "Researcher"),
    ("mohamed", "Mohamed Ali", "Researcher"),
    ("omar", "Omar Hassan", "Researcher"),
    ("youssef", "Youssef Ibrahim", "Researcher"),
    ("mostafa", "Mostafa Mahmoud", "Researcher"),
    ("amr", "Amr Khaled", "Researcher"),
    ("karim", "Karim Adel", "Researcher"),
    ("hassan", "Hassan Samir", "Researcher"),
    ("mariam", "Mariam Ahmed", "Researcher"),
    ("nour", "Nour Mohamed", "Researcher"),
    ("salma", "Salma Ali", "Researcher"),
    ("sara", "Sara Hassan", "Researcher"),
    ("menna", "Menna Mahmoud", "Researcher"),
    ("aya", "Aya Ibrahim", "Researcher"),
    ("farida", "Farida Mostafa", "Researcher"),
]


# ==========================================
# Categories
# ==========================================

CATEGORIES = [
    ("Computers", "Computers and computing devices"),
    ("Electronics", "Electronic testing and development equipment"),
    ("Physics", "Physics laboratory equipment"),
    ("Chemistry", "Chemistry laboratory equipment"),
    ("Biology", "Biological research equipment"),
    ("Robotics", "Robotics and automation equipment"),
    ("Measurement", "Measurement and testing instruments"),
    ("Networking", "Networking and communication equipment"),
]


# ==========================================
# Equipment
# category name, equipment name, serial, location, description
# ==========================================

EQUIPMENT = [
    ("Computers", "Dell Precision Workstation", "LAB-PC-001", "Computer Lab", "High performance workstation"),
    ("Computers", "HP ZBook Laptop", "LAB-PC-002", "Computer Lab", "Mobile engineering workstation"),
    ("Computers", "Lenovo ThinkPad", "LAB-PC-003", "Computer Lab", "Research laptop"),
    ("Computers", "Mac Mini", "LAB-PC-004", "AI Lab", "Compact development computer"),
    ("Computers", "Dell OptiPlex", "LAB-PC-005", "Computer Lab", "Desktop computer"),

    ("Electronics", "Digital Oscilloscope", "LAB-EL-001", "Electronics Lab", "Digital signal measurement"),
    ("Electronics", "Function Generator", "LAB-EL-002", "Electronics Lab", "Signal generation equipment"),
    ("Electronics", "DC Power Supply", "LAB-EL-003", "Electronics Lab", "Adjustable DC power supply"),
    ("Electronics", "Digital Multimeter", "LAB-EL-004", "Electronics Lab", "Electrical measurement device"),
    ("Electronics", "Soldering Station", "LAB-EL-005", "Electronics Lab", "Temperature controlled soldering"),

    ("Physics", "Optical Bench", "LAB-PH-001", "Physics Lab", "Optics experiments"),
    ("Physics", "Laser Kit", "LAB-PH-002", "Physics Lab", "Laser optics experiments"),
    ("Physics", "Pendulum Apparatus", "LAB-PH-003", "Physics Lab", "Mechanical motion experiments"),
    ("Physics", "Spectrometer", "LAB-PH-004", "Physics Lab", "Light spectrum analysis"),

    ("Chemistry", "Digital Balance", "LAB-CH-001", "Chemistry Lab", "Precision digital weighing"),
    ("Chemistry", "Magnetic Stirrer", "LAB-CH-002", "Chemistry Lab", "Laboratory mixing device"),
    ("Chemistry", "pH Meter", "LAB-CH-003", "Chemistry Lab", "Digital pH measurement"),
    ("Chemistry", "Heating Mantle", "LAB-CH-004", "Chemistry Lab", "Controlled heating equipment"),

    ("Biology", "Microscope", "LAB-BI-001", "Biology Lab", "Optical microscope"),
    ("Biology", "Centrifuge", "LAB-BI-002", "Biology Lab", "Laboratory centrifuge"),
    ("Biology", "Incubator", "LAB-BI-003", "Biology Lab", "Temperature controlled incubator"),
    ("Biology", "Autoclave", "LAB-BI-004", "Biology Lab", "Sterilization equipment"),

    ("Robotics", "Arduino Mega Kit", "LAB-RB-001", "Robotics Lab", "Microcontroller development kit"),
    ("Robotics", "Raspberry Pi Kit", "LAB-RB-002", "Robotics Lab", "Single board computer kit"),
    ("Robotics", "Robot Arm", "LAB-RB-003", "Robotics Lab", "Programmable robotic arm"),
    ("Robotics", "Line Following Robot", "LAB-RB-004", "Robotics Lab", "Educational mobile robot"),
    ("Robotics", "3D Printer", "LAB-RB-005", "Robotics Lab", "Rapid prototyping printer"),

    ("Measurement", "Digital Caliper", "LAB-MS-001", "Workshop", "Precision length measurement"),
    ("Measurement", "Laser Distance Meter", "LAB-MS-002", "Workshop", "Laser distance measurement"),
    ("Measurement", "Temperature Sensor Kit", "LAB-MS-003", "Electronics Lab", "Temperature measurement kit"),
    ("Measurement", "Pressure Sensor", "LAB-MS-004", "Electronics Lab", "Pressure measurement device"),

    ("Networking", "Cisco Router", "LAB-NW-001", "Networking Lab", "Enterprise networking router"),
    ("Networking", "Managed Switch", "LAB-NW-002", "Networking Lab", "Managed network switch"),
    ("Networking", "Network Tester", "LAB-NW-003", "Networking Lab", "Network cable testing"),
    ("Networking", "Wireless Access Point", "LAB-NW-004", "Networking Lab", "Wireless network access point"),

    ("Computers", "Gaming GPU Workstation", "LAB-PC-006", "AI Lab", "GPU workstation for AI experiments"),
    ("Electronics", "Logic Analyzer", "LAB-EL-006", "Electronics Lab", "Digital logic analysis"),
    ("Robotics", "ESP32 Development Kit", "LAB-RB-006", "Robotics Lab", "Wireless embedded development"),
    ("Physics", "Digital Force Sensor", "LAB-PH-005", "Physics Lab", "Force measurement experiments"),
]


# ==========================================
# Helper Functions
# ==========================================

def get_user_id(username):
    cursor.execute(
        "SELECT user_id FROM Users WHERE username = ?",
        (username,)
    )
    row = cursor.fetchone()
    return row[0] if row else None


def get_category_id(name):
    cursor.execute(
        "SELECT category_id FROM Categories WHERE name = ?",
        (name,)
    )
    row = cursor.fetchone()
    return row[0] if row else None


def add_users():
    print("\nAdding users...")

    users = ADMINS + RESEARCHERS
    added = 0

    for username, full_name, role in users:
        if get_user_id(username):
            continue

        cursor.execute(
            """
            INSERT INTO Users
            (username, password_hash, full_name, role, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                username,
                hash_password(DEFAULT_PASSWORD),
                full_name,
                role,
                datetime.now().isoformat(timespec="seconds")
            )
        )

        added += 1

    print(f"Users added: {added}")


def add_categories():
    print("\nAdding categories...")

    added = 0

    for name, description in CATEGORIES:
        if get_category_id(name):
            continue

        cursor.execute(
            """
            INSERT INTO Categories (name, description)
            VALUES (?, ?)
            """,
            (name, description)
        )

        added += 1

    print(f"Categories added: {added}")


def add_equipment():
    print("\nAdding equipment...")

    added = 0

    for category_name, name, serial, location, description in EQUIPMENT:
        cursor.execute(
            "SELECT equipment_id FROM Equipment WHERE serial_number = ?",
            (serial,)
        )

        if cursor.fetchone():
            continue

        category_id = get_category_id(category_name)

        if not category_id:
            raise ValueError(f"Category not found: {category_name}")

        status = "Available"

        cursor.execute(
            """
            INSERT INTO Equipment
            (
                name,
                category_id,
                serial_number,
                location,
                description,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name,
                category_id,
                serial,
                location,
                description,
                status,
                datetime.now().isoformat(timespec="seconds")
            )
        )

        added += 1

    print(f"Equipment added: {added}")


def get_demo_equipment():
    cursor.execute(
        """
        SELECT equipment_id, serial_number
        FROM Equipment
        WHERE serial_number LIKE 'LAB-%'
        ORDER BY serial_number
        """
    )

    return cursor.fetchall()


def get_demo_researchers():
    usernames = [user[0] for user in RESEARCHERS]

    result = []

    for username in usernames:
        user_id = get_user_id(username)

        if user_id:
            result.append(user_id)

    return result


# ==========================================
# Reservations
# ==========================================

RESERVATION_STATUSES = [
    "Completed",
    "Completed",
    "Completed",
    "Completed",
    "Approved",
    "Approved",
    "Approved",
    "Approved",
    "Pending",
    "Pending",
    "Pending",
    "Rejected",
    "Rejected",
    "Cancelled",
    "Cancelled",
]


def add_reservations():
    print("\nAdding reservations...")

    equipment = get_demo_equipment()
    researchers = get_demo_researchers()

    if not equipment or not researchers:
        raise ValueError("Equipment or researcher accounts are missing.")

    added = 0
    now = datetime.now()

    for index, (equipment_id, serial) in enumerate(equipment[:30]):
        purpose = f"DEMO-SEED-{serial}"

        cursor.execute(
            "SELECT reservation_id FROM Reservations WHERE purpose = ?",
            (purpose,)
        )

        if cursor.fetchone():
            continue

        status = RESERVATION_STATUSES[index % len(RESERVATION_STATUSES)]
        user_id = researchers[index % len(researchers)]

        if status == "Completed":
            start = now - timedelta(days=30 + index)
            end = start + timedelta(hours=3)

        elif status in ("Approved", "Pending"):
            start = now + timedelta(days=5 + index)
            end = start + timedelta(hours=3)

        else:
            start = now - timedelta(days=5 + index)
            end = start + timedelta(hours=2)

        rejection_reason = None

        if status == "Rejected":
            rejection_reason = "Equipment unavailable during requested period."

        cursor.execute(
            """
            INSERT INTO Reservations
            (
                user_id,
                equipment_id,
                start_time,
                end_time,
                purpose,
                status,
                rejection_reason,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                equipment_id,
                start.isoformat(timespec="seconds"),
                end.isoformat(timespec="seconds"),
                purpose,
                status,
                rejection_reason,
                (now - timedelta(days=index + 1)).isoformat(timespec="seconds")
            )
        )

        reservation_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO Reservation_History
            (
                reservation_id,
                old_status,
                new_status,
                changed_by,
                changed_at,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                reservation_id,
                None,
                status,
                user_id,
                now.isoformat(timespec="seconds"),
                "Initial demo reservation status"
            )
        )

        added += 1

    print(f"Reservations added: {added}")


# ==========================================
# Maintenance
# ==========================================

MAINTENANCE_RECORDS = [
    ("LAB-EL-001", "Oscilloscope display needs inspection.", "Open"),
    ("LAB-PC-003", "Laptop battery requires replacement.", "In Progress"),
    ("LAB-RB-003", "Robot arm movement calibration.", "In Progress"),
    ("LAB-CH-002", "Magnetic stirrer requires inspection.", "Open"),
    ("LAB-BI-002", "Centrifuge needs routine servicing.", "Completed"),
    ("LAB-NW-001", "Router firmware maintenance.", "Completed"),
    ("LAB-PH-004", "Spectrometer calibration completed.", "Completed"),
    ("LAB-PC-005", "Desktop cooling system inspection.", "Open"),
    ("LAB-EL-004", "Multimeter accuracy check.", "Completed"),
    ("LAB-RB-005", "3D printer nozzle replacement.", "In Progress"),
    ("LAB-MS-001", "Caliper calibration.", "Completed"),
    ("LAB-NW-003", "Network tester connector repair.", "Open"),
]


def add_maintenance():
    print("\nAdding maintenance records...")

    now = datetime.now()
    added = 0

    for index, (serial, description, status) in enumerate(MAINTENANCE_RECORDS):
        cursor.execute(
            "SELECT equipment_id FROM Equipment WHERE serial_number = ?",
            (serial,)
        )

        equipment_row = cursor.fetchone()

        if not equipment_row:
            continue

        equipment_id = equipment_row[0]
        demo_description = f"DEMO-SEED: {description}"

        cursor.execute(
            """
            SELECT maintenance_id
            FROM Maintenance
            WHERE equipment_id = ? AND description = ?
            """,
            (equipment_id, demo_description)
        )

        if cursor.fetchone():
            continue

        reported_by = get_user_id(ADMINS[index % len(ADMINS)][0])

        reported_at = now - timedelta(days=index + 2)

        completed_at = (
            (reported_at + timedelta(days=1)).isoformat(timespec="seconds")
            if status == "Completed"
            else None
        )

        cursor.execute(
            """
            INSERT INTO Maintenance
            (
                equipment_id,
                reported_by,
                description,
                status,
                reported_at,
                completed_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                equipment_id,
                reported_by,
                demo_description,
                status,
                reported_at.isoformat(timespec="seconds"),
                completed_at
            )
        )

        if status in ("Open", "In Progress"):
            cursor.execute(
                """
                UPDATE Equipment
                SET status = 'Under Maintenance'
                WHERE equipment_id = ?
                """,
                (equipment_id,)
            )

        added += 1

    print(f"Maintenance records added: {added}")


# ==========================================
# Main
# ==========================================

def main():
    global db, cursor

    print("=" * 55)
    print("             LABSHARE DEMO DATA SEEDER")
    print("=" * 55)

    try:
        db = Database()
        db.init_schema()

        cursor = db.db.cursor()

        add_users()
        add_categories()
        add_equipment()
        add_reservations()
        add_maintenance()

        db.commit()

        print("\n" + "=" * 55)
        print("       DEMO DATA INSERTED SUCCESSFULLY")
        print("=" * 55)

        for table in (
            "Users",
            "Categories",
            "Equipment",
            "Reservations",
            "Maintenance",
            "Reservation_History",
        ):
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"{table:25} {count}")

        print("\nDefault password for demo accounts:", DEFAULT_PASSWORD)

    except Exception as error:
        if db:
            db.rollback()

        print("\n[ERROR] Seeding failed.")
        print(error)

    finally:
        if db and getattr(db, "db", None):
            db.db.close()


if __name__ == "__main__":
    main()


