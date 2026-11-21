"""Submit the tested untied Noita puzzle gate and record the runner's acceptance."""
from datetime import datetime, timezone
from pathlib import Path
import time

from bg1565_pins import pushed
from un1567_common import (NAME, OUT, PYTHON, ROOT, awake, begin, checkpoint, free_disk,
                           read, remaining, setup, verify_local, write)

REQUEST = ROOT / "results/longjob/generated/REQUEST.json"
CURRENT = Path.home() / "eyeloop/longjob/current.json"


def request():
    begin("STAGE3", reserve=1000)
    for file in ("PLAN.md", "STAGE0.json", "STAGE2.json"):
        pushed((OUT / file).relative_to(ROOT))
    prior = read(OUT / "STAGE2.json")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert prior["status"] == "PASS" and prior["resume_verified"] and prior["checkout_removed"]
    verify_local(prior["retained_result"])
    request = dict(name=NAME, step=1567, workers=2, max_hours=10,
                   purpose="Test whether untied recovery at 360 supplied letters meets the frozen rule on four sealed synthetic Noita puzzle roots and their matched suffix shuffles.",
                   command=[str(PYTHON), "-B", "scripts/un1567_job.py", "--resume"])
    free_disk()
    assert not REQUEST.exists()
    REQUEST.parent.mkdir(parents=True, exist_ok=True)
    write(REQUEST, request)
    checkpoint("REQUEST", status="PENDING", request=request)
    deadline = awake() + min(900, remaining() - 100)
    while awake() < deadline:
        try:
            accepted = read(CURRENT)
        except (FileNotFoundError, ValueError):
            accepted = {}
        if (accepted.get("name") == NAME and accepted.get("step") == 1567
                and accepted.get("source") == str(ROOT) and accepted.get("clone")):
            assert all(accepted[field] == value for field, value in request.items())
            utc = datetime.fromtimestamp(accepted["accepted"], timezone.utc).isoformat()
            checkpoint("STAGE3", status="ACCEPTED", accepted_utc=utc, accepted=accepted)
            return
        time.sleep(min(15, max(0, deadline - awake())))
    checkpoint("STAGE3", status="PENDING", reason="No matching acceptance in current.json within 900 awake seconds",
               request_present=REQUEST.exists())


if __name__ == "__main__":
    setup()
    request()
