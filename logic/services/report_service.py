
from datetime import datetime, time

from data.database import Database
from data.repositories.history_repository import HistoryRepository
from data.repositories.reservation_repository import ReservationRepository
from data.repositories.equipment_repository import EquipmentRepository

from reports.csv_exporter import export_csv

from logic.exceptions import (
    ValidationError,
    NotFoundError,
)


class ReportService:
    def __init__(self, db_path=None):
        self.database = Database(db_path=db_path)

        self.history_repository = HistoryRepository(self.database)

        self.reservation_repository = ReservationRepository(
            self.database,
            self.history_repository
        )

        self.equipment_repository = EquipmentRepository(self.database)

    def generate_usage_report(
        self,
        start_date,
        end_date,
        equipment_id=None
    ):
        # Validate and parse dates.
        try:
            start_datetime = datetime.strptime(
                start_date, "%Y-%m-%d"
            )

            end_datetime = datetime.strptime(
                end_date, "%Y-%m-%d"
            )

            # Ensure the input follows YYYY-MM-DD exactly.
            if (
                start_datetime.strftime("%Y-%m-%d") != start_date
                or end_datetime.strftime("%Y-%m-%d") != end_date
            ):
                raise ValueError

        except (ValueError, TypeError):
            raise ValidationError(
                "Dates must be in YYYY-MM-DD format."
            )

        if start_datetime > end_datetime:
            raise ValidationError(
                "Start date cannot be after end date."
            )

        # Include the entire end date.
        end_datetime = datetime.combine(
            end_datetime.date(),
            time(23, 59, 59)
        )

        # Get all equipment.
        equipment_list = self.equipment_repository.get_all_equipment()

        # Check whether the requested equipment exists.
        if equipment_id is not None:
            equipment = self.equipment_repository.get_equipment(
                equipment_id
            )

            if equipment is None:
                raise NotFoundError("Equipment not found.")

            equipment_list = [
                item for item in equipment_list
                if item["equipment_id"] == equipment_id
            ]

        # Fetch completed reservations in the selected period.
        reservations = self.reservation_repository.get_in_period(
            start_datetime.strftime("%Y-%m-%d %H:%M:%S"),
            end_datetime.strftime("%Y-%m-%d %H:%M:%S"),
            equipment_id
        )

        # Initialize report rows for all selected equipment.
        report = {}

        for equipment in equipment_list:
            report[equipment["equipment_id"]] = {
                "equipment_name": equipment["name"],
                "total_reservations": 0,
                "total_hours": 0.0
            }

        # Calculate reservation count and total hours.
        for reservation in reservations:
            current_equipment_id = reservation["equipment_id"]

            if current_equipment_id not in report:
                continue

            reservation_start = datetime.strptime(
                reservation["start_time"],
                "%Y-%m-%d %H:%M:%S"
            )

            reservation_end = datetime.strptime(
                reservation["end_time"],
                "%Y-%m-%d %H:%M:%S"
            )

            duration = (
                reservation_end - reservation_start
            ).total_seconds() / 3600

            report[current_equipment_id][
                "total_reservations"
            ] += 1

            report[current_equipment_id][
                "total_hours"
            ] += duration

        # Round total hours and sort by equipment name.
        result = list(report.values())

        for item in result:
            item["total_hours"] = round(
                item["total_hours"], 2
            )

        result.sort(
            key=lambda item: item["equipment_name"].lower()
        )

        return result

    def export_csv(self, report_data, file_path):
        return export_csv(report_data, file_path)
