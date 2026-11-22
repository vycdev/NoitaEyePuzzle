"""Pin the Stage 0 inputs and rerun the original step 1590 exhaustive toys."""
import sys
from fm1577_common import awake, read
from sf1593_pins import OUT, PREVIOUS, checkpoint, prepare, start, table
from sf1593_runtime import timed


def main():
    try:
        if "--pin" in sys.argv[1:]:
            checkpoint("STAGE0_START", status="RUNNING", cap_seconds=1200)
            checkpoint("STAGE0_PRECHECK", status="PASS", **prepare())
        pinned = read(OUT / "STAGE0_PRECHECK.json")
        assert pinned["status"] == "PASS"
        end = min(awake()+300, start()["start_awake"]+1200)
        row, toys = timed("original-toys", "toy", end,
                          lambda output, *_: ("cs1590_toys.py", output, table("en", 4), table("en")))
        assert row["status"] == "PASS" and (toys["cases"], toys["impossible"]) == (84, 34)
        original = read(PREVIOUS / "TOYS.json")
        assert toys["rows"] == original["rows"]
        checkpoint("STAGE0", status="PASS", pins="STAGE0_PRECHECK.json", toys=toys, run="RUN_original-toys.json",
                   retained_899=pinned["retained_899"])
    except Exception as err:
        checkpoint("STAGE0", status="STAGE0-FAIL", error=repr(err))
        raise


if __name__ == "__main__":
    main()
