
import csv
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

from logic.services.report_service import ReportService
from reports.csv_exporter import export_csv
from logic.exceptions import (
    ValidationError,
    NotFoundError,
    DataAccessError
)


class TestCSVExporter(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.file_path = os.path.join(
            self.temp_dir.name,
            "report.csv"
        )

        self.report_data = [
            {
                "equipment_name": "Laptop",
                "total_reservations": 3,
                "total_hours": 7.5
            },
            {
                "equipment_name": "Projector",
                "total_reservations": 2,
                "total_hours": 4.0
            }
        ]

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_export_csv_success(self):
        result = export_csv(
            self.report_data,
            self.file_path
        )

        self.assertEqual(result, self.file_path)
        self.assertTrue(os.path.exists(self.file_path))

        with open(
            self.file_path,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            reader = csv.DictReader(file)
            rows = list(reader)

        self.assertEqual(
            reader.fieldnames,
            [
                "equipment_name",
                "total_reservations",
                "total_hours"
            ]
        )

        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["equipment_name"], "Laptop")
        self.assertEqual(rows[0]["total_reservations"], "3")
        self.assertEqual(rows[0]["total_hours"], "7.5")

    def test_export_csv_empty_data(self):
        export_csv([], self.file_path)

        with open(
            self.file_path,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            reader = csv.reader(file)
            rows = list(reader)

        self.assertEqual(
            rows,
            [[
                "equipment_name",
                "total_reservations",
                "total_hours"
            ]]
        )

    def test_export_csv_empty_file_path(self):
        with self.assertRaises(ValidationError):
            export_csv(self.report_data, "")

    def test_export_csv_invalid_file_path(self):
        invalid_path = os.path.join(
            self.temp_dir.name,
            "missing_folder",
            "report.csv"
        )

        with self.assertRaises(DataAccessError):
            export_csv(self.report_data, invalid_path)


class TestReportService(unittest.TestCase):

    def setUp(self):
        self.service = ReportService.__new__(ReportService)

        self.service.equipment_repository = Mock()
        self.service.reservation_repository = Mock()
        self.service.history_repository = Mock()
        self.service.database = Mock()

        self.service.equipment_repository.get_all_equipment.return_value = [
            {
                "equipment_id": 1,
                "name": "Laptop"
            },
            {
                "equipment_id": 2,
                "name": "Projector"
            },
            {
                "equipment_id": 3,
                "name": "Camera"
            }
        ]

        self.service.equipment_repository.get_equipment.side_effect = (
            lambda equipment_id: (
                {"equipment_id": equipment_id}
                if equipment_id in [1, 2, 3]
                else None
            )
        )

        self.service.reservation_repository.get_in_period.return_value = [
            {
                "equipment_id": 1,
                "start_time": "2026-01-10 09:00:00",
                "end_time": "2026-01-10 12:00:00"
            },
            {
                "equipment_id": 1,
                "start_time": "2026-01-11 10:00:00",
                "end_time": "2026-01-11 14:00:00"
            },
            {
                "equipment_id": 2,
                "start_time": "2026-01-12 09:00:00",
                "end_time": "2026-01-12 11:30:00"
            }
        ]

    def test_generate_usage_report_success(self):
        result = self.service.generate_usage_report(
            "2026-01-01",
            "2026-01-31"
        )

        self.assertEqual(len(result), 3)

        self.assertEqual(
            result,
            [
                {
                    "equipment_name": "Camera",
                    "total_reservations": 0,
                    "total_hours": 0.0
                },
                {
                    "equipment_name": "Laptop",
                    "total_reservations": 2,
                    "total_hours": 7.0
                },
                {
                    "equipment_name": "Projector",
                    "total_reservations": 1,
                    "total_hours": 2.5
                }
            ]
        )

    def test_generate_usage_report_invalid_start_date(self):
        with self.assertRaises(ValidationError):
            self.service.generate_usage_report(
                "invalid-date",
                "2026-01-31"
            )

    def test_generate_usage_report_invalid_end_date(self):
        with self.assertRaises(ValidationError):
            self.service.generate_usage_report(
                "2026-01-01",
                "invalid-date"
            )

    def test_generate_usage_report_invalid_date_format(self):
        with self.assertRaises(ValidationError):
            self.service.generate_usage_report(
                "01-01-2026",
                "31-01-2026"
            )

    def test_generate_usage_report_start_after_end(self):
        with self.assertRaises(ValidationError):
            self.service.generate_usage_report(
                "2026-02-01",
                "2026-01-01"
            )

    def test_generate_usage_report_non_existing_equipment(self):
        with self.assertRaises(NotFoundError):
            self.service.generate_usage_report(
                "2026-01-01",
                "2026-01-31",
                equipment_id=999
            )

    def test_generate_usage_report_specific_equipment(self):
        result = self.service.generate_usage_report(
            "2026-01-01",
            "2026-01-31",
            equipment_id=1
        )

        self.assertEqual(
            result,
            [
                {
                    "equipment_name": "Laptop",
                    "total_reservations": 2,
                    "total_hours": 7.0
                }
            ]
        )

        self.service.reservation_repository.get_in_period.assert_called_once_with(
            "2026-01-01 00:00:00",
            "2026-01-31 23:59:59",
            1
        )

    def test_generate_usage_report_includes_full_end_date(self):
        self.service.generate_usage_report(
            "2026-01-01",
            "2026-01-31"
        )

        self.service.reservation_repository.get_in_period.assert_called_once_with(
            "2026-01-01 00:00:00",
            "2026-01-31 23:59:59",
            None
        )

    @patch("logic.services.report_service.export_csv")
    def test_export_csv(self, mock_export_csv):
        mock_export_csv.return_value = "report.csv"

        result = self.service.export_csv(
            [{"equipment_name": "Laptop"}],
            "report.csv"
        )

        self.assertEqual(result, "report.csv")

        mock_export_csv.assert_called_once_with(
            [{"equipment_name": "Laptop"}],
            "report.csv"
        )


if __name__ == "__main__":
    unittest.main()
