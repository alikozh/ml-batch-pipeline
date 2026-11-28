# Batch Prediction Pipeline

A small batch ML system that simulates a real-world prediction pipeline:

1. reads input data from a database,
2. runs a trained ML model on it,
3. stores the predictions back in the database,
4. runs automatically on a schedule.

Model: RandomForest classifier trained on the **Iris** dataset (same task as Practical Task 6).
Database: **SQLite** (a single file, `pipeline.db`, built into Python, so no server is needed).

## Architecture

```
            ┌──────────── pipeline.db (SQLite) ────────────┐
new data ──►│ input_data                     predictions   │
            │ id, sepal_length, ...          id, prediction,│
            │ sepal_width, petal_length,     class_name,   │
            │ petal_width, created_at        prediction_   │
            └──────┬─────────────────────────timestamp ▲───┘
                   │ 1. read unscored rows             │ 4. write results
                   ▼                                   │
             batch_predict.py ── 2. load model.joblib ─┤
                   ▲              3. model.predict()  ─┘
                   │
       scheduler.py (every 5 min)  or  cron
```

Each run scores **only rows that have no prediction yet** (`LEFT JOIN ... WHERE p.id IS NULL`), so the job can run again and again without duplicates.

## Project structure

```
ml-batch-pipeline/
├── config.py          # paths, feature names, schedule interval
├── train.py           # trains the model -> model.joblib
├── model.joblib       # trained model artifact
├── init_db.py         # creates tables, loads sample rows into input_data
├── batch_predict.py   # the batch job: read -> predict -> write
├── scheduler.py       # runs the batch job every N minutes (Python `schedule`)
├── run_batch.sh       # wrapper to run the batch job from cron
├── generate_data.py   # simulates new data arriving in input_data
├── show_results.py    # prints a summary of the database
├── requirements.txt
└── README.md
```

## Database schema

```sql
CREATE TABLE input_data (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    sepal_length  REAL NOT NULL,
    sepal_width   REAL NOT NULL,
    petal_length  REAL NOT NULL,
    petal_width   REAL NOT NULL,
    created_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE predictions (
    id                    INTEGER PRIMARY KEY REFERENCES input_data(id),
    prediction            INTEGER NOT NULL,   -- 0, 1, 2
    class_name            TEXT NOT NULL,      -- setosa / versicolor / virginica
    prediction_timestamp  TEXT NOT NULL
);
```

`predictions.id` is the `id` of the scored row in `input_data`.

## How to run

### 1. Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Train the model and create the database

```bash
python train.py        # -> model.joblib
python init_db.py      # -> pipeline.db with 150 rows in input_data
```

### 3. Run the batch job once

```bash
python batch_predict.py
python show_results.py
```

Run `python batch_predict.py` again: it reports "No new rows to score", because everything is already scored.
Add new data and run it again; only the new rows are processed:

```bash
python generate_data.py --rows 10
python batch_predict.py
```

### 4. Run on a schedule

**Option A: Python scheduler (recommended)**

```bash
python scheduler.py                         # every 5 minutes
python scheduler.py --minutes 1 --simulate 5  # demo: every minute, 5 new rows arrive before each run
```

The job runs once immediately and then on schedule. Stop with `Ctrl + C`. Every run is logged to `logs/batch.log`.

**Option B: cron**

```bash
crontab -e
```

Add this line (replace the path with the full path to your project folder) to run every 5 minutes:

```
*/5 * * * * /full/path/to/ml-batch-pipeline/run_batch.sh
```

Check that it was saved with `crontab -l`. Output goes to `logs/cron.log`. Remove it later with `crontab -e` (delete the line).

> macOS note: cron can't read the Desktop, Documents and Downloads folders unless `/usr/sbin/cron` is given *Full Disk Access* (System Settings → Privacy & Security). The simplest fix is to keep the project directly in your home folder, e.g. `~/ml-batch-pipeline`.

## Check the results

```bash
python show_results.py
```

or query the database directly:

```bash
sqlite3 pipeline.db "SELECT * FROM predictions ORDER BY id DESC LIMIT 5;"
```

`show_results.py` also shows how many rows each scheduled run processed (grouped by `prediction_timestamp`).
