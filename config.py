"""Shared settings for the batch prediction pipeline."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "pipeline.db"        # SQLite database file
MODEL_PATH = BASE_DIR / "model.joblib"    # trained model artifact
LOG_PATH = BASE_DIR / "logs" / "batch.log"

FEATURES = ["sepal_length", "sepal_width", "petal_length", "petal_width"]

SCHEDULE_MINUTES = 5                      # how often the scheduler runs the batch job
