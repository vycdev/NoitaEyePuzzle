"""Replay step 1580 using its read-only local pin copies."""
from fm1577_common import read, write
from wl1585_runtime import ARCHIVE, OLD, WORK, begin, launch, setup, stamp


def main():
    setup()
    begin("STAGE0")
    layouts = {row["id"]: row["readers"] for row in read(ARCHIVE / "LAYOUTS.json")}
    packet = WORK / "packets/en0-true.json"
    write(packet, read(OLD / "inputs/en0.json") | {"sites": layouts["stride-01"]})
    en0, pins = (WORK / "runs" / f"{name}.json" for name in ("assume", "pins"))
    runs = launch([("assume", 210, "wl1585_assume.py",
                    [packet, OLD / "answers/en0.json"], en0),
                   ("pins", 210, "wl1585_pins.py", [], pins)])
    print("Stage zero checks completed", flush=True)
    passed = all(row["status"] == "PASS" for row in runs)
    stamp("STAGE0", status="PASS" if passed else "STAGE0-FAIL", timings=runs,
          en0=read(en0) if en0.exists() else None,
          pins=read(pins) if pins.exists() else None)
    return passed


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
