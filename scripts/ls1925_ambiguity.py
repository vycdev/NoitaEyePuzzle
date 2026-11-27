"""Count one-row support alternatives from a frozen, equivalent unused-row witness."""

from collections import Counter
import hashlib
from itertools import combinations
import json
from math import comb
import sys
from time import process_time

from cd1917_intake import ROOT, audit, awake, pin, read, support
from dw1923_run import verified
from ls1925_run import OLD_FREEZE, PILOT, ambiguity_setup, checkpoint, frozen_trial, receipt, verified_freeze


def prove():
    start_cpu = process_time()
    freeze = verified_freeze()
    deadline = read(receipt("STAGE2_START"))["awake_deadline"]
    row, (packet, _, reset, policy) = ambiguity_setup()
    assert row == freeze["ambiguity"]["row"] and all(glyph == -1 for glyph in reset)
    replay = read(receipt("REPLAYS"))["runs"]["FA-360_all"]["seal"]
    witness_path = verified(replay["witnesses"])
    key, = [json.loads(line) for line in witness_path.read_text().splitlines()]
    uses = sum(line.count(row) for line in key["plaintext"])
    assert uses == 0
    assert all(mode != 0 or support(move) == moved
               for move, (mode, moved) in zip(key["T"], policy, strict=True))
    assert audit(packet, key)["messages"] == 9

    # Each sorted tuple is a distinct support. Its canonical move is one cycle
    # on those positions, so it fixes every other position. The empty set uses
    # identity. The witnessed text never applies the replaced row.
    digest = hashlib.sha256()
    counts = Counter()
    samples = {}
    n = packet["n"]
    for width in (0, 2, 3, 4):
        for moved in combinations(range(n), width):
            cycle = moved[1:] + moved[:1]
            assert all(p != q for p, q in zip(moved, cycle, strict=True))
            digest.update(bytes((width, *moved)))
            counts[width] += 1
            if counts[width] == 1 or counts[width] == comb(n, width):
                move = list(range(n))
                for p, q in zip(moved, cycle, strict=True):
                    move[p] = q
                assert support(move) == list(moved)
                alternate = key["T"][:]
                alternate[row] = move
                assert audit(packet, key | {"T": alternate})["messages"] == 9
                samples[str(width)] = samples.get(str(width), []) + [list(moved)]
            if counts[width] % 65_536 == 0 and awake() >= deadline:
                raise TimeoutError("Stage 2 support enumeration")
        assert counts[width] == comb(n, width)
    assert awake() < deadline
    total = sum(counts.values())
    checkpoint("AMBIGUITY_PROOF", status="SCANNED", row=row, total_sets=total,
               counted_sets=total, consistent=total, counts_by_width=dict(counts), row_uses_in_witness=uses,
               support_enumeration_sha256=digest.hexdigest(), replay_sample_sets=samples,
               witness=pin(witness_path), source=pin(ROOT / "scripts/ls1925_ambiguity.py"),
               cpu_seconds=round(process_time() - start_cpu, 6),
               reason="A sealed all-set reading never applies this row; each listed support has a legal cycle.")


def close_pilot():
    freeze = verified_freeze()
    deadline = read(receipt("STAGE2_START"))["awake_deadline"]
    assert awake() < deadline
    baseline = read(receipt("STAGE0"))["runs"]
    outcomes = {}
    for k in PILOT:
        label = f"pilot_FA-360_k{k}"
        result = read(receipt(label))
        spec = freeze["frozen_cases"][label]
        assert result["seal"]["wire"] == spec["wire"]
        assert result["seal"]["cpu_cap_seconds"] == spec["budget_cpu_seconds"]
        assert result["nogood_audit"]["violated_by_reference"] == 0
        outcomes[k] = result
    passed = [k for k, entry in outcomes.items() if entry["grade"]["status"] == "READ"]
    capped = [k for k in passed if
              baseline.get(f"base_FA-360_k{k}", {}).get("grade", {}).get("status") == "CAPPED"]
    extra_baseline = {}
    if not capped:
        for k in sorted(set(passed) & {10, 13}):
            label = f"extra_base_FA-360_k{k}"
            extra_baseline[k] = frozen_trial(label, freeze, deadline, verified(read(OLD_FREEZE)["binary"]))
            if extra_baseline[k]["grade"]["status"] == "CAPPED":
                capped.append(k)
    ambiguity = read(receipt("AMBIGUITY_PROOF"))
    checkpoint("STAGE2", status="OPEN" if capped else "CLOSED", ladder=outcomes,
               matched_old_caps=capped, extra_baseline=extra_baseline, ambiguity=ambiguity,
               highest_reading_k=max(passed, default=None),
               ambiguity_path="Exact unused-row enumeration replaced repeated solver calls after pinning the same inputs.")


if __name__ == "__main__":
    {"prove": prove, "close": close_pilot}[sys.argv[1]]()
