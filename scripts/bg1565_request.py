"""Request the published long job and wait only for its acceptance receipt."""
from datetime import datetime, timezone
from pathlib import Path
import time

from bg1565_pins import pushed
from bg1565_runtime import OUT, PYTHON, ROOT, awake, remaining, setup, stage, verify_local, write
from sc1409_replay_io import read

NAME = OUT.name
REQUEST = ROOT / "results/longjob/generated/REQUEST.json"
CURRENT = Path.home() / "eyeloop/longjob/current.json"


def request():
    stage("STAGE4_START", status="RUNNING")
    assert remaining() > 935
    for filename in ("PLAN.md", "PROTOCOL.json", "STAGE1.json", "STAGE3.json"):
        pushed((OUT / filename).relative_to(ROOT))
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    practice = read(OUT / "STAGE3.json")
    assert practice["status"] == "PASS" and practice["resume_verified"]
    verify_local(practice["retained_result"])
    body = dict(name=NAME, step=1565, workers=2, max_hours=18,
                purpose="Compare ciphertext-only trimmed ties and no ties on the same four sealed 360-letter Noita puzzle plants and matched shuffles.",
                command=[str(PYTHON), "-B", "scripts/bg1565_job.py", "--resume"])
    assert not REQUEST.exists()
    REQUEST.parent.mkdir(parents=True, exist_ok=True)
    write(REQUEST, body)
    stage("REQUEST", status="PENDING", request=body)
    deadline = awake() + 900
    while awake() < deadline:
        try:
            accepted = read(CURRENT)
        except (FileNotFoundError, ValueError):
            accepted = {}
        if (accepted.get("name") == NAME and accepted.get("step") == 1565
                and accepted.get("source") == str(ROOT) and accepted.get("clone")):
            assert all(accepted[k] == body[k] for k in ("workers", "max_hours", "command", "purpose"))
            timestamp = datetime.fromtimestamp(accepted["accepted"], timezone.utc).isoformat()
            stage("STAGE4", status="ACCEPTED", accepted_utc=timestamp, accepted=accepted)
            return
        time.sleep(min(15, max(0, deadline - awake())))
    stage("STAGE4", status="PENDING", reason="No matching runner acceptance within 900 awake seconds",
          request_present=REQUEST.exists())


if __name__ == "__main__":
    setup()
    request()
