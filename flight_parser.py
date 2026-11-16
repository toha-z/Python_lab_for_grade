"""Flight Schedule Parser and Query Tool - command-line entry point.

Run from the project folder, for example:
    python flight_parser.py -i data/db.csv -a data/airports.txt
"""
import sys
import os
import json
import argparse
import logging
from datetime import datetime

from validator import load_airports
from csv_loader import parse_files
from query import run_queries

STUDENT_ID = "251ADB058"
FIRST_NAME = "Tamerlan"
LAST_NAME = "Hajibabayev"


def main(argv: list[str] | None = None) -> int:
    """Run the whole program and return the exit code (0, 1 or 2)."""
    if argv is None:
        argv = sys.argv[1:]

    parser = argparse.ArgumentParser(description="Flight Schedule Parser and Query Tool")
    parser.add_argument("-i", help="Parse a single CSV file")
    parser.add_argument("-d", help="Parse every file in the folder ending in .csv")
    parser.add_argument("-j", help="Load an existing JSON database")
    parser.add_argument("-a", help="Airport list file")
    parser.add_argument("-o", help="Output path for the JSON database")
    parser.add_argument("-q", help="Run the queries in this JSON file")
    parser.add_argument("-r", default=".", help="Folder for the query response file")

    try:
        args = parser.parse_args(argv)

        sources = sum(bool(x) for x in [args.i, args.d, args.j])
        if sources != 1:
            parser.error("Exactly one data source (-i, -d, or -j) is required.")
        if (args.i or args.d) and not args.a:
            parser.error("-a is required with -i and -d.")
        if args.j and args.o:
            parser.error("-o cannot be used with -j.")

    except SystemExit as e:
        return e.code

    def exit_error(msg: str) -> int:
        print(f"Error: {msg}", file=sys.stderr)
        return 1

    out_db_path = args.o if args.o else "db.json"

    # --- CSV Parsing Mode ---
    if args.i or args.d:
        if not os.path.isfile(args.a):
            return exit_error(f"Airport list file not found: {args.a}")

        try:
            airports = load_airports(args.a)
        except OSError as e:
            return exit_error(f"Failed to read airports: {e}")

        csv_paths = []
        if args.i:
            if not os.path.isfile(args.i):
                return exit_error(f"CSV file not found: {args.i}")
            csv_paths.append(args.i)
        else:
            if not os.path.isdir(args.d):
                return exit_error(f"Directory not found: {args.d}")
            try:
                entries = os.listdir(args.d)
            except OSError as e:
                return exit_error(f"Failed to read directory: {e}")

            csv_paths = [os.path.join(args.d, f) for f in entries if f.endswith(".csv")]
            if not csv_paths:
                return exit_error(f"No .csv files found in directory: {args.d}")
            csv_paths.sort()

        records, errors = parse_files(csv_paths, airports)

        try:
            with open(out_db_path, "w", encoding="utf-8") as f:
                json.dump(records, f, indent=2)
        except OSError as e:
            return exit_error(f"Failed to write database: {e}")

        logger = logging.getLogger("flight_parser")
        logger.setLevel(logging.INFO)
        log_dir = os.path.dirname(out_db_path)
        log_path = os.path.join(log_dir if log_dir else ".", "errors.log")

        try:
            handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
            handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s", datefmt="%Y-%m-%d %H:%M:%S"))
            logger.addHandler(handler)
            for err in errors:
                logger.warning(err)
        except OSError as e:
            return exit_error(f"Failed to write log file: {e}")
        finally:
            if 'handler' in locals():
                logger.removeHandler(handler)
                handler.close()

        db = records

    # --- JSON Loading Mode ---
    else:
        if not os.path.isfile(args.j):
            return exit_error(f"JSON database file not found: {args.j}")
        try:
            with open(args.j, "r", encoding="utf-8") as f:
                db = json.load(f)
            if not isinstance(db, list):
                return exit_error("Loaded JSON database must be an array.")
        except json.JSONDecodeError:
            return exit_error("File is not valid JSON.")
        except OSError as e:
            return exit_error(f"Failed to read database: {e}")

    # --- Query Execution Mode ---
    if args.q:
        if not os.path.isfile(args.q):
            return exit_error(f"Query file not found: {args.q}")
        try:
            with open(args.q, "r", encoding="utf-8") as f:
                queries = json.load(f)
            if not isinstance(queries, (dict, list)):
                return exit_error("Query JSON must be an object or an array of objects.")
        except json.JSONDecodeError:
            return exit_error("Query file is not valid JSON.")
        except OSError as e:
            return exit_error(f"Failed to read queries: {e}")

        if not os.path.isdir(args.r):
            return exit_error(f"Response folder not found: {args.r}")

        results = run_queries(db, queries)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        resp_filename = f"response_{STUDENT_ID}_{FIRST_NAME}_{LAST_NAME}_{timestamp}.json"
        resp_path = os.path.join(args.r, resp_filename)

        try:
            with open(resp_path, "w", encoding="utf-8") as f:
                json.dump(results, f, indent=2)
        except OSError as e:
            return exit_error(f"Failed to write response file: {e}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
