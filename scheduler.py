"""Run the batch prediction job automatically on a schedule.

    python scheduler.py                    # every 5 minutes (config.SCHEDULE_MINUTES)
    python scheduler.py --minutes 1        # every minute (handy for a quick demo)
    python scheduler.py --simulate 5       # also add 5 new random rows before each run

Stop with Ctrl + C.
"""
import argparse
import time

import schedule

from batch_predict import log, run_batch
from config import SCHEDULE_MINUTES
from generate_data import add_random_rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--minutes", type=int, default=SCHEDULE_MINUTES,
                        help="interval between runs, in minutes")
    parser.add_argument("--simulate", type=int, default=0,
                        help="insert this many new random rows before each run")
    args = parser.parse_args()

    def job() -> None:
        if args.simulate:
            add_random_rows(args.simulate)
            log.info("Simulated %d new rows arriving in input_data", args.simulate)
        run_batch()

    schedule.every(args.minutes).minutes.do(job)
    log.info("Scheduler started: batch job every %d minute(s). Press Ctrl+C to stop.",
             args.minutes)

    job()  # run once right away, then on schedule
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        log.info("Scheduler stopped")


if __name__ == "__main__":
    main()
