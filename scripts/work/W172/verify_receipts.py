"""Verify the frozen W172 receipts from stored integer counts."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W172"
BULK = ROOT / "generated/work_W172"
WIDTHS = (4, 8)
LAWS = ("uniform", "harmonic")
ARMS = {"clock17_copies": 17, "clock34_copies": 34, "copy_only": None, "neither": None}


def digest(path):
    with path.open("rb") as stream:
        hashed = sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hashed.update(block)
    return hashed.hexdigest()


def score_from_counts(row, law):
    e17, n17, e, n = row["17"]
    e34, n34, f, m = row["34"]
    assert (e, n) == (f, m)
    assert 0 <= e34 <= e17 <= e <= n and n > n17 > n34 > 0
    assert e34 <= n34 and e17 - e34 <= n17 - n34 and e - e17 <= n - n17
    if law == "uniform":
        matched, pairs = (e34, n34) if e34 * n17 > e17 * n34 else (e17, n17)
        return matched * n - e * pairs, pairs * n
    return e34 * n17 - e17 * n34, n34 * (n17 - n34)


def verify_reference(path, expected):
    total = 0
    row_keys = set()
    with path.open() as stream:
        for line in stream:
            row = json.loads(line)
            law = row["law"]
            key = row["seed"], law
            assert key not in row_keys
            row_keys.add(key)
            expected_counts, expected_rank = expected[key]
            assert row["observed"] == expected_counts
            assert len(row["counts"]) == 399
            x, y = score_from_counts(expected_counts, law)
            obtained = 1
            for counts in row["counts"]:
                if law == "harmonic":
                    assert counts["17"] == expected_counts["17"]
                assert all(counts[str(period)][1::2] == expected_counts[str(period)][1::2] for period in (17, 34))
                v, w = score_from_counts(counts, law)
                obtained += v * y >= x * w
            assert obtained == row["rank"] == expected_rank
            total += len(row["counts"])
    assert row_keys == set(expected)
    return {"reference_batches": len(row_keys), "draws_ranked": total}


def collect(rows, eye=False):
    expected_ranks = {}
    classified = {}
    for row in rows:
        for width in WIDTHS:
            result = row["tests"][str(width)]
            reference = result.get("references")
            if reference is None:
                assert "unknown" in result and result["call"] is None
                assert not eye
                raise ValueError(f"Synthetic case lacks complete ranks for {row['case']}")
            rank = {key: reference[key]["rank"] for key in LAWS}
            score = None
            if rank["uniform"] <= 20:
                score = 34 if rank["harmonic"] <= 20 else 17
            assert result["call"] == score
            classified[row["case"], width] = score
            seed = f"W172|main|{row['case']}|guard{width}"
            for law in LAWS:
                expected_ranks[seed, law] = result["observed"], rank[law]
    return classified, expected_ranks


def independently_qualify(rows, calls, synthetic):
    assert len({row["case"] for row in rows}) == len(rows) == 256
    aliases = Counter()
    for alias in (17, 34):
        counts = {arm: Counter(calls[row["case"], 8] for row in rows
                               if row["alias"] == alias and row["arm"] == arm) for arm in ARMS}
        assert all(sum(count.values()) == 32 for count in counts.values())
        passed = True
        for arm, truth in ARMS.items():
            right = counts[arm][truth]
            passed &= right >= (30 if truth is None else 24)
            summary = synthetic["summary"][str(alias)]["8"]["arms"][arm]
            assert summary["calls_17_34_abstain"] == [counts[arm][label] for label in (17, 34, None)]
        aliases[alias] = passed
    return all(aliases.values())


def eye_verdict(eye, calls, qualification):
    if not qualification:
        return "UNCLEAR"
    call = calls["Eye", 8]
    if call is None or call != calls["Eye", 4]:
        return "NOTHING"
    rows = (counts[str(call)] for counts in eye["tests"]["8"]["regional_counts"].values())
    return "SIGNAL" if all(a * n > b * m for a, m, b, n in rows) else "NOTHING"


def main():
    clock = perf_counter()
    seal = json.loads((OUT / "synthetic_seal.json").read_text())
    synthetic = json.loads((OUT / "synthetic.json").read_text())
    eye = json.loads((OUT / "eye.json").read_text())
    for name, expected in seal["files_sha256"].items():
        path = BULK / f"main_{name}.jsonl"
        assert digest(path) == expected and path.stat().st_size == seal["files_bytes"][name]
    for name, meta in eye["bulk"].items():
        path = BULK / name
        assert digest(path) == meta["sha256"] and path.stat().st_size == meta["bytes"]
    calls, expected = collect(synthetic["rows"])
    verify_main = verify_reference(BULK / "main_integer_references.jsonl", expected)
    qualification = independently_qualify(synthetic["rows"], calls, synthetic)
    assert qualification == synthetic["qualifies"]
    eye_calls, expected = collect([dict(case="Eye", tests=eye["tests"])], eye=True)
    verify_eye = verify_reference(BULK / "eye_integer_references.jsonl", expected)
    verdict = eye_verdict(eye, eye_calls, qualification)
    assert verdict == eye["verdict"]
    raw_bytes = (BULK / "eye_shuffled_packets.bin").stat().st_size
    assert raw_bytes == verify_eye["draws_ranked"] * 1027
    receipt = {"utc": check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip(),
               "seconds": perf_counter() - clock, "synthetic": verify_main, "eye": verify_eye,
               "qualification": qualification, "verdict": verdict, "script_sha256": digest(Path(__file__))}
    with (OUT / "verification.json").open("x") as stream:
        json.dump(receipt, stream, indent=2)
        stream.write("\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
