#!/usr/bin/env python3
"""Exhaust paired tail libraries, with a second route through physical tapes."""

import argparse
import itertools
import math
import signal
import subprocess
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import audit
from prose import ALPHABET, WIDTH, first_libraries, model, pools, stream
from study_prose import (
    BULK, HOLD, READERS, RESULT, SEEDS, SIZE, bounded, engine, menu, protocol_pin, ticket,
)
from natural_library import Library
import oracle
import slots
from run import file_pin, load, save
from study import CpuCap


def fitted_stubs(cribs, wire, setting, size, edits):
    bounds = dict(edits)
    stems = [row[:bounds.get(i)] for i, row in enumerate(cribs)]
    cipher = [row[:bounds.get(i)] for i, row in enumerate(wire)]
    return stems, cipher, oracle.scan(stems, cipher, setting, size)


def common_settings(cribs, wire, settings, size, n, edits):
    selected = {i for i, _ in edits}
    fixed = [i for i in range(len(cribs)) if i not in selected]
    crib_panels, wire_panels = [cribs[i] for i in fixed], [wire[i] for i in fixed]
    native = engine.census([crib_panels], wire_panels, settings, size, n)["shared"][0]
    literal = [
        i for i, setting in enumerate(settings)
        if oracle.scan(crib_panels, wire_panels, setting, size)[0] is None
    ]
    assert literal == native
    result = []
    for i in native:
        stems, cipher, (conflict, bindings) = fitted_stubs(cribs, wire, settings[i], size, edits)
        trace = []
        glyphs = []
        for row, observed in zip(stems, cipher):
            trace.extend(oracle.trace(row, range(size), settings[i])[0])
            glyphs.extend(observed)
        unique_slots, unique_glyphs = set(trace), set(glyphs)
        assert (conflict is None) == (len(set(zip(trace, glyphs))) == len(unique_slots) == len(unique_glyphs))
        if conflict is None:
            result.append((i, bindings))
    return len(native), result


def by_trie(trie, stem, extra, setting, size, alphabet, bindings):
    a, b, depth = setting
    ranks = [(a * i + b) % size for i in range(len(alphabet))]
    by_slot = {slot: glyph for slot, glyph, _ in bindings}
    by_glyph = {glyph: slot for slot, glyph, _ in bindings}
    root_tape = list(range(size))
    for p in stem:
        slots.move(root_tape, ranks[p], depth)
    results, extra_pairs = {}, []
    counts = Counter()

    def visit(node, tape, text):
        if not trie.children[node]:
            results[text] = tuple(sorted(extra_pairs))
            counts["possible_tails"] += 1
            return
        glyph = extra[len(text)]
        for p, child in trie.children[node].items():
            counts["trie_edges"] += 1
            rank = ranks[p]
            slot = tape[rank]
            if ((slot in by_slot and by_slot[slot] != glyph)
                    or (glyph in by_glyph and by_glyph[glyph] != slot)):
                counts["rejected_tails"] += trie.leaves[child]
                continue
            is_new = slot not in by_slot
            if is_new:
                by_slot[slot] = glyph
                by_glyph[glyph] = slot
                extra_pairs.append((slot, glyph))
            moved = tape.copy()
            slots.move(moved, rank, depth)
            visit(child, moved, text + alphabet[p])
            if is_new:
                pair = extra_pairs.pop()
                assert pair == (slot, glyph)
                del by_slot[slot]
                del by_glyph[glyph]

    visit(0, root_tape, "")
    assert counts["rejected_tails"] + len(results) == trie.leaves[0]
    return results, counts


def by_physical(tails, stem, extra, setting, size, alphabet, bindings):
    a, b, depth = setting
    known = {glyph for _, glyph, _ in bindings}
    base = [-slot - 1 for slot in range(size)]
    for slot, glyph, _ in bindings:
        base[slot] = glyph
    _, rest = oracle.trace(stem, base, setting)
    ranks = {p: (a * i + b) % size for i, p in enumerate(alphabet)}
    accepted = {}
    for tail in tails:
        tape = rest.copy()
        pairs = {}
        new_names = set()
        for letter, glyph in zip(tail, extra):
            tag = tape.pop(ranks[letter])
            tape.insert(depth, tag)
            if tag >= 0:
                if tag != glyph:
                    break
            elif glyph in known:
                break
            elif tag in pairs:
                if pairs[tag] != glyph:
                    break
            elif glyph in new_names:
                break
            else:
                pairs[tag] = glyph
                new_names.add(glyph)
        else:
            accepted[tail] = tuple(sorted((-tag - 1, glyph) for tag, glyph in pairs.items()))
    return accepted


