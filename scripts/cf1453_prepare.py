"""Run the timed pin audit and record its stage checkpoint."""
import sys

from cf1453_watch import WORK, Job, PYTHON, checkpoint, setup, solo
from sc1409_replay_io import read


def main():
    setup()
    checkpoint("STAGE0_START", status="VERIFYING")
    try:
        timing = solo(Job("preflight", 420, lambda _: [PYTHON, "-B", "scripts/cf1453_data.py"]))
        if timing["returncode"]:
            raise ValueError("Pin audit watchdog stopped the child")
        result = read(WORK / "outputs" / "preflight.json")
        checkpoint("STAGE0", child=timing, **result)
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        checkpoint("STAGE0", status="STOP", error=str(error))
        sys.exit(1)


if __name__ == "__main__":
    main()
