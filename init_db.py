"""Create the database tables and fill input_data with sample rows.

Tables:
  input_data  (id, sepal_length, sepal_width, petal_length, petal_width, created_at)
  predictions (id, prediction, class_name, prediction_timestamp)
              predictions.id = input_data.id of the row that was scored
"""
import argparse
import sqlite3

from sklearn.datasets import load_iris

from config import DB_PATH, FEATURES

SCHEMA = """
CREATE TABLE IF NOT EXISTS input_data (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    sepal_length  REAL NOT NULL,
    sepal_width   REAL NOT NULL,
    petal_length  REAL NOT NULL,
    petal_width   REAL NOT NULL,
    created_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS predictions (
    id                    INTEGER PRIMARY KEY REFERENCES input_data(id),
    prediction            INTEGER NOT NULL,
    class_name            TEXT NOT NULL,
    prediction_timestamp  TEXT NOT NULL
);
"""


def create_tables(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)


def load_sample_data(conn: sqlite3.Connection, n_rows: int) -> int:
    """Insert the first n_rows of Iris (features only, no labels) into input_data."""
    iris = load_iris()
    rows = [tuple(float(v) for v in x) for x in iris.data[:n_rows]]
    conn.executemany(
        f"INSERT INTO input_data ({', '.join(FEATURES)}) VALUES (?, ?, ?, ?)", rows
    )
    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create tables and load sample data")
    parser.add_argument("--rows", type=int, default=150, help="how many Iris rows to load")
    parser.add_argument("--reset", action="store_true", help="delete the database first")
    args = parser.parse_args()

    if args.reset and DB_PATH.exists():
        DB_PATH.unlink()
        print(f"Deleted {DB_PATH.name}")

    with sqlite3.connect(DB_PATH) as conn:
        create_tables(conn)
        already = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
        if already:
            print(f"input_data already has {already} rows, nothing loaded "
                  "(use --reset to start over)")
        else:
            n = load_sample_data(conn, args.rows)
            print(f"Created tables in {DB_PATH.name} and loaded {n} rows into input_data")


if __name__ == "__main__":
    main()
