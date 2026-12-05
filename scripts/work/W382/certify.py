"""Replay the zero-exact census with direct physical clash witnesses."""

import argparse
import json
from collections import Counter
from time import perf_counter

from markers import dense_fragments, physical_mask
from run import NAMES, ORDER, RESULTS, load_inputs, write_receipt
from screen import FIRST, SECOND
from wordbreak import FIRST_LAYOUT, SECOND_LAYOUT, dense_builder


def position_groups(glyphs):
    groups = {}
    for i, glyph in enumerate(glyphs):
        groups.setdefault(glyph, []).append(i)
    return groups


def legal_fragments(body, text, builder):
    results = []
    for marked in (False, True):
        for fragment in builder(body, len(text), marked):
            groups = position_groups(fragment.glyphs)
            if all(len({text[i] for i in indices}) == 1 for indices in groups.values()):
                positions, ignored = physical_mask(body, fragment, len(text))
                results.append((fragment, groups, positions, ignored))
    return results


def physical_pupils(message, position, glyph):
    record = message["trigrams"][position + 1]
    assert record["value"] == glyph and record["index"] == position + 1
    return {"body": position, "raw": position + 1, "glyph": glyph,
            "digits": record["digits"], "pupils": record["coordinates"]}


def certify_model(model, csv_bodies, payload):
    builders = ((dense_fragments, dense_fragments) if model == "markers" else
                (dense_builder(FIRST_LAYOUT), dense_builder(SECOND_LAYOUT)))
    claimed = json.loads((RESULTS / f"{model}_compatibility.json").read_text())
    counts = {row["panel"]: row for row in claimed["panels"]}
    certificates = []
    for panel in ORDER:
        body = csv_bodies[panel]
        left, right = (legal_fragments(body, text, builder)
                       for text, builder in zip((FIRST, SECOND), builders))
        assert [sum(bool(row[0].cut) == marker for row in left) for marker in (False, True)] == (
            counts[panel]["legal_left"])
        assert [sum(bool(row[0].cut) == marker for row in right) for marker in (False, True)] == (
            counts[panel]["legal_right"])
        message = payload[NAMES[panel]]
        for b, b_groups, b_positions, _ in right:
            blockers = Counter()
            best = None
            for a, a_groups, a_positions, _ in left:
                if a.stop > b.start:
                    continue
                clashing = {g for g in a_groups.keys() & b_groups.keys()
                            if FIRST[a_groups[g][0]] != SECOND[b_groups[g][0]]}
                blockers[len(clashing)] += 1
                assert clashing
                earliest = min(clashing, key=lambda g: b_groups[g][0])
                if best is None or len(clashing) < best["distinct_conflicting_glyphs"]:
                    i, j = a_groups[earliest][0], b_groups[earliest][0]
                    best = {"left_start": a.start, "left_stop": a.stop, "left_mask": a.cut,
                            "distinct_conflicting_glyphs": len(clashing),
                            "first_conflict": {
                                "earlier": physical_pupils(message, a_positions[i], earliest),
                                "later": physical_pupils(message, b_positions[j], earliest),
                                "letters": [FIRST[i], SECOND[j]],
                            }}
            certificates.append({"panel": panel, "right_start": b.start, "right_stop": b.stop,
                                 "right_mask": b.cut, "legal_ordered_lefts": sum(blockers.values()),
                                 "conflict_histogram": sorted(blockers.items()), "representative": best})
    return certificates


def main(started_utc):
    start = perf_counter()
    hashes = {}
    _, _, csv_bodies, payload = load_inputs(hashes)
    models = {model: certify_model(model, csv_bodies, payload) for model in ("markers", "wordbreak")}
    receipt = {"started_utc": started_utc, "sha256": hashes, "certificates": models,
               "seconds": perf_counter() - start}
    write_receipt("conflict_certificates.json", receipt)
    print(json.dumps({model: {"legal_held_fragments": len(rows),
                              "individually_legal_pairs": sum(row["legal_ordered_lefts"] for row in rows),
                              "held_without_partner": sum(row["representative"] is None for row in rows)}
                      for model, rows in models.items()}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="Record of date -u at launch")
    main(parser.parse_args().started_utc)
