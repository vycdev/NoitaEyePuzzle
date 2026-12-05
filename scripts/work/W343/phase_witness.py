"""Extract and independently replay short phase contradictions."""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

import advances
import phase_certificate as certificate
import replay
import run
import screen


def empty_domain(left, right, degree):
    for offsets, loops in certificate.affine_components(left, right):
        names = [pair for vertex, pair in offsets.items() if vertex[0] == 1]
        glyphs = [pair for vertex, pair in offsets.items() if vertex[0] == 0]
        if not any(
            all((t + q*d) % p == 0 for t, q in loops)
            and len({(t + q*d) % p for t, q in names}) == len(names)
            and len({(t + q*d) % p for t, q in glyphs}) == len(glyphs)
            for p in range(max(len(names), len(glyphs)), degree + 1) for d in range(p)
        ):
            return offsets, sorted(set(loops))
    return None


def independent_abstract_block(left, right, degree):
    # A direct modular construction. Tie raw labels by all same-name equations.
    by_name = defaultdict(list)
    for side, rows in enumerate((left, right)):
        for r in rows:
            by_name[r.letter].append((r.glyph, r.cell, side))
    glyphs = sorted({r.glyph for r in left + right})
    adjacency = defaultdict(set)
    for name in by_name.values():
        for (g, _, _), (h, _, _) in combinations(name, 2):
            adjacency[g].add(h)
            adjacency[h].add(g)
    remaining = set(glyphs)
    while remaining:
        group = [min(remaining)]
        for x in group:
            group.extend(y for y in sorted(adjacency[x]) if y not in group)
        remaining.difference_update(group)
        words = [grouped for grouped in by_name.values() if grouped[0][0] in group]
        if not direct_period_test(group, words, degree):
            return True
    return False


def direct_period_test(group, words, degree):
    for period in range(max(len(group), len(words)), degree + 1):
        for phase in range(period):
            offsets = {group[0]: 0}
            while len(offsets) < len(group):
                for word in words:
                    known = next(((offsets[g] + t + side*phase) % period
                                  for g, t, side in word if g in offsets), None)
                    if known is not None:
                        for g, t, side in word:
                            offsets.setdefault(g, (known - t - side*phase) % period)
            if len(set(offsets.values())) != len(group):
                continue
            classes = [{(offsets[g] + t + side*phase) % period for g, t, side in word} for word in words]
            if all(len(c) == 1 for c in classes) and len({next(iter(c)) for c in classes}) == len(classes):
                return True
    return False


def extract(left, right, coordinates):
    options = certificate.options_from_names(left, right, screen.SIZE)
    glyphs = next(g for g, domain in sorted(options.items()) if not domain)
    all_rows = tuple(r for r in left + right if r.glyph in glyphs)
    counts = defaultdict(int)
    for size in range(1, len(all_rows) + 1):
        for selected in combinations(all_rows, size):
            groups = tuple(tuple(r for r in selected if r.panel == panel) for panel in (left[0].panel, right[0].panel))
            proof = empty_domain(*groups, screen.SIZE)
            confirmed = independent_abstract_block(*groups, screen.SIZE)
            assert (proof is not None) == confirmed
            counts[size] += 1
            if proof is not None:
                offsets, loops = proof
                return {
                    "component": glyphs,
                    "subsets_checked_by_width": dict(counts),
                    "positions": [
                        {"panel": screen.SHORT_NAMES[r.panel], "body_cell": r.cell, "raw_index": r.cell+1,
                         "glyph": r.glyph, "letter": r.letter, "eyes": coordinates[r.panel][r.cell+1]}
                        for r in selected
                    ],
                    "offsets": [
                        {"kind": "glyph" if v[0] == 0 else "letter", "vertex": v[1],
                         "signed_offset": pair}
                        for v, pair in offsets.items()
                    ],
                    "loop_equations": loops,
                }
    raise AssertionError("an empty-domain component must have a witness")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    protocol = run.NOTE.read_text(encoding="utf-8").split("### Follow-up 8 — ", 1)[1]
    protocol = protocol.split("\n### Follow-up 8 outcome", 1)[0]
    packet = screen.load_csv()
    physical, coordinates, _ = replay.load_physical()
    assert packet == physical
    witnesses = []
    for left, right, layout in certificate.TARGETS:
        panels = (left, right)
        raw, rebuilt = [
            tuple(advances.points(data[n], n, advances.geometry(data[n])[layout]) for n in panels)
            for data in (packet, physical)
        ]
        assert raw == rebuilt
        witnesses.append({"geometry": layout, **extract(*raw, coordinates)})
    result = {
        "started_utc": args.started_utc, "elapsed_seconds": perf_counter() - clock,
        "protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
        "script_sha256": run.digest(Path(__file__)),
        "input_sha256": {name: run.digest(screen.DATA / name) for name in ("trigrams.csv", "messages.json")},
        "witnesses": witnesses,
    }
    run.write_receipt("phase_witness.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
