"""Check whether known lane shifts preserve the registered copy partitions."""

import json
import time
from itertools import combinations

from periodic_copies import relabel_packet
from routes import ALPHABET, MENU, N, PLANT_TEXT, replay_encrypt, replay_layout
from screen import (
    ATLAS, NOTE, RESULTS, SYNTHETIC_CHART, body_maps, chart_ranks, packet_text,
    pin, read_atlas, read_eyes, write_json,
)


def bijective(left, right):
    forward, reverse = {}, {}
    for a, b in zip(left, right):
        if (a in forward and forward[a] != b) or (b in reverse and reverse[b] != a):
            return False
        forward[a], reverse[b] = b, a
    return True


def audit(aligned, raw, texts, maps, chart):
    passage, a, p, b, q = aligned
    plain_a = [texts[a][maps[a][i][0]] for i in p]
    plain_b = [texts[b][maps[b][j][0]] for j in q]
    cipher_a = [raw[a][1 + i] for i in p]
    cipher_b = [raw[b][1 + j] for j in q]
    shift_a = [maps[a][i][1] for i in p]
    shift_b = [maps[b][j][1] for j in q]
    assert [ALPHABET[(chart[g] - k) % N] for g, k in zip(cipher_a, shift_a)] == plain_a
    assert [ALPHABET[(chart[g] - k) % N] for g, k in zip(cipher_b, shift_b)] == plain_b
    counts = {"raw_shared": 0, "retained": 0, "introduced": 0, "decoded_conflicts": 0,
              "naming_independent_conflicts": 0}
    conflict = independent = None
    for i, j in combinations(range(len(p)), 2):
        old_a, old_b = cipher_a[i] == cipher_a[j], cipher_b[i] == cipher_b[j]
        new_a, new_b = plain_a[i] == plain_a[j], plain_b[i] == plain_b[j]
        both_old = old_a and old_b
        counts["raw_shared"] += both_old
        counts["retained"] += both_old and new_a and new_b
        counts["introduced"] += not (old_a or old_b) and new_a and new_b
        if new_a != new_b:
            counts["decoded_conflicts"] += 1
            if conflict is None:
                conflict = {
                    "cipher_positions": [[p[i], p[j]], [q[i], q[j]]],
                    "source_positions": [[maps[a][p[i]][0], maps[a][p[j]][0]],
                                         [maps[b][q[i]][0], maps[b][q[j]][0]]],
                    "decoded": [[plain_a[i], plain_a[j]], [plain_b[i], plain_b[j]]],
                }
        if both_old:
            same_shift_a = shift_a[i] == shift_a[j]
            same_shift_b = shift_b[i] == shift_b[j]
            assert (new_a, new_b) == (same_shift_a, same_shift_b)
            if same_shift_a != same_shift_b:
                counts["naming_independent_conflicts"] += 1
                if independent is None:
                    independent = {
                        "cipher_positions": [[p[i], p[j]], [q[i], q[j]]],
                        "cipher_glyphs": [cipher_a[i], cipher_b[i]],
                        "shifts": [[shift_a[i], shift_a[j]], [shift_b[i], shift_b[j]]],
                    }
    assert bijective(plain_a, plain_b) == (conflict is None)
    return dict(counts, id=passage, first_conflict=conflict, first_independent_conflict=independent)


def planted_pair(setting):
    chart = SYNTHETIC_CHART
    ranks = chart_ranks(chart)
    p, q = range(16, 50), range(21, 55)
    a = PLANT_TEXT[0][:129]
    b = list(PLANT_TEXT[1][:132])
    map_a, map_b = replay_layout(len(a), setting), replay_layout(len(b), setting)
    left = [ALPHABET.index(a[map_a[i][0]]) for i in p]
    right = [(rank + 19) % N for rank in left]
    assert all(x != y for x, y in zip(left, right))
    for j, rank in zip(q, right):
        b[map_b[j][0]] = ALPHABET[rank]
    pair = ("plant", "a", p, "b", q)
    raw = {"a": replay_encrypt(a, 124, chart, setting),
           "b": replay_encrypt("".join(b), 123, chart, setting)}
    maps, _ = body_maps(raw, setting)
    good = audit(pair, raw, packet_text(raw, chart, setting), maps, ranks)
    assert good["decoded_conflicts"] == 0
    changed = next(i for i, rank in enumerate(left) if rank in left[:i])
    b[map_b[q[changed]][0]] = ALPHABET[min(set(range(N)) - set(right))]
    raw["b"] = replay_encrypt("".join(b), 123, chart, setting)
    bad = audit(pair, raw, packet_text(raw, chart, setting), maps, ranks)
    assert bad["decoded_conflicts"] > 0


def summarize(rows):
    return {
        "whole_bijections": sum(r["decoded_conflicts"] == 0 for r in rows),
        "independently_rejected": sum(r["naming_independent_conflicts"] > 0 for r in rows),
        **{key: sum(row[key] for row in rows) for key in ("raw_shared", "retained", "introduced")},
    }


def main():
    start = time.perf_counter()
    assert "## Follow-up 3 as fixed before running" in NOTE.read_text(encoding="utf-8")
    for setting in MENU:
        planted_pair(setting)
    eyes = read_eyes()
    atlas = read_atlas()
    chart = sorted({glyph for row in eyes.values() for glyph in row[1:]})
    ranks = chart_ranks(chart)
    assert all(
        bijective([eyes[a][1 + i] for i in p], [eyes[b][1 + j] for j in q])
        for _, a, p, b, q in atlas
    )
    periodic_path = RESULTS / "periodic_copies.json"
    periodic = json.loads(periodic_path.read_text(encoding="utf-8"))
    fixed = set(periodic["relabel_fixed_glyphs"])
    nulls = [relabel_packet(eyes, chart, fixed, p["seed"]) for p in periodic["relabels"]]
    checks = {}
    for setting in MENU:
        maps, _ = body_maps(eyes, setting)
        texts = packet_text(eyes, chart, setting)
        eye_rows = [audit(p, eyes, texts, maps, ranks) for p in atlas]
        null_counts = []
        for null in nulls:
            null_texts = packet_text(null, chart, setting)
            null_rows = [audit(p, null, null_texts, maps, ranks) for p in atlas]
            assert all(
                row["raw_shared"] == ref["raw_shared"]
                and row["retained"] == ref["retained"]
                and row["naming_independent_conflicts"] == ref["naming_independent_conflicts"]
                for row, ref in zip(null_rows, eye_rows)
            )
            null_counts.append(summarize(null_rows))
        checks[setting.label] = {"eyes": summarize(eye_rows), "rows": eye_rows, "relabels": null_counts}
        print(setting.label, checks[setting.label]["eyes"],
              "null whole-bijection range", min(r["whole_bijections"] for r in null_counts),
              max(r["whole_bijections"] for r in null_counts))
    receipt = {
        "command": "python3 -B scripts/work/W182/relabel_copies.py",
        "inputs": [pin(ATLAS), pin(periodic_path)],
        "plant_positives": len(MENU), "plant_negatives": len(MENU),
        "settings": checks, "elapsed_seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "relabel_copies.json", receipt)
    print(f"{receipt['elapsed_seconds']:.3f} seconds")


if __name__ == "__main__":
    main()
