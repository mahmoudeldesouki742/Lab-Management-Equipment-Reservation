import csv
from pathlib import Path

from logic.exceptions import ValidationError, DataAccessError


# Column order in the exported file (keys expected in every report row).
FIELDS = ["equipment_name", "total_reservations", "total_hours"]

# Human-readable column titles written in the first row of the file.
HEADERS = {
    "equipment_name": "Equipment Name",
    "total_reservations": "Total Reservations",
    "total_hours": "Total Hours",
}


def export_csv(report_data, file_path):
    

    # --- Validate input ---------------------------------------------------
    if file_path is None or not str(file_path).strip():
        raise ValidationError("File path is required.")

    if report_data is None:
        report_data = []

    if not isinstance(report_data, (list, tuple)):
        raise ValidationError("Report data must be a list of rows.")

    path = Path(str(file_path).strip())

    # --- Write the file ---------------------------------------------------
    # utf-8-sig adds a BOM so Excel displays non-English text correctly.
    # newline="" prevents blank lines between rows on Windows.
    try:
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=FIELDS,
                extrasaction="ignore",   # skip keys that are not in FIELDS
                restval=""               # empty cell if a key is missing
            )

            # Header row with readable titles instead of raw key names.
            writer.writerow(HEADERS)

            for row in report_data:
                writer.writerow(row)

    except OSError as error:
        raise DataAccessError(
            f"Cannot write the report file: {error}"
        ) from error

    return str(path)


