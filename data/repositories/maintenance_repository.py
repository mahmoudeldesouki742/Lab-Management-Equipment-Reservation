import sqlite3
from logic.exceptions import DataAccessError
from contextlib import closing


class MaintenanceRepository:
        # Handles database operations related to equipment maintenance records.

    def __init__(self, database):
        """Initialize the repository with a database instance."""
        self.database = database

    def add_maintenance(self,equipment_id, reported_by, description):
       # Inserts a new maintenance record and returns its generated ID.
        # Rolls back the transaction if a database error occurs.
        try:
            with closing(self.database.db.cursor()) as cursor:
                t = (equipment_id,reported_by,description)
                cursor.execute("INSERT INTO Maintenance(equipment_id,reported_by,description) VALUES(?,?,?)",t)
                maintenance_id = cursor.lastrowid

            self.database.commit()
            return maintenance_id
        except sqlite3.IntegrityError as error:
            self.database.rollback()
            raise DataAccessError(str(error)) from error
        
        except sqlite3.Error as error:
            self.database.rollback()
            raise DataAccessError(str(error)) from error 

    def get_maintenance(self, maintenance_id):
        # Retrieves a maintenance record by its ID.
        # Returns a dictionary if found, otherwise None
        try:
            with closing(self.database.db.cursor()) as cursor:
                cursor.execute("SELECT * FROM Maintenance WHERE  maintenance_id=? ",(maintenance_id,))
                row = cursor.fetchone()
        
            if row is None:
                return None
                            
            return dict(row)
        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error

    def get_all(self):
        # Retrieves all maintenance records with equipment and reporter names.
        # Returns the records ordered by the most recent report date.
        try:
            with closing(self.database.db.cursor()) as cursor:
                cursor.execute(""" SELECT
                                        Maintenance.*,
                                        Equipment.name AS equipment_name,
                                        Users.full_name AS reporter_name
                                        FROM Maintenance
                                        JOIN Equipment
                                        ON Maintenance.equipment_id = Equipment.equipment_id
                                        JOIN Users
                                        ON Maintenance.reported_by = Users.user_id
                                        ORDER BY Maintenance.reported_at DESC;
                                            """)
                rows = cursor.fetchall()
                
            return [dict(item) for item in rows]
                
        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error

    def update_status(self, maintenance_id, status, completed_at=None):
        # Updates the maintenance status and completion timestamp.
        # Returns True if a record was updated, otherwise False.
        try:
            with closing(self.database.db.cursor()) as cursor:
                t = (status,completed_at,maintenance_id)
                cursor.execute("UPDATE Maintenance SET status = ?, completed_at = ? WHERE maintenance_id = ?; ",t)
        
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

    def get_open_by_equipment(self, equipment_id):
        # Retrieves all open or in-progress maintenance records for an equipment item.
        # Returns a list of dictionaries ordered by the most recent report date.
        try:
            with closing(self.database.db.cursor()) as cursor:
                cursor.execute("""
                                    SELECT *
                                        FROM Maintenance
                                        WHERE equipment_id = ?
                                        AND status IN ('Open', 'In Progress')
                                        ORDER BY reported_at DESC;""",(equipment_id,))

                rows = cursor.fetchall()
                                
            return [dict(item) for item in rows]
                                
        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error
                