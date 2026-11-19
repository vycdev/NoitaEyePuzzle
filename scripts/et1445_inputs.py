"""Build the synthetic opening tree, copy classes, and Noita puzzle packets."""
from fractions import Fraction
from itertools import combinations
import random

from cr1413_common import trajectory_graph
from lb1394_common import LENGTHS, ROOT, load, pin, write
from pt1436_gate import need, physical

WORK = ROOT / "generated/et1445"
OUT = ROOT / "results/eyeties_1445_20261119"
ASSETS = ROOT / "generated/pt1436/assets"
GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
WINDOWS = ROOT / "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
FRACTIONS = {"1_4": Fraction(1, 4), "1_8": Fraction(1, 8),
             "0": Fraction(0), "3_8": Fraction(3, 8)}
SHUFFLE_SEED = 144500373


def prefixes(rung, lengths=LENGTHS):
    quota = [n * FRACTIONS[rung] for n in lengths]
    counts = [int(x) for x in quota]
    order = sorted(range(len(counts)), key=lambda i: (counts[i] - quota[i], i))
    for body in order[:round(sum(quota)) - sum(counts)]:
        counts[body] += 1
    return counts


def partition(edges):
    parent = {}

    def root(pos):
        parent.setdefault(pos, pos)
        while pos != parent[pos]:
            parent[pos] = parent[parent[pos]]
            pos = parent[pos]
        return pos

    for left, right in edges:
        a, b = sorted((root(left), root(right)))
        parent[b] = a
    groups = {}
    for pos in sorted(parent):
        groups.setdefault(root(pos), []).append(pos)
    return list(groups.values())


def window_edges(specs):
    return sorted({((row["i"], row["s"] + k), (row["j"], row["t"] + k))
                   for row in specs for k in range(row["n"])})


def opening_edges(pairs):
    return sorted({((i, t), (j, t)) for i, j, k in pairs for t in range(k)})


def reached(classes, counts):
    by_body = [0] * len(counts)
    for group in classes:
        if any(t < counts[b] for b, t in group):
            for b, t in group:
                by_body[b] += int(t >= counts[b])
    return by_body


def geometry():
    parent = load(GEOMETRY)
    specs = load(WINDOWS)["selections"]["S3"]["original_windows"]
    need(tuple(parent["lengths"]) == LENGTHS and len(specs) == 18, "Unexpected source geometry")
    need(specs == [{k: v for k, v in row.items() if k != "offset"}
                   for row in parent["S3"]["windows"]], "Window inventories disagree")
    pairs = parent["opening_pairs"]
    openings = opening_edges(pairs)
    copies = window_edges(specs)
    groups = partition([*openings, *copies])
    need(sum(len(row) - 1 for row in partition(openings)) == 109, "Unexpected opening rank")

    # Select a wrong-offset control from geometry alone. Each shuffled copy
    # class can contain at most one 3/8 anchor so it cannot trivially
    # contradict two supplied letters before the solver runs.
    rng = random.Random(SHUFFLE_SEED)
    longest = prefixes("3_8")
    # Keep one shifted copy's anchors isolated. Body 0 appears only in
    # window 0, and all other starts in body 2 follow its shifted target.
    anchor_start = prefixes("1_4")[0] - 1
    for attempt in range(1, 1001):
        wrong = []
        anchor_target = rng.randint(longest[2], LENGTHS[2] - specs[0]["n"] - 28)
        anchor_end = anchor_target + specs[0]["n"]
        for row in specs:
            shifted = dict(row)
            if row["id"] == 0:
                shifted.update(s=anchor_start, t=anchor_target)
            else:
                for body, offset in (("i", "s"), ("j", "t")):
                    b = row[body]
                    start = anchor_end if b == 2 else longest[b]
                    shifted[offset] = rng.choice([x for x in range(start, LENGTHS[b] - row["n"] + 1)
                                                  if x != row[offset]])
            wrong.append(shifted)
        false_copies = window_edges(wrong)
        false_groups = partition([*openings, *false_copies])
        if (not set(false_copies) & set(copies) and any(reached(false_groups, longest)) and
                all(sum(t < longest[b] for b, t in group) <= 1
                    for group in partition(false_copies))):
            break
    else:
        raise ValueError("Could not construct the frozen shifted-window control")

    payload = dict(opening_pairs=pairs, opening_tree=parent["opening_tree"],
                   original_windows=specs, shuffled_windows=wrong,
                   seed=SHUFFLE_SEED, shuffle_attempt=attempt)
    for name, edges, classes in (("true", sorted(set(openings + copies)), groups),
                                 ("shuffled", sorted(set(openings + false_copies)), false_groups)):
        payload[name] = dict(edges=edges, classes=classes,
                             independent_ties=sum(len(row) - 1 for row in classes),
                             tied_positions=sum(map(len, classes)))
        coverage = {}
        for rung in FRACTIONS:
            counts = prefixes(rung)
            added = reached(classes, counts)
            tail = sum(LENGTHS) - sum(counts)
            coverage[rung] = dict(prefixes=counts, known=sum(counts), added=sum(added),
                                  per_body_added=added, tail=tail, tail_fraction=sum(added) / tail)
        payload[name]["coverage"] = coverage
    write(OUT / "TIES.json", payload)
    return payload


def lcp(left, right):
    return next((t for t, (x, y) in enumerate(zip(left, right)) if x != y),
                min(len(left), len(right)))


def ties_hold(bodies, classes):
    return all(len({bodies[b][t] for b, t in group}) == 1 for group in classes)


