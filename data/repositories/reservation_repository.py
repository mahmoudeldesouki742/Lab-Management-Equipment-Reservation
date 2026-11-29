import sqlite3
from logic.exceptions import DataAccessError
from contextlib import closing

class ReservationRepository:
    def __init__(self, database,history_repository):
        
        self.database = database
        self.history_repository = history_repository

    def add_reservation_with_history(self, user_id, equipment_id, start_time, end_time, purpose):
        try:
            with closing(self.database.db.cursor()) as cursor:
                t = (user_id, equipment_id, start_time, end_time,purpose)
                
                cursor.execute("INSERT INTO Reservations(user_id, equipment_id, start_time, end_time,purpose) VALUES (?, ?, ?, ?,?)",t)
                reservation_id = cursor.lastrowid

            self.history_repository.add_history_record(reservation_id, None, "Pending", user_id, notes=None, conn=self.database.db)
            self.database.commit()
            return reservation_id

        except DataAccessError:
            self.database.rollback()
            raise
                
        except sqlite3.IntegrityError as error:
            self.database.rollback()
                
                
            raise DataAccessError(str(error)) from error
                
        except sqlite3.Error as error:
            self.database.rollback()
            raise DataAccessError(str(error)) from error

    def get_reservation(self, reservation_id):
        try:
            with closing(self.database.db.cursor()) as cursor:
                cursor.execute("SELECT * FROM Reservations WHERE  reservation_id=? ",(reservation_id,))
                row = cursor.fetchone()
        
            if row is None:
                return None
                            
            return dict(row)
        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error

    def get_by_user(self, user_id):
        try:
            with closing(self.database.db.cursor()) as cursor:
                cursor.execute("""
                SELECT
                    Reservations.*,
                    Equipment.name AS equipment_name,
                    Users.full_name AS user_name
                FROM Reservations
                JOIN Equipment
                    ON Reservations.equipment_id = Equipment.equipment_id
                JOIN Users
                    ON Reservations.user_id = Users.user_id
                WHERE Reservations.user_id = ?
                ORDER BY Reservations.created_at DESC
            """, (user_id,))

                rows = cursor.fetchall()

            return [dict(item) for item in rows]

        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error

    def get_all(self):
        try:
            with closing(self.database.db.cursor()) as cursor:
                cursor.execute(""" 
                                    SELECT
                                        Reservations.*,
                                        Equipment.name AS equipment_name,
                                        Users.full_name AS user_name
                                    FROM Reservations
                                    JOIN Equipment
                                    ON Reservations.equipment_id = Equipment.equipment_id
                                    JOIN Users
                                    ON Reservations.user_id = Users.user_id
                                    ORDER BY Reservations.created_at DESC;""")
                rows = cursor.fetchall()
                
            return [dict(item) for item in rows]
                
        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error

    def find_conflicts(self, equipment_id, start_time, end_time):
        try:
            with closing(self.database.db.cursor()) as cursor:
                t= (equipment_id, end_time, start_time)
                cursor.execute(""" 
                               SELECT *
                                    FROM Reservations
                                    WHERE equipment_id = ?
                                    AND status IN ('Pending', 'Approved')
                                    AND start_time < ?
                                    AND end_time > ?;""",t)
                rows = cursor.fetchall()
                        
            return [dict(item) for item in rows]
                        
        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error

    def update_status_with_history(self, reservation_id, new_status, changed_by,notes=None, rejection_reason=None):
        try:
            with closing(self.database.db.cursor()) as cursor:
                
                cursor.execute("""SELECT status
                                    FROM Reservations
                                    WHERE reservation_id = ?""", (reservation_id,))
                row = cursor.fetchone()
                if row is None:
                    return False

                old_status = row["status"]
                if new_status == "Rejected" and not rejection_reason:
                    return False
                cursor.execute("""
                                UPDATE Reservations
                                SET status = ?,
                                rejection_reason = ?
                                WHERE reservation_id = ?
                                                        """, (new_status, rejection_reason, reservation_id))
                self.history_repository.add_history_record(reservation_id, old_status, new_status, changed_by, notes=notes, conn=self.database.db)
                self.database.commit()
                return True
        except DataAccessError:
            self.database.rollback()
            raise

        except sqlite3.Error as error:
            self.database.rollback()
            raise DataAccessError(str(error)) from error

    def has_active_reservations(self, equipment_id):
        try:
            with closing(self.database.db.cursor()) as cursor:
                cursor.execute("""SELECT 1 
                                        FROM Reservations
                                        WHERE equipment_id = ?
                                        AND status IN ('Pending', 'Approved')
                                        LIMIT 1""",(equipment_id,))
                row = cursor.fetchone()
                # Return True if an active reservation exists, otherwise False.
                return row is not None
            
        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error

    def has_approved_overlap(self, equipment_id, start_time, end_time):
        try:
            with closing(self.database.db.cursor()) as cursor:
                t=(equipment_id, end_time, start_time)
                cursor.execute("""SELECT 1
                                    FROM Reservations
                                    WHERE equipment_id = ?
                                    AND status = 'Approved'
                                    AND start_time < ?
                                    AND end_time > ?
                                    LIMIT 1;""",t)
                row = cursor.fetchone()
                return row is not None
        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error


    def get_in_period(self, start_date, end_date, equipment_id=None):
        try:
            with closing(self.database.db.cursor()) as cursor:
                t=(start_date, end_date, equipment_id, equipment_id)
                cursor.execute("""SELECT
                                            Reservations.*,
                                            Equipment.name AS equipment_name
                                            FROM Reservations
                                            JOIN Equipment
                                            ON Reservations.equipment_id = Equipment.equipment_id
                                            WHERE Reservations.status = 'Completed'
                                            AND Reservations.start_time >= ?
                                            AND Reservations.start_time <= ?
                                            AND (? IS NULL OR Reservations.equipment_id = ?)
                                            ORDER BY Reservations.start_time ASC;""",t)

                rows = cursor.fetchall()
                                    
                return [dict(item) for item in rows]
                                    
        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error
                    