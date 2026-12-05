"""Reconstruct physical controls, consolidate certified statuses and bound null rates."""

from collections import Counter
from itertools import chain, product
import sys

from support import GEN, OUT, ROOT, complete_witness, cpu, load, rows, save, sha
from calibrate import as_packet, frames
from packets import PROTECTED, dimensions, flatten

sys.path.append(str(ROOT / "scripts"))
from corpus import NAMES, triangles


def make_physical(template, packet):
    rebuilt = []
    for name, panel in zip(NAMES, packet, strict=True):
        original = template[name]
        shapes = [len(row) for row in original["rows"]]
        rows = [[None] * width for width in shapes]
        assignments = flatten(panel)
        for cell, value in zip(original["trigrams"], assignments, strict=True):
            digits = value // 25, value // 5 % 5, value % 5
            for (r, c), digit in zip(cell["coordinates"], digits, strict=True):
                assert rows[r][c] is None
                rows[r][c] = digit
        assert all(glyph is not None for glyph in chain.from_iterable(rows))
        observed = triangles(rows)
        assert [row["value"] for row in observed] == list(assignments)
        assert [cell["coordinates"] for cell in observed] == [
            cell["coordinates"] for cell in original["trigrams"]
        ]
        groups = [[] for _ in panel]
        for cell in observed:
            groups[cell["row_pair"]].append(cell["value"])
        rebuilt.append(groups)
    return as_packet(rebuilt)


def monotone(frame, other_frame, positive, answer):
    """Reuse a checked witness across equal or nested physical tapes."""
    path = GEN / positive["witness"]
    assert sha(path) == positive["witness_sha256"]
    witness = load(path)
    for key, row in other_frame.items():
        assert key in frame and frame[key][-len(row):] == row
    witness["states"] = {key: witness["states"][key][-(len(word) + 1):]
                         for key, word in other_frame.items()}
    checks = complete_witness(other_frame, witness)
    return {**answer, "status": "SAT", "derived": "checked row suffix", "replay": checks,
            "source": [positive["cutoff"], positive["phase"]],
            "source_witness": positive["witness"]}


def packet_verdict(phases):
    if any(v["status"] == "SAT" for v in phases):
        return "SAT"
    if all(v["status"] == "UNSAT" for v in phases):
        return "UNSAT"
    return "UNKNOWN"


