"""Dispatch a single puzzle reader behind the pre-exec footprint cap."""
from pathlib import Path
import sys

import sd1786_rule as rules

rules.WORK = Path(__file__).resolve().parents[1] / "generated/portsym_1792"
rules.ASSETS = rules.WORK / "assets"

import sd1786_worker as sound


def main(limit, action, *args):
    if action in {"evidence", "audit-evidence", "evidence-read"}:
        from sh1723_guarded_worker import check_limit, worker
        from ps1792_evidence import dispatch

        worker.ASSETS = rules.ASSETS
        check_limit(limit)
        return dispatch(action, *args)
    return sound.main(limit, action, *args)


if __name__ == "__main__":
    cap, phase, *params = sys.argv[1:]
    assert int(cap) == 5 * (1 << 30)
    main(int(cap), phase, *params)
