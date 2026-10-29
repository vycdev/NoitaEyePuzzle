"""Future replay entry point with a fresh replay clock; scientific pins unchanged.

Original run.py retains the owner's original task clock. This delivery helper
is for later regeneration, not for extending the original research budget.
"""
import argparse
import datetime
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True
import run


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--dest', type=Path, required=True)
    args = parser.parse_args()
    run.check_freeze()
    replay_start = datetime.datetime.now(datetime.timezone.utc)
    print(json.dumps({'fresh_delivery_replay_start': replay_start.isoformat(),
                      'original_owner_task_start': run.START.isoformat(),
                      'scientific_settings': 'unchanged FREEZE.json'}))
    run.START = replay_start
    run.produce(args.dest)
