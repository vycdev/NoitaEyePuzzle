"""Trace the two missing planted action rows in the sealed EN_c practice bank."""
from itertools import combinations
from pathlib import Path
import random

from gd1404_clock import OUT, ROOT, clock, load, pin, verify, write
from gd1404_gate import take

PORT = ROOT / "results/bankport3_1400_20261118"
FROZEN = ROOT / "results/bank2_1358_20261117/FRESH_FREEZE.json"
SAVED = ROOT / "generated/bp1400"


def cycle_type(row):
    seen = set()
    cycles = []
    for i in range(len(row)):
        length = 0
        while i not in seen:
            seen.add(i)
            i = row[i]
            length += 1
        if length > 1:
            cycles.append(length)
    return tuple(sorted(cycles))


def conjugate(row, x, y):
    changed = list(row)
    changed[x], changed[y] = changed[y], changed[x]
    return tuple(y if value == x else x if value == y else value for value in changed)


def neighbors(rows, pairs, legal):
    return {candidate for row in rows for x, y in pairs
            if legal(candidate := conjugate(row, x, y))} | rows


def universe(n):
    identity = list(range(n))
    yield tuple(identity)
    for i, j, k in combinations(range(n), 3):
        p = identity[:]
        p[i], p[j], p[k] = j, k, i
        yield tuple(p)
        p[i], p[j], p[k] = k, i, j
        yield tuple(p)
    for i, j, k, l in combinations(range(n), 4):
        for (a, b), (c, d) in (((i, j), (k, l)), ((i, k), (j, l)), ((i, l), (j, k))):
            p = identity[:]
            p[a], p[b], p[c], p[d] = b, a, d, c
            yield tuple(p)


def distance(inverted, row):
    return sum(length - 1 for length in cycle_type([inverted[value] for value in row]))


def diagnose():
    start = clock("Stage 4 begin", project_only=True)
    assert load(OUT / "STAGE3.json")["status"] == "SEALED"
    paths = [FROZEN, PORT / "BANK_EN_c.json", PORT / "POOLS_EN_c.json",
             PORT / "PROBE_SEAL_EN_c_PROBE.json", PORT / "REPAIR_EN_c.json",
             PORT / "EN_c_BANK_DIAGNOSIS.json", ROOT / "scripts/b2_1358_banks.cpp",
             ROOT / "scripts/tt1298_search.cpp", ROOT / "scripts/tq1283_common.py",
             ROOT / "scripts/lb1370_run.py", SAVED / "inputs/EN_c.json"]
    case = next(row for row in load(FROZEN)["cases"] if row["tag"] == "EN_c")
    p = load(paths[-1])
    ctx = dict(random=random)
    take("scripts/tq1283_common.py", {"readers", "inverse", "defect", "legal", "keygen",
        "encrypt", "decrypt", "certificate"}, ctx)
    ctx["Path"] = Path
    take("scripts/lb1370_run.py", {"physical", "bankread"}, ctx)
    n, a, readers = p["n"], p["a"], p["readers"]
    truth, _ = ctx["keygen"](case["key_seed"], n, a, "L1249")
    plain = ctx["decrypt"](p["ciphertext"], truth, n)
    assert ctx["certificate"](p, truth, plain)
    assert ctx["physical"](plain, truth, n) == p["ciphertext"]
    expanded = load(PORT / "BANK_EN_c.json")
    pool_specs = [row["output"] for row in load(PORT / "POOLS_EN_c.json")["components"]]
    pool_keys = [load(verify(spec))["key"] for spec in pool_specs]
    assert len(pool_keys) == 6 and all(ctx["legal"](key, n, a) for key in pool_keys)
    probed = load(PORT / "PROBE_SEAL_EN_c_PROBE.json")
    bank = ctx["bankread"](verify(expanded["bank"]))
    final = ctx["bankread"](verify(probed["bank"]))
    missing = [i for i in range(a) if tuple(truth["T"][i]) not in bank[i]]
    assert missing == [i for i in range(a) if tuple(truth["T"][i]) not in final[i]] == [14, 17]
    reference = load(PORT / "EN_c_BANK_DIAGNOSIS.json")
    for phase in ("expanded", "probed"):
        assert reference["coverage"][phase]["missing_letter_indices"] == missing

    pairs = tuple(combinations(range(n), 2))
    legal_universe = sorted(universe(n))
    audits = {}
    union_specs = []
    for i in missing:
        target = tuple(truth["T"][i])
        anchor = (readers[i] - 1) % n
        legal = lambda row: row.index(anchor) not in readers
        assert legal(target)
        bases = [tuple(key["T"][i]) for key in pool_keys]
        eligible_flips = [row for row in legal_universe if legal(row)]
        summaries = []
        for union in expanded["pool_union_banks"]:
            count = union["count"]
            if i == missing[0]:
                union_specs.extend([union["receipt"], union["bank"], union["pool"]])
                values = list(map(int, verify(union["pool"]).read_text().split()))
                expected_pool = [value for key in pool_keys[:count] for row in key["T"] for value in row]
                assert values == [count, *expected_pool]
            base = set(bases[:count])
            assert all(legal(row) for row in base)
            first = neighbors(base, pairs, legal)
            second = neighbors(first, pairs, legal)
            receipt = load(verify(union["receipt"]))
            assert len(second) == receipt["base_counts"][i]
            fallback = i in receipt["degenerate_letters"]
            assert fallback == (len(second) < 20)
            inverted = [ctx["inverse"](row) for row in base]
            eligible = []
            if fallback:
                eligible = [row for row in eligible_flips
                            if any(distance(inv, row) in (0, 2) for inv in inverted)]
            extras = eligible[:1000]
            expected = second | set(extras)
            actual = set(ctx["bankread"](verify(union["bank"]))[i])
            assert expected == actual
            summaries.append(dict(restarts=count, base_rows=len(base), depth1_rows=len(first),
                                  depth2_rows=len(second), fallback_ran=fallback,
                                  fallback_rows=len(extras), fallback_eligible_rows=len(eligible),
                                  planted_fallback_rank=eligible.index(target) + 1 if target in eligible else None,
                                  final_rows=len(expected),
                                  planted_row_in_base=target in base, planted_row_in_depth1=target in first,
                                  planted_row_in_depth2=target in second,
                                  planted_row_in_fallback=target in extras,
                                  planted_row_in_union=target in expected))
        audits[i] = dict(planted_cycle_type=cycle_type(target),
                         pool_row_types=[cycle_type(row) for row in bases],
                         planted_to_pool_defect=[distance(ctx["inverse"](row), target) for row in bases],
                         unions=summaries, post_probe_size=len(final[i]))
    repair = load(PORT / "REPAIR_EN_c.json")
    assert repair["root_status"] == "ROUND_DONE" and repair["status"] == "NOT_NEEDED"
    write(OUT / "STAGE4.json", dict(
        status="PASS", purpose="Diagnosis only on the previously opened EN_c synthetic plant.",
        rows=audits, root_status=repair["root_status"], repair_status=repair["status"],
        planted_key_rebuilt_from_frozen_seed=True, messages_roundtripped=9,
        exact_candidate_sets_reproduced=12, probes_inherit_missing_rows=True,
        inputs=[pin(path) for path in paths] + pool_specs + union_specs + [expanded["bank"], probed["bank"]],
        begin=start, **clock("Stage 4 checkpoint", project_only=True)))


if __name__ == "__main__":
    diagnose()
