import sqlite3
from logic.exceptions import DataAccessError
from contextlib import closing


class HistoryRepository:
    
    def __init__(self, database):
        self.database = database

    def add_history_record(self,reservation_id,old_status,new_status,changed_by,notes=None,conn=None):
        if conn is not None:
            connection = conn
        else:
            connection = self.database.db
        try:
            with closing(connection.cursor()) as cursor:
                t = (reservation_id,old_status,new_status,changed_by,notes)
        
                cursor.execute("INSERT INTO Reservation_History(reservation_id,old_status,new_status,changed_by,notes) VALUES (?,?,?,?,?)" ,t)
                history_id = cursor.lastrowid
        
            if conn is None:
                self.database.commit()
            return history_id
        except sqlite3.Error as error:
            if conn is None:
                self.database.rollback()
            raise DataAccessError(f"Failed to add history record: {error}") from error

    def get_history_for_reservation(self,reservation_id):
        try:
            with closing(self.database.db.cursor()) as cursor:
                cursor.execute("SELECT * FROM Reservation_History WHERE reservation_id=? ORDER BY changed_at ASC, history_id ASC ",(reservation_id,))
                   
                rows = cursor.fetchall()
        
            return [dict(item) for item in rows]
        
        except sqlite3.Error as error:
            raise DataAccessError(
                f"Failed to retrieve history for reservation: {error}"
                ) from error