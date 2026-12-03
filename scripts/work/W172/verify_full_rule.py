"""Reproduce the full-rule follow-up's ranks and paired summaries after sealing."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

from verify_receipts import ARMS, BULK, LAWS, OUT, ROOT, digest, verify_reference


def decode_results(tests):
    a = tests["4"]["call"]
    b = tests["8"]["call"]
    if "unknown" in tests["4"] or "unknown" in tests["8"]:
        return "UNKNOWN"
    if a is None or a != b:
        return None
    counts = [reg[str(b)] for reg in tests["8"]["regional_counts"].values()]
    if any(n == 0 or m == 0 for _, n, _, m in counts):
        return "UNKNOWN"
    return b if all(e * m > f * n for e, n, f, m in counts) else None


def check_summaries(seal, result, predictions, truth):
    expected_ranks = {}
    declarations = {}
    for row in predictions:
        identity = row["case"]
        details = truth[identity]
        for width, tests in row["tests"].items():
            if "unknown" in tests:
                raise ValueError(f"Unknown reference comparison {identity} / {width}")
            refs = tests["references"]
            declared = None
            if refs["uniform"]["rank"] <= 20:
                declared = 17 + 17 * int(refs["harmonic"]["rank"] <= 20)
            assert declared == tests["call"]
            for law in LAWS:
                seed = f"W172|fullrule|{identity}|guard{width}"
                expected_ranks[seed, law] = tests["observed"], refs[law]["rank"]
        key = details["alias"], details["arm"], details["index"]
        assert key not in declarations
        declarations[key] = decode_results(row["tests"])
    arms = sorted({arm for _, arm, _ in declarations})
    assert len(arms) == 8 and len(declarations) == seal["layouts_completed"] * 8
    for alias in (17, 34):
        summary = result["summary"][str(alias)]
        for arm in arms:
            outcomes = Counter(value for (a, label, _), value in declarations.items() if a == alias and label == arm)
            target = ARMS.get(arm, 34 if arm.startswith("clock34") else 17)
            expected = outcomes[17] + outcomes[34] if target is None else outcomes[target]
            row = summary["arms"][arm]
            assert row["four_outcomes_full"] == [outcomes[outcome] for outcome in (17, 34, None, "UNKNOWN")]
            assert row["full_success_or_false_flags"] == expected
        for period in (17, 34):
            comparisons = [(declarations[a, f"clock{period}_copies", k] == period, val == period)
                           for (a, arm, k), val in declarations.items()
                           if a == alias and arm == f"clock{period}_E4_only"]
            row = summary["paired_origin_contrasts"][str(period)]
            assert row["paired_layouts"] == len(comparisons)
            assert row["aligned_only_correct"] == comparisons.count((True, False))
            assert row["shifted_only_correct"] == comparisons.count((False, True))
    return expected_ranks


def main():
    clock = perf_counter()
    seal = json.loads((OUT / "full_rule_seal.json").read_text())
    result = json.loads((OUT / "full_rule.json").read_text())
    freeze = json.loads((OUT / "full_rule_freeze.json").read_text())
    protocol = (ROOT / "notes/work/WORK_W172.md").read_text().split("### Follow-up C", 1)[1].split("\n#", 1)[0].strip()
    assert sha256(protocol.encode()).hexdigest() == freeze["protocol_sha256"]
    assert digest(Path(__file__).with_name("full_rule.py")) == freeze["script_sha256"]
    for name, metadata in seal["bulk"].items():
        path = BULK / name
        assert path.stat().st_size == metadata["bytes"] and digest(path) == metadata["sha256"]
    with (BULK / "full_rule_truth.jsonl").open() as stream:
        truth = {item["case"]: item for line in stream for item in json.loads(line)}
    with (BULK / "full_rule_predictions.jsonl").open() as stream:
        predictions = [json.loads(line) for line in stream]
    ranks = check_summaries(seal, result, predictions, truth)
    stats = verify_reference(BULK / "full_rule_integer_references.jsonl", ranks)
    receipt = {"utc": check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip(),
               "seconds": perf_counter() - clock, "paired_layouts": seal["layouts_completed"],
               "script_sha256": digest(Path(__file__)), **stats}
    with (OUT / "full_rule_verification.json").open("x") as stream:
        json.dump(receipt, stream, indent=2)
        stream.write("\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
