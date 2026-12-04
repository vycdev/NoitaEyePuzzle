"""Check cropped calls and the joined-I spelling at the five fixed forks."""

import json
import random
import re
from collections import Counter
from itertools import combinations
from string import ascii_uppercase
from time import perf_counter

from scripts.work.W249.replay import checked_scan, conflicting_pairs, physical_corpus
from scripts.work.W249.screen import (FORKS, OUT, PANELS, Template, append_fill, csv_corpus, display_slot,
                                      injective_bindings, source_templates, templates)


def with_boundary_collapse(variants):
    compact = variants[1]
    joined = tuple(re.sub(r"(.)\1+", r"\1", compact.prefix + arm) for arm in compact.arms)
    assert all(arm.startswith(compact.prefix) for arm in joined)
    changed = Template("joined_collapse", compact.prefix, tuple(word[len(compact.prefix):] for word in joined))
    return variants + (changed,)


def trailing_windows(variants):
    return tuple(Template(f"{v.spacing}/{width}", v.prefix[-width:], v.arms)
                 for v in variants for width in range(1, len(v.prefix) + 1))


def practice(variants):
    rng = random.Random(202612046249)
    crops = trailing_windows(variants)
    outcomes = []
    for template in variants:
        for fork in (5, 9):
            for _ in range(4):
                symbols = ascii_uppercase + " "
                ordered = rng.sample(range(83), 83)
                chart = dict(zip(symbols, ordered[:len(symbols)]))
                pool = ordered[len(symbols):]
                roles = rng.sample(range(9), 4)
                prefix = template.prefix[-fork:]
                packet = [append_fill(rng, (pool[i],), pool, 64) for i in range(9)]
                for j, panel in enumerate(roles):
                    text = prefix + template.arms[j % 2]
                    encoded = tuple(chart[c] for c in text)
                    inverse = {v: c for c, v in chart.items()}
                    assert "".join(inverse[v] for v in encoded) == text
                    packet[panel] = append_fill(rng, encoded, pool, 64)
                _, fits, good = checked_scan(tuple(packet), crops)
                assert len(good) == 2 and any(slot.spacing == f"{template.spacing}/{fork}" for slot in fits
                                              if fits[slot].status == "hit")
                panel = roles[-1]
                corrupt_at = rng.choice([fork + i for i, c in enumerate(template.arms[1]) if i > 0 and c in prefix])
                row = packet[panel]
                new_value = next(v for v in pool if v not in row[corrupt_at - 1:corrupt_at + 2])
                packet[panel] = row[:corrupt_at] + (new_value,) + row[corrupt_at + 1:]
                _, _, bad = checked_scan(tuple(packet), crops)
                assert len(bad) == 1
                outcomes.append({"spacing": template.spacing, "fork": fork, "split": len(good), "fault": len(bad)})
    return outcomes


def arm_compatibility(variants, bodies, physical, depths):
    """Necessary suffix-only compatibility under even an independent chart per leg."""
    observations = []
    for fork in FORKS:
        eligible = {i for pair, at in depths.items() if at == fork for i in pair}
        for variant in variants:
            for arm, text in enumerate(variant.arms):
                for panel in sorted(eligible):
                    body = bodies[panel][fork:fork + len(text)]
                    cells = physical[panel][fork:fork + len(text)]
                    assert len(body) == len(text) and body == cells
                    exists = injective_bindings(zip(text, body)) is not None
                    assert exists == (not conflicting_pairs(tuple(zip(text, cells))))
                    observations.append({"spacing": variant.spacing, "fork": fork, "panel": PANELS[panel],
                                         "arm": arm, "compatible": exists})
    return observations


def main():
    begin = perf_counter()
    original, _ = source_templates()
    variants = with_boundary_collapse(original)
    controls = practice(variants)
    records = csv_corpus()
    primary = json.loads(OUT.read_text(encoding="utf-8"))
    bodies = tuple(tuple(int(r["value"]) for r in panel[1:]) for panel in records)
    rebuilt = tuple(tuple(r["value"] for r in panel[1:]) for panel in physical_corpus(records))
    depths, placements, selected = checked_scan(bodies, trailing_windows(variants), rebuilt)
    status_by_fork = {}
    for fork in FORKS:
        subset = [(slot, trial) for slot, trial in placements.items() if slot.fork == fork]
        possible = sum(all(sum(c in t.prefix for c in text) >= 4 for text in t.arms)
                       for t in trailing_windows(variants) if len(t.prefix) <= fork)
        status_by_fork[str(fork)] = {"menu": len(subset), "widths_with_sufficient_potential_forecasts": possible,
                                     "status": dict(Counter(t.status for _, t in subset))}
    checks = arm_compatibility(variants, bodies, rebuilt, depths)
    nulls = []
    for row in primary["joint_null"]["draws"]:
        shuffled = templates(tuple(original[0].prefix + text for text in row["suffixes"]))
        _, trials, proposed = checked_scan(bodies, trailing_windows(with_boundary_collapse(shuffled)), rebuilt)
        assert trials.keys() == placements.keys()
        nulls.append(len(proposed))
    score = len(selected)
    tail = 1 + sum(s >= score for s in nulls)
    result = {"controls": controls, "by_fork": status_by_fork, "arm_shape_checks": checks,
              "hits": [display_slot(s) for s, trial in sorted(placements.items()) if trial.status == "hit"],
              "joint_score": score, "selected": [display_slot(s) for s in selected], "null_scores": nulls,
              "inclusive_tail": [tail, 400], "runtime_seconds": perf_counter() - begin}
    OUT.with_name("clipped.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"menu": len(placements), "hits": len(result["hits"]), "suffix_only_matches": sum(x["compatible"] for x in checks),
                      "suffix_only_checks": len(checks), "tail": tail, "seconds": result["runtime_seconds"]}))


if __name__ == "__main__":
    main()
