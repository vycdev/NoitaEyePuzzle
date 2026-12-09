"""Fresh 48-packet replication on disjoint halves of Kalevala XXV–XLVIII."""

import json
from collections import Counter
from time import perf_counter

from model import inverse, probe, utc, verify
from screen import (ARMS, COUNTS, FIRST_WIDTH, PANELS, book_runes, candidates, dump,
                    load_inputs, make_plant, natural_pairs, summarize)


def run_packet(plant, index, audit):
    records = {arm: {"false": dict.fromkeys(COUNTS, 0), "wire_no_adjacent_repeats": True} for arm in ARMS}
    bank = set(plant.bank)
    back_reset = inverse(plant.reset)
    for j, candidate in enumerate(candidates(plant, index)):
        back_candidate = inverse(candidate)
        for arm, (left, right) in plant.arms.items():
            raw = int(arm.startswith("raw"))
            scored = probe(candidate, plant.reset, left, right, raw, FIRST_WIDTH)
            verify(candidate, back_candidate, plant.reset, back_reset, left, right, raw, FIRST_WIDTH, scored)
            first, second, joint = scored[5]
            legal = all(r in bank for r in scored[0] + scored[1])
            flags = dict(zip(COUNTS, (first, second, joint, legal, first and legal, joint and legal)))
            if j == 0:
                records[arm]["generator"] = flags
            else:
                for key, keep in flags.items():
                    records[arm]["false"][key] += keep
            audit["fixed_candidate_pairs_replayed"] += 1
            audit["fixed_candidate_cells_replayed"] += len(left) + len(right)
            audit["joint_failures_replayed"] += not joint
    audit["full_packet_emissions"] += plant.full_emissions
    return records


def metrics(rows):
    if not rows:
        return None
    report = summarize(rows)
    for arm, result in report.items():
        false = [row["arms"][arm]["false"] for row in rows]
        result["packets_individually_twofold"] = sum(c["first"] > 0 and c["first"] >= 2 * c["joint"] for c in false)
    return report


def main():
    start_utc, start = utc(), perf_counter()
    lengths, trie, depths, _ = load_inputs()
    runes = book_runes("XLVIII")[24:]
    assert len(runes) == 24 and runes[0][0] == "XXV" and runes[-1][0] == "XLVIII"
    audit = Counter()
    rows = []
    missing = []
    for half in (0, 1):
        for i, (rune, text) in enumerate(runes):
            midpoint = len(text) // 2
            half_text = (text[:midpoint] if half == 0 else text[midpoint:]).strip()
            index = 1000 + 24 * half + i
            if not natural_pairs(half_text, lengths[PANELS[0]], lengths[PANELS[1]]):
                missing.append({"source_seed_index": index, "rune": rune, "half": half})
                continue
            plant = make_plant(index, lengths, trie, depths, rune, half_text, width_index=i)
            grades = run_packet(plant, index, audit)
            rows.append({**plant.source, "half": half, "arms": grades})
            print(f"Rune {rune}, half {half + 1}: raw false {grades['raw_true']['false']['first']} → "
                  f"{grades['raw_true']['false']['joint']}; headless "
                  f"{grades['headless_true']['false']['first']} → {grades['headless_true']['false']['joint']}", flush=True)
    main = metrics(rows)
    halves = [metrics([row for row in rows if row["half"] == half]) for half in (0, 1)]
    qualified = (len(rows) == 48 and main["raw_true"]["true_bases"]["joint"] == 48
                 and main["raw_true"]["twofold"] and not main["headless_true"]["twofold"]
                 and all(main[arm]["true_bases"]["first"] == 48 and main[arm]["true_bases"]["joint"] == 0
                         for arm in ("raw_wrong", "headless_wrong")))
    dump("replication.json", {"utc_start": start_utc, "utc_end": utc(), "elapsed_seconds": perf_counter() - start,
                              "completed_packets": len(rows), "ineligible": missing, "qualification": qualified,
                              "summary": main, "halves": halves, "audit": audit, "rows": rows})
    print(json.dumps({"completed_packets": len(rows), "ineligible": missing, "qualification": qualified,
                      "summary": main, "audit": audit}, indent=2))


if __name__ == "__main__":
    main()