def summarize():
    start = cpu()
    packet_receipt = load(OUT / "packets.json")
    baseline = load(OUT / "screen.json")
    pinned = load(OUT / "eye_replay.json")
    optional = [OUT / f"{name}.json" for name in ("chart_walk_qualification", "chart_walk",
                                               "euler_orbit", "later", "alternate_qualification",
                                               "sealed", "alternate")]
    followups = {p.stem: load(p) for p in optional if p.exists()}
    packet_path = GEN / "masked_packets.json"
    assert sha(packet_path) == packet_receipt["packet_sha256"] == baseline["packet_sha256"]
    template = load(ROOT / "data/derived/messages.json")["messages"]
    expected = tuple(tuple(len(triangles([original["rows"][2 * r],
                                          original["rows"][2 * r + 1]]))
                           for r in range(len(original["rows"]) // 2))
                     for original in (template[name] for name in NAMES))
    packets = {}
    seen = Counter()
    for name, raw in load(packet_path).items():
        packet = as_packet(raw)
        assert dimensions(packet) == expected
        reassembled = make_physical(template, packet)
        assert packet == reassembled
        for panel, key in zip(reassembled, NAMES, strict=True):
            assert list(flatten(panel)[:PROTECTED]) == template[key]["values"][:PROTECTED]
        packets[name] = reassembled
        seen[packet] += 1
    table = {name: frames(packet, (61, 62)) for name, packet in packets.items()}
    secondary_replays = Counter()
    histories_file = GEN / "supplied_histories.json"
    assert sha(histories_file) == packet_receipt["histories_sha256"]
    for name, supplied in load(histories_file).items():
        frame = rows(packets[name], supplied["phase"], supplied["cutoff"])
        assert complete_witness(frame, supplied["witness"]) == supplied["replay"]
        secondary_replays["supplied_raw58"] += 1
    for later_record in followups.get("later", {}).get("records", []):
        if later_record["status"] != "SAT":
            continue
        path = GEN / later_record["witness"]
        assert sha(path) == later_record["witness_sha256"]
        frame = rows(packets[later_record["packet"]], later_record["phase"], later_record["cutoff"])
        assert complete_witness(frame, load(path)) == later_record["replay"]
        secondary_replays[f'late_raw{later_record["cutoff"]}'] += 1
    original = {}
    for trial in baseline["queries"]:
        key = (trial["packet"], trial["cutoff"], trial["phase"])
        assert key not in original
        original[key] = trial
    assert len(original) == 216
    outcomes = original.copy()
    for source in ("sealed", "alternate", "chart_walk"):
        for trial in followups.get(source, {}).get("queries", []):
            key = (trial["packet"], trial["cutoff"], trial["phase"])
            if trial["status"] in ("SAT", "UNSAT"):
                assert outcomes[key]["status"] == "UNKNOWN"
                outcomes[key] = trial

    taken = {}
    for key, trial in outcomes.items():
        if trial["status"] == "SAT" and trial.get("witness"):
            name, cutoff, phase = key
            witness = GEN / trial["witness"]
            assert sha(witness) == trial["witness_sha256"]
            checks = complete_witness(table[name][cutoff, phase], load(witness))
            assert trial["replay"] == checks
            taken[key] = checks
        if trial["status"] == "UNSAT" and trial.get("proof"):
            proof = GEN / trial["proof"]
            assert sha(proof) == trial["proof_sha256"]
            assert trial["replay"]["status"] == "UNSAT" and trial["replay"]["additions"] > 0

    for name, packet_table in table.items():
        for phase in range(3):
            lower_key, upper_key = (name, 61, phase), (name, 62, phase)
            if lower_key not in outcomes:
                continue
            earlier, later = outcomes[lower_key], outcomes[upper_key]
            old_frame, new_frame = packet_table[61, phase], packet_table[62, phase]
            assert all(old_frame[key][-len(word):] == word for key, word in new_frame.items())
            if earlier["status"] == "SAT" and later["status"] == "UNKNOWN":
                outcomes[upper_key] = monotone(old_frame, new_frame, earlier, later)
            if later["status"] == "SAT" and earlier["status"] == "UNKNOWN" and new_frame == old_frame:
                outcomes[lower_key] = monotone(new_frame, old_frame, later, earlier)
            if later["status"] == "UNSAT" and earlier["status"] == "UNKNOWN":
                outcomes[lower_key] = {**earlier, "status": "UNSAT", "derived": "checked suffix UNSAT"}
            if earlier["status"] == "UNSAT" and later["status"] == "UNKNOWN" and new_frame == old_frame:
                outcomes[upper_key] = {**later, "status": "UNSAT", "derived": "identical checked tape"}
            assert not (outcomes[lower_key]["status"] == "SAT"
                        and outcomes[upper_key]["status"] == "UNSAT")

    rates = {}
    selections = {}
    for arm, n in (("hist", 16), ("euler", 16), ("positive", 8)):
        rates[arm] = {}
        cutoffs = (61, 62) if n == 16 else (62,)
        by_cutoff = {}
        for cutoff in cutoffs:
            selected = {
                name: packet_verdict([outcomes[name, cutoff, phase] for phase in range(3)])
                for i in range(n) for name in (f"{arm}_{i:02}",)
            }
            counts = Counter(selected.values())
            by_cutoff[cutoff] = selected
            rates[arm][cutoff] = {"hit": counts["SAT"], "miss": counts["UNSAT"],
                                  "unknown": counts["UNKNOWN"],
                                  "finite_hit_range": [counts["SAT"], n - counts["UNSAT"]]}
            if n == 16:
                rates[arm][cutoff]["inclusive_tail_numerators_over_17"] = [
                    1 + counts["SAT"], 1 + n - counts["UNSAT"]
                ]
            selections[f"{arm}_{cutoff}"] = selected
        if n == 16:
            pairs = Counter(f"{a}/{b}" for a, b in zip(by_cutoff[61].values(),
                                                      by_cutoff[62].values(), strict=True))
            rates[arm]["boundary_pair_counts"] = dict(pairs)
            rates[arm]["admission_increase_bounds"] = [
                pairs["UNSAT/SAT"], sum(n for pair, n in pairs.items()
                                        if not pair.startswith("SAT/") and not pair.endswith("/UNSAT"))
            ]
    eye_complete = len(pinned["proofs"]) == 3 and all(r["status"] == "UNSAT" for r in pinned["proofs"])
    if any(rates[arm][62]["hit"] >= 2 for arm in ("hist", "euler")):
        verdict = "NOTHING"
    elif eye_complete and rates["positive"][62]["hit"] == 8 and all(
        rates[arm][62]["finite_hit_range"][1] <= 1 for arm in ("hist", "euler")
    ):
        verdict = "SIGNAL"
    else:
        verdict = "UNCLEAR"
    result = {
        "verdict": verdict, "rates": {arm: {str(key): value for key, value in metrics.items()}
                                      for arm, metrics in rates.items()},
        "final_packet_status": selections,
        "eye_replay_complete": eye_complete, "physically_rebuilt_packets": len(packets),
        "duplicate_full_packets": len(packets) - len(seen), "secondary_witness_replays": secondary_replays,
        "physically_rebuilt_cells": sum(len(flatten(panel)) for p in packets.values() for panel in p),
        "independently_replayed_witnesses": len(taken), "phase_outcomes": [
            {"packet": name, "cutoff": cutoff, "phase": phase, **trial}
            for (name, cutoff, phase), trial in outcomes.items()
        ],
    }
    result["cpu_seconds"] = cpu() - start
    result["total_recorded_cpu_seconds"] = (result["cpu_seconds"] + baseline["cpu_seconds"]
                                           + pinned["cpu_seconds"] + packet_receipt["cpu_seconds"]
                                           + sum(r["cpu_seconds"] for r in followups.values()))
    assert result["total_recorded_cpu_seconds"] < 4200
    save(OUT / "summary.json", result)
    minimal = {k: v for k, v in result.items() if k != "phase_outcomes"}
    print(minimal)


if __name__ == "__main__":
    summarize()
