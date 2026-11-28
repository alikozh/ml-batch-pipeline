#!/bin/bash
# Wrapper for cron: go to the project folder, use the project's venv, run one batch.
cd "$(dirname "$0")" || exit 1
./venv/bin/python batch_predict.py >> logs/cron.log 2>&1
