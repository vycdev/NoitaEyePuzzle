#!/usr/bin/env python3
"""Certify empty fourth-rank extensions and replay one-observation sensitivity."""

import json
import signal
import time
from pathlib import Path

from screen import OUT, ROOT, cap_expired, input_tapes, raw_choices, sha, utc
from translation import direct_match, members


FIELD = 83
UNIVERSE = (1 << FIELD) - 1


def residue_counts(tapes, drift, path):
    counts = [[0] * FIELD for _ in range(4)]
    for tape, option in zip(tapes, path):
        raw = list(raw_choices(tape, FIELD))[option]
        previous_rank = 0
        previous_cipher = None
        for i, (before_bump, observed) in enumerate(zip(raw, tape)):
            assert (before_bump + (before_bump == previous_cipher)) % FIELD == observed
            previous_cipher = observed
            previous_rank = (before_bump - previous_rank - (drift if i % 4 == 0 else 0)) % FIELD
            counts[i % 4][previous_rank] += 1
    return counts


def masks(counts):
    return [sum(1 << rank for rank, count in enumerate(row) if count) for row in counts]


def single_observation_check(counts):
    """Direct search over additions to one complement, without naming a triple."""
    complements = [UNIVERSE ^ mask for mask in masks(counts)]
    for phase, row in enumerate(counts):
        for rank, count in enumerate(row):
            if count == 1:
                replaced = complements.copy()
                replaced[phase] |= 1 << rank
                if direct_match(replaced, 4, FIELD):
                    return True
    return False


def certify_pattern(counts, triple):
    valid_shifts = [[shift for shift in range(FIELD)
                     if all(not row[(rank - shift) % FIELD] for rank in triple)]
                    for row in counts]
    assert all(valid_shifts)
    alternatives = sorted(set(range(FIELD)) - set(triple))
    costs = [{rank: min((row[(rank - shift) % FIELD], shift) for shift in shifts)
              for rank in alternatives} for row, shifts in zip(counts, valid_shifts)]
    zeros = [[rank for rank in alternatives if not phase[rank][0]] for phase in costs]
    assert not set.intersection(*(set(phase) for phase in zeros))
    minimum, fourth_rank = min((sum(phase[rank][0] for phase in costs), rank) for rank in alternatives)
    assert minimum > 0
    answer = {"triple": triple, "extensions_by_phase": zeros, "min_ignored_observations": minimum}
    if minimum == 1:
        shifts = [phase[fourth_rank][1] for phase in costs]
        skipped_phases = [r for r, phase in enumerate(costs) if phase[fourth_rank][0] == 1]
        assert len(skipped_phases) == 1
        skip_phase = skipped_phases[0]
        skip_rank = (fourth_rank - shifts[skip_phase]) % FIELD
        assert counts[skip_phase][skip_rank] == 1
        union = set()
        for phase, base in enumerate(masks(counts)):
            if phase == skip_phase:
                base ^= 1 << skip_rank
            union.update((rank + shifts[phase]) % FIELD for rank in members(base))
        assert union.isdisjoint([*triple, fourth_rank])
        answer["one_observation_witness"] = {"phase_shifts_from_scalar_inverse": shifts,
                                             "ignored_phase": skip_phase,
                                             "ignored_rank_before_shift": skip_rank,
                                             "fourth_rank": fourth_rank,
                                             "occupied_union_size": len(union)}
    return answer


def analyze(tapes, refined_arm):
    records = []
    for row in refined_arm["triple_catalog"]:
        counts = residue_counts(tapes, row["drift"], row["path"])
        cases = [certify_pattern(counts, entry["omissions"]) for entry in row["witnesses"]]
        replay = single_observation_check(counts)
        assert replay == any(case["min_ignored_observations"] == 1 for case in cases)
        records.append({"drift": row["drift"], "path": row["path"], "patterns": cases,
                        "one_observation_direct_replay": replay})
    return {"paths_checked": len(records), "patterns_certified": sum(len(r["patterns"]) for r in records),
            "paths_admitting_four_after_ignoring_one_observation": sum(r["one_observation_direct_replay"]
                                                                     for r in records),
            "certificates": records}


def main():
    assert __debug__, "Run with assertions enabled."
    previous_stages = ("controls_initial", "controls", "triples", "refinement", "nulls", "ablations")
    receipts = {name: json.loads((OUT / f"{name}.json").read_text()) for name in previous_stages}
    for path, digest in receipts["triples"]["source_sha256"].items():
        assert sha((ROOT / path).read_bytes()) == digest
    refinement = receipts["refinement"]
    assert refinement["status"] == "complete"
    assert all(arm["paths_by_higher_rung"]["4"] == 0 for arm in refinement["arms"].values())
    consumed = sum(receipt["cpu_seconds"] for receipt in receipts.values())
    cpu_budget = min(100, 896 - consumed)
    assert cpu_budget > 0
    start_time, started_utc = time.process_time(), utc()
    signal.signal(signal.SIGPROF, cap_expired)
    signal.setitimer(signal.ITIMER_PROF, cpu_budget)
    arms = {}
    try:
        tapes, framing = input_tapes()
        assert framing == receipts["triples"]["framing"]
        for label, count in (("historical_eight", 8), ("extension_nine", 9)):
            arms[label] = analyze(tapes[:count], refinement["arms"][label])
        status = "complete"
    except TimeoutError:
        status = "UNKNOWN_cpu_cap"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    receipt = {"status": status, "started_utc": started_utc, "finished_utc": utc(),
               "cpu_seconds": round(time.process_time() - start_time, 3), "cpu_cap_seconds": cpu_budget,
               "source_sha256": sha(Path(__file__).read_bytes()), "arms": arms}
    with (OUT / "certificates.json").open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    main()
