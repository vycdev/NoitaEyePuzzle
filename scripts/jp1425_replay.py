"""Replay DOMAIN43's pinned unknown-name root counts with its existing build."""
from statistics import median

from jp1425_runtime import ROOT, WORK, begin, checkpoint, load, timed
from lb1394_common import verify_pin

PRIOR = ROOT / "results/domain43_1424_20261118"
BUILD = ROOT / "generated/dm1424"
CASES = {"1315001": (43, 288533), "1315004": (43, 316115.5), "1389_fi1": (29, 370)}


def replay():
    begin("STAGE0")
    baseline = load(PRIOR / "STAGE0.json")
    roots = {}
    for case, (deck, expected) in CASES.items():
        old = baseline["roots"][case]
        spec = baseline["builds"][f"fast{deck}"]["root"]
        binary = ROOT / verify_pin(spec)["path"]
        inputs = ROOT / verify_pin(old["input"])["path"]
        output = WORK / "runs" / f"baseline_{case}.json"
        child = timed(f"baseline_{case}", [binary, inputs, output], 100)
        if child["watchdog"] is not None:
            raise RuntimeError(f"Baseline {case} watchdog: {child['watchdog']}")
        data = load(output)
        measured = median(data["rows"][1:])
        matches = (data["rows"] == old["rows"] and
                   data["catalogue"] == old["catalogue"] and measured == expected
                   and data["truth_survives"] and data["nodes"] == 0)
        roots[case] = dict(deck=deck, median=measured, expected_median=expected,
                           rows=data["rows"], matches=matches, binary=spec,
                           input=old["input"], child=child)
        if not matches:
            checkpoint("STAGE0", status="MISMATCH", cases=roots)
            raise SystemExit(f"Baseline mismatch: {case}")
    checkpoint("STAGE0", status="PASS", cases=roots)


if __name__ == "__main__":
    replay()
