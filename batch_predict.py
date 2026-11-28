"""Batch prediction job.

1. connects to the database
2. reads input rows that have NOT been scored yet
3. loads the trained model
4. generates predictions
5. writes them into the predictions table

Run once:  python batch_predict.py
Each run only processes new rows, so it is safe to run it again and again.
"""
import logging
import sqlite3
import sys
from datetime import datetime

import joblib
import pandas as pd

from config import DB_PATH, FEATURES, LOG_PATH, MODEL_PATH

LOG_PATH.parent.mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(LOG_PATH), logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger("batch")

# Rows in input_data that have no matching row in predictions yet
NEW_ROWS_QUERY = f"""
SELECT i.id, {', '.join('i.' + f for f in FEATURES)}
FROM input_data AS i
LEFT JOIN predictions AS p ON p.id = i.id
WHERE p.id IS NULL
ORDER BY i.id
"""


def run_batch() -> int:
    """Score all unscored rows. Returns the number of new predictions."""
    log.info("Batch job started")

    if not DB_PATH.exists():
        log.error("Database %s not found. Run `python init_db.py` first.", DB_PATH.name)
        return 0
    if not MODEL_PATH.exists():
        log.error("Model %s not found. Run `python train.py` first.", MODEL_PATH.name)
        return 0

    # 1) connect to the database
    with sqlite3.connect(DB_PATH) as conn:
        # 2) read input data
        df = pd.read_sql_query(NEW_ROWS_QUERY, conn)
        if df.empty:
            log.info("No new rows to score. Batch job finished.")
            return 0
        log.info("Read %d new rows from input_data", len(df))

        # 3) load the trained model
        artifact = joblib.load(MODEL_PATH)
        model, target_names = artifact["model"], artifact["target_names"]

        # 4) generate predictions
        preds = model.predict(df[FEATURES])

        # 5) write results into the predictions table
        ts = datetime.now().isoformat(sep=" ", timespec="seconds")
        rows = [(int(i), int(p), str(target_names[int(p)]), ts) for i, p in zip(df["id"], preds)]
        conn.executemany(
            "INSERT INTO predictions (id, prediction, class_name, prediction_timestamp) "
            "VALUES (?, ?, ?, ?)",
            rows,
        )

    counts = pd.Series([r[2] for r in rows]).value_counts().to_dict()
    log.info("Wrote %d predictions %s. Batch job finished.", len(rows), counts)
    return len(rows)


if __name__ == "__main__":
    run_batch()
