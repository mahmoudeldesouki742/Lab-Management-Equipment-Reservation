
import sqlite3
from contextlib import closing

from logic.exceptions import DataAccessError


class MaintenanceRepository:
    """
    Handles database operations related to equipment maintenance records.
    """

    def __init__(self, database):
        self.database = database

    # =============================================
    # Add Maintenance
    # =============================================

    def add_maintenance(self, equipment_id, reported_by, description):

        try:
            with closing(self.database.db.cursor()) as cursor:

                cursor.execute(
                    """
                    INSERT INTO Maintenance (
                        equipment_id,
                        reported_by,
                        description
                    )
                    VALUES (?, ?, ?)
                    """,
                    (equipment_id, reported_by, description)
                )

                maintenance_id = cursor.lastrowid

            self.database.commit()

            return maintenance_id

        except sqlite3.IntegrityError as error:
            self.database.rollback()
            raise DataAccessError(str(error)) from error

        except sqlite3.Error as error:
            self.database.rollback()
            raise DataAccessError(str(error)) from error

    # =============================================
    # Get Maintenance By ID
    # =============================================

    def get_maintenance(self, maintenance_id):

        try:
            with closing(self.database.db.cursor()) as cursor:

                cursor.execute(
                    """
                    SELECT
                        Maintenance.*,
                        Equipment.name AS equipment_name,
                        Users.full_name AS reporter_name

                    FROM Maintenance

                    JOIN Equipment
                        ON Maintenance.equipment_id = Equipment.equipment_id

                    JOIN Users
                        ON Maintenance.reported_by = Users.user_id

                    WHERE Maintenance.maintenance_id = ?
                    """,
                    (maintenance_id,)
                )

                row = cursor.fetchone()

            if row is None:
                return None

            return dict(row)

        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error

    # =============================================
    # Get All Maintenance
    # =============================================

    def get_all(self):

        try:
            with closing(self.database.db.cursor()) as cursor:

                cursor.execute(
                    """
                    SELECT
                        Maintenance.*,
                        Equipment.name AS equipment_name,
                        Users.full_name AS reporter_name

                    FROM Maintenance

                    JOIN Equipment
                        ON Maintenance.equipment_id = Equipment.equipment_id

                    JOIN Users
                        ON Maintenance.reported_by = Users.user_id

                    ORDER BY Maintenance.reported_at DESC
                    """
                )

                rows = cursor.fetchall()

            return [dict(row) for row in rows]

        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error

    # =============================================
    # Update Maintenance Status
    # =============================================

    def update_status(
        self,
        maintenance_id,
        status,
        completed_at=None
    ):

        try:
            with closing(self.database.db.cursor()) as cursor:

                cursor.execute(
                    """
                    UPDATE Maintenance

                    SET
                        status = ?,
                        completed_at = ?

                    WHERE maintenance_id = ?
                    """,
                    (status, completed_at, maintenance_id)
                )

                rows_affected = cursor.rowcount

            self.database.commit()

            return rows_affected > 0

        except sqlite3.IntegrityError as error:
            self.database.rollback()
            raise DataAccessError(str(error)) from error

        except sqlite3.Error as error:
            self.database.rollback()
            raise DataAccessError(str(error)) from error

    # =============================================
    # Get Open Maintenance By Equipment
    # =============================================

    def get_open_by_equipment(self, equipment_id):

        try:
            with closing(self.database.db.cursor()) as cursor:

                cursor.execute(
                    """
                    SELECT *

                    FROM Maintenance

                    WHERE equipment_id = ?
                    AND status IN ('Open', 'In Progress')

                    ORDER BY reported_at DESC
                    """,
                    (equipment_id,)
                )

                rows = cursor.fetchall()

            return [dict(row) for row in rows]

        except sqlite3.Error as error:
            raise DataAccessError(str(error)) from error
