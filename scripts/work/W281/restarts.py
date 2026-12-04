#!/usr/bin/env python3
"""Expand W281's placement menu and certify the minimum chart restarts."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
import random
from time import perf_counter

import inputs
import replay
from screen import Frame, N_SHUFFLES, SOURCE, SPACES, compare, encoding, utc


ANCHOR = "SEITSEMÄN"
SEED = 20261204282
OUT = inputs.ROOT / "results/work/W281/restarts.json"


def cuts_for(tags, glyphs, reset_bit):
    """Find every contradictory interval and stab it with the fewest cuts."""
    flagged = [i for i, (_, bit) in enumerate(tags) if bit] if reset_bit else []
    best = None
    for size in range(len(flagged) + 1):
        for selected in combinations(flagged, size):
            forced = set(selected)
            path = [(char, 0) if i in forced else (char, bit)
                    for i, (char, bit) in enumerate(tags)]
            forbidden = set(flagged).difference(forced)
            cuts = forced.copy()
            impossible = False
            for right in range(1, len(path)):
                for left in range(right):
                    if (path[left] == path[right]) == (glyphs[left] == glyphs[right]):
                        continue
                    if any(left < cut <= right for cut in cuts):
                        continue
                    cut = right
                    while cut in forbidden:
                        cut -= 1
                    if cut <= left:
                        impossible = True
                        break
                    cuts.add(cut)
                if impossible:
                    break
            if not impossible:
                candidate = tuple(sorted(cuts))
                if best is None or (len(candidate), candidate) < (len(best), best):
                    best = candidate
    assert best is not None
    return best


def min_blocks(tags, glyphs, reset_bit):
    """Shortest path over every compatible interval, independent of stabbing."""
    length = len(tags)
    blocks = [0] + [length] * length
    for first in range(length):
        pairs, chars, labels = set(), set(), set()
        for j in range(first, length):
            tag = (tags[j][0], 0) if j == first and reset_bit else tags[j]
            glyph = glyphs[j]
            pairs.add((tag, glyph))
            chars.add(tag)
            labels.add(glyph)
            if len(pairs) != len(chars) or len(pairs) != len(labels):
                break
            blocks[j + 1] = min(blocks[j + 1], blocks[first] + 1)
    return blocks[-1]


def valid_cutset(tags, glyphs, cutset, reset_bit):
    for a, b in zip((0,) + cutset, cutset + (len(tags),)):
        local_tags = list(tags[a:b])
        if reset_bit:
            local_tags[0] = (local_tags[0][0], 0)
        if any((local_tags[i - a] == local_tags[j - a]) != (glyphs[i] == glyphs[j])
               for j in range(a + 1, b) for i in range(a, j)):
            return False
    return True


def exhaustive():
    cases = 0
    for n in range(1, 7):
        for chars in product("AB", repeat=n):
            tags = replay.tags(chars, True)
            for glyphs in product((0, 1), repeat=n):
                for reset_bit in (False, True):
                    for k in range(n):
                        if any(valid_cutset(tags, glyphs, cuts, reset_bit)
                               for cuts in combinations(range(1, n), k)):
                            break
                    cuts = cuts_for(tags, glyphs, reset_bit)
                    assert len(cuts) == k == min_blocks(tags, glyphs, reset_bit) - 1
                    assert valid_cutset(tags, glyphs, cuts, reset_bit)
                    cases += 1
    return cases


def anchors(words, source):
    head = source[0]
    return 0, (head if words else head.replace(" ", "")).index(ANCHOR, 1)


def anchor_flags(window):
    """Use literal offsets and require the seven different letter classes."""
    first = window[0] == window[4]
    second = window[1] == window[5]
    return first, second, first and second and len(set(window)) == 7


def check_anchor(window, flags):
    assert flags[2] == all((ANCHOR[a] == ANCHOR[b]) == (window[a] == window[b])
                           for a, b in combinations(range(len(ANCHOR)), 2))


def anchor_scan(bodies):
    masks = Counter()
    exact = []
    double_returns = []
    for panel, body in bodies.items():
        for start in range(inputs.MASK, len(body) - len(ANCHOR) + 1):
            window = body[start:start + len(ANCHOR)]
            flags = anchor_flags(window)
            masks["windows"] += 1
            masks["first_return"] += flags[0]
            masks["second_return"] += flags[1]
            masks["both_returns"] += flags[0] and flags[1]
            masks["exact"] += flags[2]
            check_anchor(window, flags)
            if flags[0] and flags[1]:
                double_returns.append([panel, start])
            if flags[2]:
                exact.append([panel, start])
    return masks, exact, double_returns


def exact_menu(frames, bodies, forms):
    counts = Counter()
    exact = []
    for f in frames:
        body = bodies[f.panel]
        tags = forms[f.spaces]
        glyphs = body[f.start:f.seam] + body[f.tail_start:f.tail_start + f.tail_length]
        result = compare(tags, glyphs, f.cut)
        replay.check(tags, glyphs, f.cut, result)
        word1, word2 = anchors(f.spaces, SOURCE)
        fit1 = anchor_flags(glyphs[word1:word1 + len(ANCHOR)])[2]
        fit2 = anchor_flags(glyphs[word2:word2 + len(ANCHOR)])[2]
        counts["evaluated"] += 1
        counts["first_anchor"] += fit1
        counts["second_anchor"] += fit2
        counts["both_anchors"] += fit1 and fit2
        counts["exact_head"] += result.head_exact
        counts["exact_pair"] += result.conflict is None
        counts["qualified"] += result.qualifies
        if result.conflict is None:
            exact.append([f.panel, f.spaces, f.start, f.gap, result.qualifies])
    return counts, exact


def trail(body, rng):
    prefix, suffix = body[:inputs.MASK], body[inputs.MASK:]
    graph = defaultdict(list)
    original = Counter(zip(suffix, suffix[1:]))
    for a, b in zip(suffix, suffix[1:]):
        graph[a].append(b)
    for choices in graph.values():
        rng.shuffle(choices)
    stack, reverse_path = [suffix[0]], []
    while stack:
        following = graph[stack[-1]]
        if following:
            stack.append(following.pop())
        else:
            reverse_path.append(stack.pop())
    candidate = tuple(reversed(reverse_path))
    assert len(candidate) == len(suffix)
    assert (candidate[0], candidate[-1]) == (suffix[0], suffix[-1])
    assert Counter(candidate) == Counter(suffix)
    assert Counter(zip(candidate, candidate[1:])) == original
    result = prefix + candidate
    assert not any(a == b for a, b in zip(result, result[1:]))
    return result


def qualify(forms, widths):
    for spaces, gap in product(SPACES, (0, 1)):
        tags = forms[spaces]
        cut, tail = widths[spaces]
        alphabet = dict(zip(dict.fromkeys(tags), range(83)))
        glyphs = tuple(alphabet[tag] for tag in tags)
        padding = tuple((50 + (i % 7)) for i in range(inputs.MASK))
        body = padding + glyphs[:cut] + (82,) * gap + glyphs[cut:]
        frame = Frame("E1", spaces, inputs.MASK, gap, cut, tail)
        result, rows = exact_menu([frame], {"E1": body}, forms)
        assert result["qualified"] == 1 and len(rows) == 1
        assert anchor_scan({"E1": body})[0]["exact"] >= 2
        swapped = trail(body, random.Random(SEED))
        assert swapped[:inputs.MASK] == body[:inputs.MASK]
        assert all(not cuts_for(tags, glyphs, state) for state in (False, True))


def minima(frames, bodies, original_frames, forms, physical):
    dists = defaultdict(Counter)
    best = {}
    replay_checks = 0
    for f in frames:
        positions = f.positions()
        glyphs = tuple(bodies[f.panel][pos] for pos in positions)
        tags = forms[f.spaces]
        original = (f.panel, f.spaces, f.start, f.gap) in original_frames
        scopes = ("all", "original") if original else ("all",)
        for target in ("head", "pair"):
            length = f.cut if target == "head" else len(tags)
            selected_tags, selected_glyphs = tags[:length], glyphs[:length]
            for reset_bit in (False, True):
                cuts = cuts_for(selected_tags, selected_glyphs, reset_bit)
                assert min_blocks(selected_tags, selected_glyphs, reset_bit) == len(cuts) + 1
                assert valid_cutset(selected_tags, selected_glyphs, cuts, reset_bit)
                replay_checks += 1
                form = "spaced" if f.spaces else "joined"
                law = "reset-bit" if reset_bit else "keep-bit"
                for scope in scopes:
                    dists[f"{scope}/{target}/{law}"][len(cuts)] += 1
                    key = f"{scope}/{f.panel}/{form}/{target}/{law}"
                    if key not in best or len(cuts) < best[key]["minimum"]:
                        cells = physical[f.panel]
                        best[key] = {"minimum": len(cuts), "start": f.start, "gap": f.gap,
                                     "cuts_at_text_offsets": cuts,
                                     "cut_before_body_cells": [positions[i] for i in cuts],
                                     "cut_pupils": [cells[positions[i]]["coordinates"] for i in cuts]}
    return dists, best, replay_checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true", help="run only target-free sanity checks")
    args = parser.parse_args()
    start = utc()
    clock = perf_counter()
    tiny = exhaustive()
    encodings = {s: encoding(SOURCE, s, "tagged") for s in SPACES}
    forms = {s: encoding[0] for s, encoding in encodings.items()}
    widths = {s: encoding[1:] for s, encoding in encodings.items()}
    qualify(forms, widths)
    if args.preflight:
        print(f"W281 restart preflight passed {tiny} exhaustive checks", utc())
        return
    receipts, messages, atlas, physical = inputs.load()
    _, checked, _ = replay.coordinates(messages, atlas)
    assert physical == checked
    bodies = {p: tuple(cell["value"] for cell in cells) for p, cells in checked.items()}
    frames = [
        Frame(panel, spaces, offset, gap, cut, tail)
        for panel, body in bodies.items()
        for offset in range(inputs.MASK, len(body))
        for spaces, (cut, tail) in widths.items()
        for gap in (0, 1)
        if offset + cut + gap + tail <= len(body)
    ]
    assert len(frames) == len(set(frames))
    primary = json.loads((inputs.ROOT / "results/work/W281/primary.json").read_text(encoding="utf-8"))
    assert primary["inputs"] == receipts
    original = {(row["panel"], row["spaces"], row["head"][0], row["gap"])
                for row in primary["eye_trials"]}
    assert original.issubset({(f.panel, f.spaces, f.start, f.gap) for f in frames})

    eye_pair, pair_rows = exact_menu(frames, bodies, forms)
    eye_anchor, anchor_rows, double_returns = anchor_scan(bodies)
    dists, best, certifications = minima(frames, bodies, original, forms, physical)
    rng = random.Random(SEED)
    null = []
    unique_bodies = defaultdict(set)
    unique_packets = set()
    for _ in range(N_SHUFFLES):
        draw = {p: trail(body, rng) for p, body in bodies.items()}
        for panel, body in draw.items():
            unique_bodies[panel].add(body)
        unique_packets.add(tuple(draw.values()))
        pair, _ = exact_menu(frames, draw, forms)
        anchor, _, _ = anchor_scan(draw)
        null.append({"pair": pair, "anchor": anchor})
    p_pair = (1 + sum(r["pair"]["qualified"] >= eye_pair["qualified"] for r in null)) / (len(null) + 1)
    p_anchor = (1 + sum(r["anchor"]["exact"] >= eye_anchor["exact"] for r in null)) / (len(null) + 1)
    report = {
        "started_utc": start, "ended_utc": utc(), "wall_seconds": perf_counter() - clock,
        "inputs": receipts, "tiny_checks": tiny, "cut_certifications": certifications,
        "expanded_frames": Counter(f"{'spaced' if f.spaces else 'joined'}/{f.gap}" for f in frames),
        "eye_pair": eye_pair, "eye_pair_matches": pair_rows, "eye_anchor": eye_anchor,
        "anchor_hits": anchor_rows, "both_lag4_returns": double_returns,
        "minimum_restart_distributions": dists, "best_by_scope_panel_form": best,
        "null_seed": SEED, "null_unique_bodies": {p: len(draws) for p, draws in unique_bodies.items()},
        "null_unique_packets": len(unique_packets), "null": null, "p_pair": p_pair, "p_anchor": p_anchor,
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("tiny_checks", "cut_certifications", "expanded_frames",
                                                   "eye_pair", "eye_anchor", "p_pair", "p_anchor",
                                                   "wall_seconds")}, indent=2))


if __name__ == "__main__":
    main()