def bitset_pairs(left, right):
    right_rows = list(right)
    slot_sets, glyph_sets, exact = defaultdict(int), defaultdict(int), defaultdict(int)
    for i, row in enumerate(right_rows):
        for slot, glyph in right[row]:
            slot_sets[slot] |= 1 << i
            glyph_sets[glyph] |= 1 << i
            exact[slot, glyph] |= 1 << i
    all_right = (1 << len(right_rows)) - 1
    for row, mapping in left.items():
        usable = all_right
        for slot, glyph in mapping:
            bad = (slot_sets[slot] | glyph_sets[glyph]) & ~exact[slot, glyph]
            usable &= ~bad
        while usable:
            bit = usable & -usable
            yield row, right_rows[bit.bit_length() - 1]
            usable ^= bit


def independently_compatible(left, right):
    merged = set(left + right)
    return len(merged) == len({s for s, _ in merged}) == len({g for _, g in merged})


def joined(cribs, wire, settings, size, alphabet, edits, libraries, base):
    counts = Counter()
    accepted = defaultdict(list)
    tries = [Library(tails, alphabet) for tails in libraries]
    for index, bindings in base:
        setting = settings[index]
        options = []
        for (panel, boundary), tails, trie in zip(edits, libraries, tries):
            stem, extra = cribs[panel][:boundary], wire[panel][boundary:]
            fast, stats = by_trie(trie, stem, extra, setting, size, alphabet, bindings)
            reference = by_physical(tails, stem, extra, setting, size, alphabet, bindings)
            assert fast == reference
            counts.update(stats)
            counts["literal_tail_checks"] += len(tails)
            options.append(fast)
        left, right = options
        pairs = set(bitset_pairs(left, right))
        literal = {
            (a, b) for a, b in itertools.product(left, right)
            if independently_compatible(left[a], right[b])
        }
        assert pairs == literal
        counts["pair_comparisons_after_local_filter"] += len(left) * len(right)
        for pair in sorted(pairs):
            variant = substitute(cribs, edits, pair, alphabet)
            conflict, fixed = oracle.scan(variant, wire, setting, size)
            assert conflict is None
            filled = {slot: glyph for slot, glyph, _ in fixed}
            free = iter(sorted(set(range(size)) - set(filled.values())))
            deck = [filled[i] if i in filled else next(free) for i in range(size)]
            assert sorted(deck) == list(range(size))
            assert all(audit.reencrypt(row, deck, setting) == seen for row, seen in zip(variant, wire))
            accepted[pair].append(index)
            counts["full_survivor_replays"] += 1
    return accepted, counts


def substitute(cribs, edits, tails, alphabet):
    rows = list(cribs)
    for (panel, boundary), tail in zip(edits, tails):
        rows[panel] = rows[panel][:boundary] + tuple(alphabet.index(p) for p in tail)
    return rows


def tiny_keys():
    stats = Counter()
    size, alphabet = 5, "ABC"
    settings = oracle.menu(size, len(alphabet))
    complete_keys = list(itertools.permutations(range(size)))
    edits = [(0, 3), (1, 3)]
    for seed in range(256850, 256874):
        rng = stream(seed, "library-tiny")
        setting, deck = rng.choice(settings), list(rng.choice(complete_keys))
        root = tuple(rng.randrange(len(alphabet)) for _ in range(2))
        cribs = [root + (fork,) + tuple(rng.randrange(len(alphabet)) for _ in range(2))
                 for fork in range(len(alphabet))]
        wire = [audit.reencrypt(row, deck, setting) for row in cribs]
        tails = ["".join(alphabet[p] for p in row[3:]) for row in cribs[:2]]
        pools = [sorted({"AA", "BB", "CC", "AB", "BC", tail}) for tail in tails]
        _, base = common_settings(cribs, wire, settings, size, len(alphabet), edits)
        checked, counts = joined(cribs, wire, settings, size, alphabet, edits, pools, base)
        stats.update(counts)
        for pair in itertools.product(*pools):
            variant = substitute(cribs, edits, pair, alphabet)
            expected = []
            for i, setting in enumerate(settings):
                match = False
                for candidate in complete_keys:
                    stats["complete_key_trials"] += 1
                    compatible = all(
                        oracle.trace(row, candidate, setting)[0] == glyphs
                        for row, glyphs in zip(variant, wire)
                    )
                    match = match or compatible
                if match:
                    expected.append(i)
            assert expected == checked.get(pair, [])
            stats["pairs"] += 1
            if expected and all(x != y for x, y in zip(pair, tails)):
                left, right = pair
                stats["wrong_pairs"] += 1
                stats["compensated_pairs"] += ((left, tails[1]) not in checked and (tails[0], right) not in checked)
        stats["packets"] += 1
    return stats


def distance(p, q):
    assert len(p) == len(q)
    return sum(a != b for a, b in zip(p, q))


