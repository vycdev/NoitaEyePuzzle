"""Audit and inventory only the generated step 1822 files."""
import stat

from fs1822_run import OUT, WORK, checked, checkpoint
from ft1578_runtime import ROOT, pin, read

SCRATCH_LIMIT = 1 << 30
DERIVED = {".npz", ".prefix", ".jsonl"}


def inventory():
    locked = {}
    for label in ("FRESH", "FOLLOWUP"):
        intake = read(OUT / f"{label}_INPUTS.json")
        if intake is not None:
            for spec in [*intake["answers"].values(), intake["seed_commitment"]]:
                locked[ROOT / spec["path"]] = spec
    regular, private = [], []
    for path in sorted(WORK.rglob("*")):
        assert not path.is_symlink(), path
        if not path.is_file():
            continue
        if not stat.S_IMODE(path.stat().st_mode):
            spec = locked.get(path)
            private.append(dict(spec, locked=True) if spec else
                           dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size, locked=True))
        else:
            regular.append(pin(path))
    return regular, private


def close():
    audited = []
    for stage in (0, 1, 2, 3):
        receipt = read(OUT / f"STAGE{stage}.json")
        if not receipt:
            continue
        decisions = [row["decision"] for row in receipt.get("cases", {}).values()] if stage > 1 else (
            [receipt["decision"]] if stage == 1 else [receipt["matched_shuffle"]])
        for decision in decisions:
            data = checked(decision["input"])
            packet = data["packet"]
            assert sum(x is not None for row in packet["crib"] for x in row) == (720 if stage > 1 else 840)
            timing = decision["timing"]
            assert timing["reaped"] and timing["peak_sampled_threads"] == 1 and timing["cpu_seconds"] <= 1500
            if decision["witness"]:
                from fs1795_reader import certify
                assert certify(packet, checked(decision["witness"]))["messages"] == 9
            if decision["status"] == "PROVED_KEYLESS":
                assert checked(decision["output"])["proof"] and not decision["witness"]
            audited.append(dict(input=decision["input"], status=decision["status"], cpu=timing["cpu_seconds"]))
    checkpoint("POSTCHECK", status="PASS", decisions=audited)
    regular, private = inventory()
    total = sum(spec["bytes"] for spec in regular + private)
    removed = []
    if total > SCRATCH_LIMIT:
        ordered = sorted(regular, key=lambda spec: spec["bytes"], reverse=True)
        for spec in ordered:
            path = ROOT / spec["path"]
            if path.suffix in DERIVED or path.is_relative_to(WORK / "tmp"):
                if total <= SCRATCH_LIMIT:
                    break
                path.unlink()
                total -= spec["bytes"]
                removed.append(spec)
    retained = [spec for spec in regular if spec not in removed] + private
    checkpoint("RETENTION", status="KEPT", bytes=total, files=retained, removed=removed,
               kept="The 720-letter inputs, frozen reader and native assets, opened replay evidence, "
                    "CPU timings, decisions and witnesses. Any follow-up evaluator files remain locked.")


if __name__ == "__main__":
    close()
