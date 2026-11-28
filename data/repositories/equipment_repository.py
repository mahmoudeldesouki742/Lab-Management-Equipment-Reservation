import sqlite3
from logic.exceptions import DataAccessError
from contextlib import closing


class EquipmentRepository:
    """Handles database operations for EQUIPMENTS."""

    def __init__(self, database):
        """Initialize the repository with a database instance."""
        self.database = database

    def add_equipment(self, name, category_id, serial_number, location, description, status):
        """Add equipment and return its ID."""

        try:
            with closing(self.database.db.cursor()) as cursor:
                t = (name,category_id, serial_number, location, description,status)
                cursor.execute("INSERT INTO Equipment(name,category_id,serial_number,location,description,status) VALUES(?,?,?,?,?,?)",t)
                equipment_id = cursor.lastrowid

            self.database.commit()
            return equipment_id
        except sqlite3.IntegrityError as error:
            self.database.rollback()
        
            if "Equipment.serial_number" in str(error):
                raise DataAccessError("This Serial Number is already exists") from error
        
            raise DataAccessError(str(error)) from error
        
        except sqlite3.Error as error:
            self.database.rollback()
            raise DataAccessError(str(error)) from error

    def update_equipment(self,equipment_id,name,category_id,serial_number,location,description):
        """Update equipment details and return success status."""

        try:
            with closing(self.database.db.cursor()) as cursor:
                t = (name,category_id, serial_number, location, description,equipment_id)
                cursor.execute("UPDATE Equipment  SET name=?,category_id=?,serial_number=?,location=?,description=? WHERE equipment_id=? ",t)

                rows_affected = cursor.rowcount

            self.database.commit()
            if rows_affected > 0:
                return True
            else:
                return False

        except sqlite3.IntegrityError as error:
            self.database.rollback()
                
            if "Equipment.serial_number" in str(error):
                raise DataAccessError("This Serial Number is already exists") from error
                
            raise DataAccessError(str(error)) from error
                
        except sqlite3.Error as error:
            self.database.rollback()
            raise DataAccessError(str(error)) from error

    def get_equipment(self,equipment_id):
        """Retrieve equipment by ID."""

        try:
            with closing(self.database.db.cursor()) as cursor:
                cursor.execute("SELECT * FROM Equipment WHERE  equipment_id=? ",(equipment_id,))
                row = cursor.fetchone()

            if row is None:
                return None
                    
            return dict(row)
        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error

    def get_all_equipment(self):
    
        """Return all Equipments ordered by name."""
        try:
            with closing(self.database.db.cursor()) as cursor:
                cursor.execute("SELECT e.*, c.name AS category_name FROM Equipment e INNER JOIN Categories c ON e.category_id = c.category_id ORDER BY e.name ASC ")
                rows = cursor.fetchall()
        
            return [dict(item) for item in rows]
        
        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error

    def search_equipment(self,search_term):
        """Search equipment by name or category."""


        try:
            with closing(self.database.db.cursor()) as cursor:
                search_pattern = f"%{search_term}%"

                cursor.execute("""
                    SELECT e.*, c.name AS category_name
                    FROM Equipment e
                    INNER JOIN Categories c
                    ON e.category_id = c.category_id
                    WHERE e.name LIKE ? OR c.name LIKE ?
                    ORDER BY e.name ASC
                    """, (search_pattern, search_pattern))
                
                rows = cursor.fetchall()
        
            return [dict(row) for row in rows]
        
        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error

    def update_status(self, equipment_id, status):
        """Update equipment status."""

        try:
            with closing(self.database.db.cursor()) as cursor:
                t = (status,equipment_id)
                cursor.execute("UPDATE  Equipment SET status = ?  WHERE equipment_id = ?",t)
                rows_affected = cursor.rowcount
        
            self.database.commit()
            if rows_affected > 0:
                return True
            else:
                return False 
        
        except sqlite3.IntegrityError as error:
            self.database.rollback()
                
            raise DataAccessError(str(error)) from error
                
        except sqlite3.Error as error:
            self.database.rollback()
            raise DataAccessError(str(error)) from error


    def has_related_records(self, equipment_id):
        """Check whether equipment has reservations or maintenance records."""
        try:
            with closing(self.database.db.cursor()) as cursor:
                cursor.execute("SELECT EXISTS (SELECT 1 FROM Reservations WHERE equipment_id = ?) " "OR EXISTS (SELECT 1 FROM Maintenance WHERE equipment_id = ?)",(equipment_id, equipment_id))
                row=cursor.fetchone()

            return bool(row[0])

        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error
        