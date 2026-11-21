"""Look for an ambiguous toy that exercises whole-row exclusion clauses."""
from dataclasses import asdict
from random import Random
import sys

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase
from ds1484_checks import banks
from ds1484_packets import encrypt
from rd1572_domains import codes, expand
from rd1572_run import domains
from rd1572_runtime import PYTHON, ROOT, WORK, checkpoint, child, setup
from rd1572_toys import exhaustive_keys, formula_keys
from sc1409_replay_io import read, write


def find():
    seed = 15720933
    rng = Random(seed)
    n, a = 7, 2
    readers = [0, 3]
    legal = banks(n, tuple(readers))
    label = "toy-projection-gap"
    packet = WORK / "inputs" / f"{label}.json"
    root = WORK / "inputs" / f"{label}.root.json"
    for attempt in range(48):
        reset = rng.sample(range(n), n)
        row = list(rng.choice(legal[1]))
        text = [[1, 1, 1, rng.randrange(a), rng.randrange(a)]]
        names = {i: reset[i] for i in rng.sample(range(n), 2)}
        cipher = encrypt(text, reset, [list(range(n)), row], readers)
        case = LayoutCase(n, a, names, {0: list(range(n))}, cipher, text, "-", "-", readers)
        encoded = asdict(case)
        for field in ("names", "moves"):
            encoded[field] = list(encoded[field].items())
        write(packet, encoded)
        roots = toy_root(case)
        write(root, roots)
        report = domains(label)
        domain = report["domain"]
        dropped = sum(entry["excluded_after_arc_units"] for entry in domain["rows"])
        if not dropped:
            continue
        expected = exhaustive_keys(case)
        if len(expected) < 2:
            continue
        with report["retained"].open("rb") as stream:
            for x, counts in enumerate(domain["rows"]):
                available = {expand(code, n) for code in codes(stream, counts["surviving"])}
                assert all(rows[x] in available for _, rows in expected)
        output = WORK / "runs" / f"{label}.audit.json"
        timing = child("toy-projection-gap-audit", 120,
                       [PYTHON, "-B", ROOT / "scripts/rd1572_clause_toy.py", output])
        return dict(seed=seed, attempt=attempt, **read(output), timing=timing,
                    excluded_through_whole_row=dropped, filter=report["files"],
                    rooted=[entry["after_root"] for entry in domain["rows"]],
                    remaining=[entry["surviving"] for entry in domain["rows"]])
    raise AssertionError("No ambiguous toy exercised whole-row exclusions")


def audit(output):
    # This child runs only the SAT comparison. The controller runs native filters.
    from rd1572_worker import local_case

    label = "toy-projection-gap"
    case = local_case(WORK / "inputs" / f"{label}.json")
    root = read(WORK / "inputs" / f"{label}.root.json")
    domain = read(WORK / "runs" / f"{label}.domain.json")
    expected = exhaustive_keys(case)
    assert len(expected) >= 2
    original, _ = formula_keys(case, root)
    pruned, extra = formula_keys(case, root, domain)
    assert original == pruned == expected
    write(output, dict(keys=len(expected), added=extra, texts=len(set(expected.values()))))


if __name__ == "__main__":
    setup()
    if len(sys.argv) > 1:
        audit(sys.argv[1])
    else:
        checkpoint("STAGE1_CLAUSE_TOY_START", status="RUNNING")
        data = find()
        checkpoint("STAGE1_CLAUSE_TOY", status="PASS", **data)
