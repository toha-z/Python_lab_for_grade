"""Running queries against the flight database."""
from datetime import datetime


def run_query(db: list[dict], query: dict) -> dict:
    """Return one response entry for one query object.

    Valid query:   {"query": query, "matches": [...]}
    Invalid query: {"query": query, "error": "INVALID_QUERY", "matches": []}
    """
    allowed_keys = {
        "flight_id": str,
        "origin": str,
        "destination": str,
        "departure_datetime": str,
        "arrival_datetime": str,
        "price": (int, float),
        "min_price": (int, float),
        "sort_by": str,
        "order": str,
        "limit": int
    }

    is_valid = True

    for key, value in query.items():
        if key not in allowed_keys:
            is_valid = False
            break
        # In Python, bool is a subclass of int, so we check explicitly
        if type(value) is bool:
            is_valid = False
            break
        if not isinstance(value, allowed_keys[key]):
            is_valid = False
            break

    if is_valid:
        if "limit" in query and query["limit"] < 0:
            is_valid = False
        if "order" in query and "sort_by" not in query:
            is_valid = False
        if "order" in query and query["order"] not in ("asc", "desc"):
            is_valid = False
        if "sort_by" in query and query["sort_by"] not in [
            "flight_id", "origin", "destination", "departure_datetime", "arrival_datetime", "price"
        ]:
            is_valid = False

        for dt_field in ["departure_datetime", "arrival_datetime"]:
            if dt_field in query:
                val = query[dt_field]
                try:
                    dt = datetime.strptime(val, "%Y-%m-%d %H:%M")
                    if dt.strftime("%Y-%m-%d %H:%M") != val:
                        is_valid = False
                except ValueError:
                    is_valid = False

    if not is_valid:
        return {"query": query, "error": "INVALID_QUERY", "matches": []}

    matches = []
    for record in db:
        match = True
        if "flight_id" in query and record["flight_id"] != query["flight_id"]:
            match = False
        if "origin" in query and record["origin"] != query["origin"]:
            match = False
        if "destination" in query and record["destination"] != query["destination"]:
            match = False
        if "departure_datetime" in query and record["departure_datetime"] < query["departure_datetime"]:
            match = False
        if "arrival_datetime" in query and record["arrival_datetime"] > query["arrival_datetime"]:
            match = False
        if "price" in query and record["price"] > query["price"]:
            match = False
        if "min_price" in query and record["price"] < query["min_price"]:
            match = False

        if match:
            matches.append(record)

    if "sort_by" in query:
        desc = (query.get("order") == "desc")
        matches.sort(key=lambda x: x[query["sort_by"]], reverse=desc)

    if "limit" in query:
        matches = matches[:query["limit"]]

    return {"query": query, "matches": matches}


def run_queries(db: list[dict], queries: dict | list) -> list[dict]:
    """Accept one query object or a list of them; always return a list."""
    if isinstance(queries, dict):
        queries = [queries]

    results = []
    for q in queries:
        results.append(run_query(db, q))
    return results
