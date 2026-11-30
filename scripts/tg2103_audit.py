"""Compare the original toy audit with the archived JSON representation."""
import json
from unittest.mock import patch

import tg2103_pilot as pilot
from ft1578_runtime import pin, read
from sf2097_oracle import audit
from tg2103_run import OUT, checkpoint, initialize


def archived_format(check):
    return json.loads(json.dumps(audit(check)))


def main():
    initialize()
    old = read(OUT / "STAGE1_ERROR.json")
    checkpoint("STAGE1_ORACLE_FORMAT", status="CORRECTED_COMPARISON", adapter=pin(__file__),
               prior_error=pin(OUT / "STAGE1_ERROR.json") if old else None,
               original_attempt_awake_s=round(old["awake_s"] -
                   read(OUT / "STAGE1_START.json")["awake_s"], 3) if old else 0,
               protocol=pin(pilot.PLAN),
               change="Compare integer-key dictionaries and tuple layouts in their archived JSON form. "
                      "The original audit and composition are frozen. No full-size case ran before this fix.")
    with patch.object(pilot, "audit", archived_format):
        pilot.stage1()


if __name__ == "__main__":
    main()
