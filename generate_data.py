"""Simulate new data arriving: insert N random flower measurements into input_data.

In a real system new rows would come from an app, a form or another service.
Use this to check that each scheduled run picks up only the new rows.

    python generate_data.py --rows 10
"""
import argparse
import random
import sqlite3

from config import DB_PATH, FEATURES

# Realistic ranges (cm) taken from the Iris dataset
RANGES = {
    "sepal_length": (4.3, 7.9),
    "sepal_width": (2.0, 4.4),
    "petal_length": (1.0, 6.9),
    "petal_width": (0.1, 2.5),
}


def add_random_rows(n: int) -> int:
    rows = [tuple(round(random.uniform(*RANGES[f]), 1) for f in FEATURES) for _ in range(n)]
    with sqlite3.connect(DB_PATH) as conn:
        conn.executemany(
            f"INSERT INTO input_data ({', '.join(FEATURES)}) VALUES (?, ?, ?, ?)", rows
        )
    return n


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=10)
    args = parser.parse_args()
    if not DB_PATH.exists():
        raise SystemExit("Database not found. Run `python init_db.py` first.")
    print(f"Inserted {add_random_rows(args.rows)} new rows into input_data")


if __name__ == "__main__":
    main()
