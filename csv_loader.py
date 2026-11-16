"""Reading CSV files into flight records and error messages."""
import csv
import os
from validator import validate_row, to_record


def parse_files(paths: list[str], airports: set[str]) -> tuple[list[dict], list[str]]:
    """Process the CSV files in the order given.

    Return (records, errors):
      records - valid flight records, in input order
      errors  - one message per invalid row, in input order, formatted as
                "<file name>:<line number>: <ERROR_CODE> | <free text>"
                (base file name only, no timestamp or level, no newline)

    Also performs the DUPLICATE_FLIGHT check across all the files.
    Does not write any files and does not log anything itself.
    """
    records = []
    errors = []
    seen_flights = set()

    for path in paths:
        base_name = os.path.basename(path)
        with open(path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, start=1):
                # Skip blank lines
                if not line.strip():
                    continue

                # Skip comment lines (starts with # after stripping leading whitespace)
                if line.lstrip().startswith("#"):
                    continue

                # Line 1 is ALWAYS the header, skip it
                if line_num == 1:
                    continue

                # Parse the single line using csv.reader
                try:
                    fields = next(csv.reader([line]))
                except StopIteration:
                    continue

                # Validate row using our validator.py
                error_code = validate_row(fields, airports)

                if error_code:
                    errors.append(f"{base_name}:{line_num}: {error_code} | {line.rstrip('\r\n')}")
                    continue

                # Check for duplicates (Rule 12)
                record = to_record(fields)
                flight_key = (record["flight_id"], record["departure_datetime"])

                if flight_key in seen_flights:
                    errors.append(f"{base_name}:{line_num}: DUPLICATE_FLIGHT | {line.rstrip('\r\n')}")
                else:
                    seen_flights.add(flight_key)
                    records.append(record)

    return records, errors
