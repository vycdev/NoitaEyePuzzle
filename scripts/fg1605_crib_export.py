"""Give the unchanged 1601 exporter the two fresh packet paths and frozen cuts."""
import json
import sys

from fg1605_runtime import CUTS, WORK
import sg1601_crib_export as exporter


if __name__ == "__main__":
    known, = map(int, sys.argv[1:])
    exporter.VAULT = WORK
    exporter.WORK = exporter.OUT = WORK / f"rungs/{known}"
    exporter.WORK.mkdir(parents=True, exist_ok=True)
    exporter.CUTS = CUTS[known]
    try:
        print(json.dumps(exporter.export()))
    except Exception:
        raise SystemExit("Fresh crib exporter failed") from None
