"""Row validation: airport list loading, single-row checks, record building."""
import re
import math
from datetime import datetime


def load_airports(path: str) -> set[str]:
    """Read an airport list file and return the set of codes.

    One code per line. Strip whitespace; skip blank lines and lines
    starting with '#'.
    """
    airports = set()
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            airports.add(line)
    return airports


def validate_row(fields: list[str], airports: set[str]) -> str | None:
    """Check one CSV row (fields as returned by csv.reader, not yet stripped).

    Return None if the row is valid, otherwise the error code of the
    FIRST failing check (checks 1-11 in the specification, in order).
    Does not check for duplicates.
    """
    # 1. WRONG_FIELD_COUNT
    if len(fields) != 6:
        return "WRONG_FIELD_COUNT"

    stripped = [f.strip() for f in fields]

    # 2. MISSING_FIELD
    if any(not f for f in stripped):
        return "MISSING_FIELD"

    flight_id, origin, dest, dep, arr, price_str = stripped

    # 3. INVALID_FLIGHT_ID
    if not re.match(r"^[A-Za-z0-9]{2,8}$", flight_id):
        return "INVALID_FLIGHT_ID"

    # 4. INVALID_ORIGIN
    if not (re.match(r"^[A-Z]{3}$", origin) and origin in airports):
        return "INVALID_ORIGIN"

    # 5. INVALID_DESTINATION
    if not (re.match(r"^[A-Z]{3}$", dest) and dest in airports):
        return "INVALID_DESTINATION"

    # 6. SAME_ORIGIN_DESTINATION
    if origin == dest:
        return "SAME_ORIGIN_DESTINATION"

    def parse_exact_date(date_str: str) -> datetime | None:
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
            # Сравниваем обратно со строкой, чтобы исключить форматы типа 2025-1-5
            if dt.strftime("%Y-%m-%d %H:%M") != date_str:
                return None
            return dt
        except ValueError:
            return None

    # 7. INVALID_DEPARTURE
    dep_dt = parse_exact_date(dep)
    if not dep_dt:
        return "INVALID_DEPARTURE"

    # 8. INVALID_ARRIVAL
    arr_dt = parse_exact_date(arr)
    if not arr_dt:
        return "INVALID_ARRIVAL"

    # 9. ARRIVAL_NOT_AFTER_DEPARTURE
    if arr_dt <= dep_dt:
        return "ARRIVAL_NOT_AFTER_DEPARTURE"

    # 10. INVALID_PRICE
    try:
        price = float(price_str)
        if math.isnan(price) or math.isinf(price):
            return "INVALID_PRICE"
    except ValueError:
        return "INVALID_PRICE"

    # 11. NON_POSITIVE_PRICE
    if price <= 0:
        return "NON_POSITIVE_PRICE"

    return None


def to_record(fields: list[str]) -> dict:
    """Turn a valid row into a flight record dictionary.

    Keys: flight_id, origin, destination, departure_datetime,
    arrival_datetime (stripped strings) and price (float).
    """
    stripped = [f.strip() for f in fields]
    return {
        "flight_id": stripped[0],
        "origin": stripped[1],
        "destination": stripped[2],
        "departure_datetime": stripped[3],
        "arrival_datetime": stripped[4],
        "price": float(stripped[5])
    }