def shape(text, geom):
    """Copy earliest source letters through overlapping windows and opening groups."""
    groups = geom["true"]["classes"]
    representative = {pos: group[0] for group in groups for pos in group}

    def rep(b, t):
        return representative.get((b, t), (b, t))

    chosen = {group[0]: text[group[0][0]][group[0][1]] for group in groups}
    forks = {}
    for i, j, depth in geom["opening_pairs"]:
        a, b = rep(i, depth), rep(j, depth)
        need(a != b, "Opening divergence conflicts with copy geometry")
        forks.setdefault(a, set()).add(b)
        forks.setdefault(b, set()).add(a)
    fixed = {}
    for pos in sorted(forks):
        original = chosen.get(pos, text[pos[0]][pos[1]])
        disallowed = {fixed[peer] for peer in forks[pos] if peer in fixed}
        fixed[pos] = next(x for x in [original, *range(27)] if x not in disallowed)
    chosen.update(fixed)
    shaped = [[chosen.get(rep(b, t), x) for t, x in enumerate(row)] for b, row in enumerate(text)]
    need(ties_hold(shaped, groups), "Copy overwrite failed")
    need(all(lcp(shaped[i], shaped[j]) == depth for i, j, depth in geom["opening_pairs"]),
         "Plaintext opening tree differs")
    return shaped


def encrypt(bodies, key):
    n = len(key["q"])
    readers = [n * x // len(key["T"]) for x in range(len(key["T"]))]
    ciphertext, decks = [], []
    for body in bodies:
        deck = key["q"][:]
        cards, trajectory = [], []
        for x in body:
            trajectory.append(deck)
            cards.append(deck[readers[x]])
            deck = [deck[(s + 1) % n] for s in key["T"][x]]
        ciphertext.append(cards)
        decks.append(trajectory)
    return ciphertext, decks


def plant(tag, path, witness, geom):
    original = load(path)
    source_key = load(witness)
    physical(source_key, original)
    shaped = shape(source_key["plaintext"], geom)
    key = dict(q=source_key["q"], T=source_key["T"], plaintext=shaped)
    ciphertext, _ = encrypt(shaped, key)
    case = dict(ciphertext=ciphertext, language=original["language"])
    blank = [[-1] * len(body) for body in shaped]
    physical(key, dict(case, crib=blank))
    need(all(lcp(ciphertext[i], ciphertext[j]) == d for i, j, d in geom["opening_pairs"]),
         "Ciphertext opening tree differs")
    need(all(x != y for row in ciphertext for x, y in zip(row, row[1:])),
         "Illegal adjacent card repeat")
    inp, ans = (WORK / "inputs" / f"{tag}.{suffix}.json" for suffix in ("case", "key"))
    write(inp, case)
    write(ans, key)
    shuffled_mismatches = sum(shaped[i][s] != shaped[j][t]
                              for (i, s), (j, t) in window_edges(geom["shuffled_windows"]))
    need(shuffled_mismatches > 0, "Shuffled windows match the planted text")
    return dict(packet=pin(inp), planted=pin(ans), original=pin(path), original_key=pin(witness),
                overwritten=sum(a != b for old, new in zip(source_key["plaintext"], shaped)
                                for a, b in zip(old, new)), opening_lcp_checks=36,
                shuffled_wrong_edges=shuffled_mismatches)


def spread(known, classes):
    output = [row[:] for row in known]
    for group in classes:
        anchors = {known[b][t] for b, t in group if known[b][t] >= 0}
        if len(anchors) > 1:
            return None
        if anchors:
            x, = anchors
            for b, t in group:
                output[b][t] = x
    return output


def tie_file(tag, classes):
    path = WORK / "inputs" / f"{tag}.ties.txt"
    # A zero class count is the native empty-tie control.
    return lines(path, [[len(classes)], *([len(group), *(v for pos in group for v in pos)]
                                           for group in classes)])


def lines(path, fields):
    path.write_text("".join(" ".join(map(str, line)) + "\n" for line in fields))
    return path


def packet(tag, case, budget, *, pinned_key=None, observer=None, n=29, a=27,
           width=3911, node_limit=0, enum_limit=0):
    blank = [-1] * n
    q, moves = (blank, [blank] * a) if pinned_key is None else (pinned_key["q"], pinned_key["T"])
    known, ciphertext = case["crib"], case["ciphertext"]
    reps, edges, observations = trajectory_graph(ciphertext, known, [n*x//a for x in range(a)])
    tracker = "-"
    if observer is not None:
        replay, decks = encrypt(observer["plaintext"], observer)
        need(replay == ciphertext, "Tracker must match synthetic ciphertext")
        tracker = WORK / "inputs" / f"{tag}.tracker.txt"
        children = {state for _, state, _ in edges}
        detached = [(i, *decks[b][t]) for i, (b, t) in enumerate(reps)
                    if i and i not in children]
        lines(tracker, [observer["q"], *observer["T"], *detached])
    lang = case["language"]
    fields = [[n, a, 4, budget, enum_limit, 1445, 0], q, *moves,
              [len(reps), len(edges), len(observations)], *edges, *observations, [0], [len(known)]]
    for ct, mask in zip(ciphertext, known, strict=True):
        fields.extend([[len(ct)], ct, mask])
    fields.extend([[ASSETS / f"lm_{lang}.bin"], [0], ["-"],
                   [ASSETS / f"S_{lang}.bin"], [width],
                   [tracker, node_limit, "frequent"]])
    return lines(WORK / "inputs" / f"{tag}.txt", fields)
