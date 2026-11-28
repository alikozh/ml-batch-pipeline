"""Print a quick summary of what is in the database."""
import sqlite3

import pandas as pd

from config import DB_PATH

with sqlite3.connect(DB_PATH) as conn:
    n_input = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    n_pred = conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
    print(f"input_data: {n_input} rows | predictions: {n_pred} rows | "
          f"waiting: {n_input - n_pred}\n")

    print("Predictions per batch run:")
    print(pd.read_sql_query(
        "SELECT prediction_timestamp, COUNT(*) AS n_rows FROM predictions "
        "GROUP BY prediction_timestamp ORDER BY prediction_timestamp", conn
    ).to_string(index=False), "\n")

    print("Latest 10 predictions:")
    print(pd.read_sql_query(
        "SELECT p.id, i.sepal_length, i.sepal_width, i.petal_length, i.petal_width, "
        "p.prediction, p.class_name, p.prediction_timestamp "
        "FROM predictions p JOIN input_data i ON i.id = p.id "
        "ORDER BY p.id DESC LIMIT 10", conn
    ).to_string(index=False))