def hypergeom(size, surviving, rivals):
    den = math.comb(size, 15)
    empty = Fraction(math.comb(size - surviving, 15), den)
    one = Fraction(surviving * math.comb(size - surviving, 14), den)
    return {
        "prob_sole_true": str(empty if rivals == 0 else Fraction(0)),
        "prob_absent_false_sole": str(one if rivals == 0 else empty if rivals == 1 else Fraction(0)),
    }


def full_packet(path, seed):
    prefix_path = path / "prefix.json.gz"
    fit_path = path / "fit.sealed.json.gz"
    prefix, fitted = load(prefix_path), load(fit_path)
    score = load(path / "score.json")
    truth_index = score["truth"]
    truth = prefix["bank"][truth_index]
    early, _, _, _ = pools()
    branches = first_libraries(early, truth)
    edits = [(panel, edge) for panel, edge, *_ in branches]
    originals = [truth[panel][boundary:] for panel, boundary in edits]
    libraries = [sorted(set(branch[2]) | {original}) for branch, original in zip(branches, originals)]
    for branch, library in zip(score["source"]["branches"], libraries):
        assert len(library) == branch["distinct"] + 1
    cribs, wire = engine.encode(truth, ALPHABET), prefix["wires"]["planted"]
    fixed, base = common_settings(cribs, wire, menu(), SIZE, READERS, edits)
    accepted, counts = joined(cribs, wire, menu(), SIZE, ALPHABET, edits, libraries, base)
    originals = tuple(originals)
    actual_fit = fitted["matches"]["planted"]["shared"]
    assert accepted[originals] == actual_fit[truth_index]
    labels = load(path / "answers.json.gz")["labels"]
    for entry, label, indices in zip(prefix["bank"], labels, actual_fit):
        if label == "joint":
            pair = tuple(entry[panel][boundary:] for panel, boundary in edits)
            assert indices == accepted.get(pair, [])
    complete_rivals = sum(bool(x) and label in {"early_prose", "verse"}
                          for x, label in zip(actual_fit, labels))
    wrong, singles, compensated = [], [], []
    for pair, settings in sorted(accepted.items()):
        changed = sum(a != b for a, b in zip(pair, originals))
        if not changed:
            continue
        row = dict(tails=pair, schedules=settings,
                   distance=sum(distance(a, b) for a, b in zip(pair, originals)))
        if changed == 1:
            singles.append(row)
        else:
            wrong.append(row)
            if (pair[0], originals[1]) not in accepted and (originals[0], pair[1]) not in accepted:
                compensated.append(row)
    checks = path / "library.sealed.json.gz"
    save(checks, {
        "prefix": file_pin(prefix_path), "training": file_pin(fit_path),
        "edits": edits, "originals": originals, "full_frontier": [i for i, _ in base],
        "wrong_joint": wrong, "wrong_single": singles, "compensated": compensated,
    })
    population = math.prod(len(row) - 1 for row in libraries)
    assert population == score["source"]["joint_population"]
    save(path / "library.score.json", {
        "seed": seed, "menu": len(menu()), "seven_panel_frontier": fixed, "stub_frontier": len(base),
        "joint_population": population, "legal_joint": len(wrong), "legal_single": len(singles),
        "compensated": len(compensated), "counts": counts, "rival_survivors": complete_rivals,
        "distance_histogram": dict(Counter(row["distance"] for row in wrong)),
        "single_distances": dict(Counter(row["distance"] for row in singles)),
        "examples": (compensated or wrong)[:2], "seal": file_pin(checks),
        **hypergeom(population, len(wrong), complete_rivals),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    if args.seed is not None:
        path = ticket(args.seed)
        try:
            bounded(path, "library", 150, lambda: full_packet(path, args.seed))
        except CpuCap:
            sys.exit(124)
        return
    began = time.process_time()
    toys = tiny_keys()
    save(RESULT / "library_tiny.json", {
        "counts": toys, "cpu_seconds": time.process_time() - began,
        "script": file_pin(Path(__file__)),
    })
    rows = []
    for seed in SEEDS:
        path = ticket(seed)
        if not (path / "score.json").is_file():
            rows.append({"seed": seed, "unknown": "primary packet unavailable"})
            continue
        child = subprocess.run([sys.executable, "-B", __file__, "--seed", str(seed)])
        if child.returncode in (124, -signal.SIGXCPU):
            rows.append({"seed": seed, "unknown": "150 CPU second cap"})
            print(seed, "cap", flush=True)
            continue
        child.check_returncode()
        row = load(path / "library.score.json")
        row["time"] = load(path / "library.time.json")
        rows.append(row)
        print(seed, row["stub_frontier"], row["legal_joint"], row["legal_single"], row["compensated"], flush=True)
    save(RESULT / "library.json", {
        "protocol": protocol_pin("### Follow-up 1 — Count every paired natural replacement\n", "\n### Follow-up 2"),
        "rows": rows,
    })


if __name__ == "__main__":
    main()
