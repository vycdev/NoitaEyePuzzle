"""Check ROWSHARE's opened receipts and independent crib controls."""
from pathlib import Path

import rs1752_run as job


def archives():
    count = 0
    for cards in (7, 9):
        path = job.HISTORY / f"STAGE2_SEAL_{cards}.json"
        for row in job.r.read(path)["outputs"]:
            for field in ("input", "answer", "output"):
                if row[field]:
                    job.r.verify(row[field])
                    count += 1
    return count


def cribs(end):
    records = []
    for slug in ("5-00", "6-04"):
        path = job.WORK / "tiny-input" / f"{slug}.json"
        data = job.r.read(path)
        oracle = job.OLD / "controls" / f"{slug}.brute.bin"
        keys = list(job.d.keys(data, oracle))
        assert len(keys) > 1
        sample = job.d.witness(data, *keys[0])["plaintext"]
        for design in ("prefix", "sparse"):
            crib = [[(x if (t < 2 if design == "prefix" else t == 2) else None)
                     for t, x in enumerate(body)] for body in sample]
            expected = set()
            for key in keys:
                observed = job.d.witness(data, *key)["plaintext"]
                if all(x is None or x == y for left, right in zip(crib, observed, strict=True)
                       for x, y in zip(left, right, strict=True)):
                    expected.add(key)
            assert expected
            label = f"{slug}-{design}"
            target = job.WORK / "tiny-input" / f"{label}.crib.json"
            job.r.write(target, crib)
            receipt = job.run_case(dict(label=label, input=job.r.pin(path), cards=data["n"]),
                                   20, end, "native", "audit", target)
            actual = set(job.d.keys(data, job.d.path(receipt["output"])))
            assert receipt["status"] == "COMPLETE" and actual == expected, label
            records.append(dict(case=receipt, expected_keys=len(expected), crib=job.r.pin(target)))
    return records


def pins_for_opened(paths):
    """Verify pins for task-owned receipts, leaving closed answer contents alone."""
    recorded = {}
    nchecks = 0

    def walk(value):
        nonlocal nchecks
        if isinstance(value, list):
            for item in value:
                walk(item)
        elif isinstance(value, dict):
            if {"path", "bytes", "sha256"} <= value.keys():
                path = Path(value["path"])
                if "sealed" in path.parts:
                    return
                if path not in recorded:
                    recorded[path] = job.r.verify(value)
                    nchecks += 1
                else:
                    assert all(value[k] == recorded[path][k] for k in ("bytes", "sha256")), str(path)
            else:
                for item in value.values():
                    walk(item)

    for name in paths:
        receipt = job.r.read(job.OUT / f"{name}.json")
        if receipt is not None:
            walk(receipt)
    return nchecks


def main():
    job.r.environment(job.WORK / "cache")
    end = job.stage("AUDIT")
    named = ("STAGE0", "BAKEOFF", "TINY", "STAGE1", "FREEZE", "STAGE2",
             "STAGE3", "FALLBACK", "FIT", "DECISION")
    job.record("AUDIT", "PASS", prior_pins=archives(), receipt_pins=pins_for_opened(named),
               crib_oracles=cribs(end))


if __name__ == "__main__":
    main()
