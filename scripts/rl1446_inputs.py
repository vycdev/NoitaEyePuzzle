"""Derive the synthetic window permutations without reading planted key names."""
from collections import defaultdict
import random

from et1445_inputs import encrypt, partition, prefixes, window_edges
from lb1394_common import load, pin, write
from pt1436_gate import need

SHUFFLE_SEED = 144600325
NULL_SEED = 144600400
NULL = "gate_null"


def partial_map(ciphertext, window):
    i, s, j, t, length = (window[k] for k in ("i", "s", "j", "t", "n"))
    left, right = ciphertext[i][s:s+length], ciphertext[j][t:t+length]
    arrows = dict(zip(left, right, strict=True))
    need(len(left) == length and len(arrows) == len(set(right)) and
         all(arrows[g] == h for g, h in zip(left, right, strict=True)),
         f"Window {window['id']} has no partial glyph bijection")
    visited, cycles = set(), []
    for glyph in sorted(arrows):
        if glyph in visited:
            continue
        path, seen = [], set()
        g = glyph
        while g in arrows and g not in seen:
            path.append(g)
            seen.add(g)
            g = arrows[g]
        if g == glyph:
            cycles.append(path)
            visited.update(path)
    return dict(window, source_id=window["id"], cards=len(arrows),
                pi=sorted(arrows.items()), fully_observed_orbits=cycles)


def shuffled_windows(windows, lengths):
    rng = random.Random(SHUFFLE_SEED)
    groups = defaultdict(list)
    for row in windows:
        groups[row["n"]].append(row)
    for group in groups.values():
        rng.shuffle(group)
    assigned = dict()
    for group in groups.values():
        if len(group) > 1:
            for target, source in zip(group, group[1:] + group[:1], strict=True):
                assigned[target["id"]] = dict(target, source_id=source["id"])
            continue
        # A unique length retains its own map and moves to different endpoints.
        row, = group
        options = [(row["s"] + ds, row["t"] + dt) for ds in (-1, 0, 1) for dt in (-1, 0, 1)
                   if (ds or dt) and 0 <= row["s"] + ds <= lengths[row["i"]] - row["n"]
                   and 0 <= row["t"] + dt <= lengths[row["j"]] - row["n"]]
        s, t = rng.choice(options)
        assigned[row["id"]] = dict(row, s=s, t=t, source_id=row["id"])
    return [assigned[w["id"]] for w in windows]


def relabel_null(original, windows):
    ciphertext = original["ciphertext"]
    output = [row[:] for row in ciphertext]
    rng = random.Random(NULL_SEED)
    maps = [rng.sample(range(29), 29) for _ in ciphertext]
    # Close overlaps before writing. Each component uses an original null
    # glyph and a body-specific bijection, preserving every aligned map.
    components = partition(window_edges(windows))
    touched = {tuple(position) for component in components for position in component}
    for component in components:
        body, offset = component[0]
        symbol = ciphertext[body][offset]
        for b, t in component:
            output[b][t] = maps[b][symbol]
    impossible = [(b, t) for b, row in enumerate(output)
                  for t in range(len(row) - 1) if (b, t) not in touched
                  and (b, t+1) not in touched and row[t] == row[t+1]]
    need(bool(impossible), "Saved null needs a preserved no-double contradiction")
    return dict(original, ciphertext=output), dict(
        seed=NULL_SEED, edited_count=sum(u != v for a, b in zip(ciphertext, output, strict=True)
                                       for u, v in zip(a, b, strict=True)),
        preserved_impossible_adjacent_glyphs=impossible, component_count=len(components))


def read_tables(plants, null, windows):
    sample = next(iter(plants.values()))
    assigned = shuffled_windows(windows, list(map(len, sample["ciphertext"])))
    records = {}
    for tag, case in {**plants, NULL: null}.items():
        true = [partial_map(case["ciphertext"], row) for row in windows]
        lookup = {row["id"]: row for row in true}
        shuffled = [dict(lookup[row["source_id"]], **row) for row in assigned] if tag != NULL else []
        records[tag] = {"REL": true, "SHUFFLED": shuffled}
    return records


def relation_file(path, records):
    lines = [str(len(records))]
    for row in records:
        fields = [row[k] for k in ("id", "i", "s", "j", "t", "cards")]
        fields.extend(g for edge in row["pi"] for g in edge)
        lines.append(" ".join(map(str, fields)))
    path.write_text("\n".join(lines) + "\n")
    return path


def relation_failures(witness, table):
    _, decks = encrypt(witness["plaintext"], witness)
    failures = []
    for row in table:
        left = decks[row["i"]][row["s"]]
        right = decks[row["j"]][row["t"]]
        chart = dict(zip(left, right, strict=True))
        if any(chart[g] != h for g, h in row["pi"]):
            failures.append(row["id"])
    return failures


def clues_at(case, key, rung):
    hints = key["plaintext"] if key else case["crib"]
    sizes = prefixes(rung, tuple(map(len, hints)))
    need(all(all(x >= 0 for x in row[:count]) for row, count in zip(hints, sizes, strict=True)),
         "Requested prefix is unavailable")
    mask = [[x if t < size else -1 for t, x in enumerate(row)]
            for row, size in zip(hints, sizes, strict=True)]
    return dict(case, crib=mask), sizes
