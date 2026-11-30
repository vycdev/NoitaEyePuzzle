"""Create fresh puzzle controls only after the matching stage gate passes."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import chain, pairwise
from random import Random
from unittest.mock import patch

from ft1578_runtime import ROOT, pin, verify, write
from sc2112_search import DEPTH, WORD_CLASS

ROOT_SEED = "step2118/ss2118-v1/20261130"
BOOK_AND_SIZE = ((107, 8), (48958, 9), (883, 10), (78081, 11), (107, 12),
                 (48958, 13), (883, 14), (78081, 15), (107, 16), (48958, 16))
SHUFFLE_SWEEPS = 32


def seed(label):
    return int.from_bytes(sha256(f"{ROOT_SEED}/{label}".encode()).digest()[:8], "little")


def matched_shuffle(tree, bodies, randomizer):
    """Swap opening glyphs only within the same set of bodies."""
    cells = list(tree.gather(bodies))
    membership, neighbors = defaultdict(list), defaultdict(set)
    for b, path in enumerate(tree.paths):
        for node in path:
            membership[node].append(b)
    fixed = defaultdict(set)
    for b, path in enumerate(tree.paths):
        if len(bodies[b]) > len(path):
            fixed[path[-1]].add(bodies[b][len(path)])
    for i, parent in enumerate(tree.parents):
        others = tree.siblings[i] if parent == -1 else (*tree.siblings[i], parent)
        for j in others:
            neighbors[i].add(j)
            neighbors[j].add(i)
    groups = defaultdict(list)
    for i in range(len(cells)):
        groups[tuple(membership[i])].append(i)
    pools = [nodes for nodes in groups.values() if len(nodes) > 1]
    assert pools
    rng = Random(randomizer)
    changed = 0
    for _ in range(SHUFFLE_SWEEPS):
        for nodes in pools:
            for _ in nodes:
                i, j = rng.sample(nodes, 2)
                a, b = cells[i], cells[j]
                if (a == b or b in fixed[i] or a in fixed[j] or
                        any(cells[k] == b for k in neighbors[i] if k != j) or
                        any(cells[k] == a for k in neighbors[j] if k != i)):
                    continue
                cells[i], cells[j] = b, a
                changed += 1
    rows = [head + list(row[len(head):])
            for head, row in zip(tree.bodies(cells), bodies, strict=True)]
    assert changed and any(a[:DEPTH] != b[:DEPTH] for a, b in zip(rows, bodies, strict=True))
    assert list(map(len, rows)) == list(map(len, bodies))
    assert all(Counter(a) == Counter(b) and Counter(a[:DEPTH]) == Counter(b[:DEPTH])
               for a, b in zip(rows, bodies, strict=True))
    assert list(tree.gather(rows)) == cells
    assert all(a != b for row in rows for a, b in pairwise(row))
    return rows


def word_class_ok(plain):
    maximum, minimum = WORD_CLASS
    for body in plain:
        head = body[:DEPTH]
        words = "".join(" " if a == 26 else "L" for a in head).split(" ")
        if len(words) - 1 < minimum or any(
                len(word) > maximum or not word and i < len(words) - 1
                for i, word in enumerate(words)):
            return False
    return True


def draw_cases(plan, tree, geometry, work, check):
    import cd2089_run as separator
    from wl2011_cases import source_parts

    parts = source_parts(geometry)
    seen, cases = set(), {}
    target = work / "fresh"
    target.mkdir(exist_ok=False)
    for item in plan["plants"]:
        label, size, tag = (item[k] for k in ("label", "size", "book"))
        book = plan["books"][str(tag)]
        verify(book["file"])
        with patch.object(separator, "check", check):
            for draw in range(plan["max_source_draws_per_sheet"]):
                check()
                path = f"{label}/draw{draw}"
                plain, source = separator.draw_plain(book, ROOT_SEED, path, geometry, parts)
                if not word_class_ok(plain):
                    continue
                fingerprint = sha256(bytes(chain.from_iterable(plain))).hexdigest()
                if fingerprint not in seen:
                    seen.add(fingerprint)
                    break
            else:
                raise RuntimeError(f"No distinct in-class source within the frozen draw cap for {label}")
            key, glyphs, move_draws = separator.draw_cipher(plain, ROOT_SEED, path, size, align_glyph=False)
        tree.gather(plain)
        tree.gather(glyphs)
        truth_file = target / f"{label}-synthetic-key.json"
        write(truth_file, dict(plain=plain, key=key, source=source))
        decoy = matched_shuffle(tree, glyphs, item["shuffle_seed"])
        for tag, kind, values in ((label, "plant", glyphs), (f"{label}-shuffle", "shuffle", decoy)):
            file = target / f"{tag}.json"
            write(file, dict(glyphs=values))
            cases[tag] = dict(role=kind, input=pin(file), book=item["book"], move_size=size,
                              source_draw=draw, move_draws=move_draws)
        cases[label]["synthetic_key"] = pin(truth_file)
    return cases
