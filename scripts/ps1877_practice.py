"""Continuous-source plants and offset controls for the Noita phrase scanner."""

from collections import Counter, defaultdict, deque
from hashlib import sha256
from itertools import combinations
from random import Random

import numpy as np

from ps1877_receipts import check
from ps1877_scan import Budget, Component, JoinLimit, RepeatIndex, compare, digits, score
from ps1877_sources import text_cell
from ts1875_practice import LAWS, LENGTHS
from ts1875_sources import ALPHABET
from ts1875_tree import forks, glyph_windows, isomorphic, postfork_ties, trim


def seed(label):
    return int.from_bytes(sha256(f"Noita/1877/v1/{label}".encode()).digest()[:8], "big")


def encode(rows, law, label):
    """Step 1875's practice harness with this run's clock and seed namespace."""
    from el1774_model import paired_moves, proposal, universal_no_double, verify_archive_predicates
    from fm1577_common import decrypt, encrypt
    from nj1775_model import bank, separated

    readers = bank("no-adjacent", seed(f"{label}/{law}/readers"), k=len(ALPHABET))
    assert separated(readers, 83)
    reset, _, moves, _, rejects = paired_moves(law, readers, readers, seed(f"{label}/{law}/moves"),
                                               lambda: check(1))
    verify_archive_predicates(law, reset, moves, readers[:len(moves)])
    generator = Random(seed(f"{label}/{law}/extra_rows"))
    for letter in range(len(moves), len(readers)):
        move = proposal(law, letter, generator)
        while not universal_no_double(move, letter, readers):
            check(1)
            rejects += 1
            move = proposal(law, letter, generator)
        moves.append(move)
    assert all(universal_no_double(row, i, readers) for i, row in enumerate(moves))
    assert all(sorted(row) == list(range(83)) for row in moves)
    text = [[ALPHABET.index(char) for char in row] for row in rows]
    cipher = encrypt(text, reset, moves, readers)
    assert decrypt(cipher, reset, moves, readers) == text
    for clear, encoded in zip(text, cipher, strict=True):
        physical = deque(reset)
        for letter, glyph in zip(clear, encoded, strict=True):
            assert physical[readers[letter]] == glyph
            physical.rotate(-1)
            physical = deque(physical[src] for src in moves[letter])
    return cipher, rejects


def detect(cipher, pairs):
    """Exact equality-signature index for step 1875's 25–34-glyph detector."""
    def pattern(row):
        first = {}
        return tuple(first.setdefault(g, i) for i, g in enumerate(row))

    by_message = []
    for row in cipher:
        groups = defaultdict(list)
        for p in range(1, len(row) - 24):
            groups[pattern(row[p:p+25])].append(p)
        by_message.append(groups)
    result = []
    for a, b, depth in pairs:
        x, y = cipher[a], cipher[b]
        for signature, starts in by_message[a].items():
            for p in starts:
                if p <= depth:
                    continue
                for q in by_message[b].get(signature, ()):
                    if q <= depth or p == q:
                        continue
                    if p > depth + 1 and q > depth + 1 and isomorphic(x[p-1:p+25], y[q-1:q+25]):
                        continue
                    width = 25
                    limit = min(len(x)-p, len(y)-q)
                    while width < min(limit, 35) and isomorphic(x[p:p+width+1], y[q:q+width+1]):
                        width += 1
                    if width <= 34:
                        result.append((a, p, b, q, width))
    return sorted(result, key=lambda w: (w[0], w[2], w[1], w[3]))


def choose_geometry(cipher, windows):
    """Keep at most 18 detector windows, favouring repeated equality patterns."""
    def key(window):
        a, p, b, q, w = window
        return (w - len(set(cipher[a][p:p+w])), w,
                -sum(x == y for x, y in zip(cipher[a][p:p+w], cipher[b][q:q+w])),
                -a, -b, -p, -q)
    return sorted(sorted(windows, key=key, reverse=True)[:18],
                  key=lambda w: (w[0], w[2], w[1], w[3]))


def shifts(windows, pairs, caps, count):
    """Move the second offset together within each same-pair, same-lag group."""
    pair_forks = {(a, b): d for a, b, d in pairs}
    grouped = defaultdict(list)
    for i, (a, p, b, q, _) in enumerate(windows):
        grouped[a, b, q-p].append(i)
    options = []
    for (a, b, _), group in grouped.items():
        low = max(-12, *(pair_forks[a, b]+1-windows[i][3] for i in group))
        high = min(12, *(caps[b]-windows[i][3]-windows[i][4] for i in group))
        legal = [delta for delta in range(low, high + 1) if delta]
        assert legal
        options.append((group, legal))
    generator = Random(seed("shifted-geometries"))
    for _ in range(count):
        moved = [None] * len(windows)
        for group, legal in options:
            delta = generator.choice(legal)
            for i in group:
                a, p, b, q, width = windows[i]
                moved[i] = (a, p, b, q+delta, width)
        yield moved


def controls(geometry, count=100):
    result = [dict(kind="shifted", windows=windows)
              for windows in shifts(geometry["windows"], geometry["pairs"], geometry["lengths"], count)]
    for i in range(count):
        if i % 10 == 0:
            check(1)
        law = LAWS[i % len(LAWS)]
        generator = Random(seed(f"random/{i}/text"))
        rows = ["".join(generator.choices(ALPHABET, k=n)) for n in LENGTHS]
        cipher, rejects = encode(rows, law, f"random/{i}")
        pairs = forks(cipher)
        windows = detect(cipher, pairs)
        if i < len(LAWS):
            assert windows == glyph_windows(cipher, pairs)
        result.append(dict(kind="random-text", law=law, detected=len(windows),
                           windows=choose_geometry(cipher, windows), row_rejects=rejects))
    return result


def motif_options(index, width=25):
    repeated = index.repeated_positions(width)
    borders = np.r_[0, np.flatnonzero(repeated.keys[1:] != repeated.keys[:-1])+1, len(repeated.keys)]
    return repeated.ids, [(int(lo), int(hi)) for lo, hi in zip(borders, borders[1:]) if hi-lo >= 2]


def potential_starts(index, point, min_offset, max_offset, length):
    lo, hi = index.start.searchsorted([point-max_offset, point-min_offset+1])
    return [i for i in range(lo, hi) if index.remain[i] >= length]


def pick_group(index, positions, groups, slots, generator, blocked):
    """Choose naturally repeated copies with one edge fixed by each passage end."""
    a, *others = slots
    for lo, hi in groups:
        if hi-lo < len(slots):
            continue
        points = generator.sample(positions[lo:hi].tolist(), min(18, hi-lo))
        for p_abs in points:
            left = potential_starts(index, p_abs, 1, 15, LENGTHS[a])
            if not left:
                continue
            generator.shuffle(left)
            for start in left:
                if start in blocked:
                    continue
                head = index.source.passage(start, LENGTHS[a])
                p = p_abs-int(index.start[start])
                supplied = [start]
                specs = []
                used = {p_abs}
                for b in others:
                    matched = False
                    for q_abs in points:
                        if q_abs in used:
                            continue
                        right = potential_starts(index, q_abs, LENGTHS[b]-34, LENGTHS[b]-25, LENGTHS[b])
                        generator.shuffle(right)
                        for end in right:
                            if end in blocked or end in supplied:
                                continue
                            q = q_abs-int(index.start[end])
                            w = LENGTHS[b]-q
                            tail = index.source.passage(end, LENGTHS[b])
                            if (head[:p-1] == tail[:p-1] and head[p-1] != tail[p-1]
                                    and head[p:p+w] == tail[q:q+w]):
                                supplied.append(end)
                                used.add(q_abs)
                                specs.append((a, p, b, q, w))
                                matched = True
                                break
                        if matched:
                            break
                    if not matched:
                        break
                if len(supplied) == len(slots):
                    return supplied, specs
    raise RuntimeError(f"No held-out repeat cluster for {slots}")


def choose_plant(index, case, blocked):
    generator = Random(seed(f"plant/{case}/source"))
    points, groups = motif_options(index)
    chosen, planned = [], []
    for slots in ((0, 1), (2, 3), (4, 5), (6, 7, 8)):
        generator.shuffle(groups)
        rows, windows = pick_group(index, points, groups, slots, generator, blocked | set(chosen))
        chosen.extend(rows)
        planned.extend(windows)
    assert len(chosen) == len(set(chosen)) == 9 and len(planned) == 5
    blocked.update(chosen)
    return tuple(chosen), planned


def planted_join_catalog(index, windows):
    """Return the nonempty spanning joins as a factorized candidate catalog."""
    from ps1877_scan import split_components

    witnesses = []
    for group in split_components(windows):
        component = Component(index, LENGTHS, group)
        live = component.live
        joined, capped = [], []
        mask = live
        while mask:
            vertices = {group[i][j] for i in digits(mask) for j in (0, 2)}
            if vertices == set(component.variables):
                try:
                    budget = Budget(3000)
                    domains, edges, conflict = component.domains(mask, budget)
                    if not conflict and next(component.join(domains, edges, budget), None) is not None:
                        joined.append(mask)
                except JoinLimit:
                    capped.append(mask)
            mask = (mask - 1) & live
        witnesses.append(dict(windows=group, variables=component.variables,
                              nonempty_masks=joined, capped_masks=capped))
    return witnesses


def grade_plant(factors, literal):
    """Test the planted tuple against the already-generated join catalog."""
    covered = set()
    for row in factors:
        mask = sum(1 << i for i, w in enumerate(row["windows"]) if w in literal)
        row["literal_mask"] = mask
        row["recovered"] = mask in row["nonempty_masks"]
        if row["recovered"]:
            covered.update(row["variables"])
    return covered == set(range(9))


def plants(sources):
    receipts = []
    for source_id, source in enumerate(sources):
        # Change the letter policy on the second cut; both use only source word starts.
        blocked = set()
        for cut, mode in enumerate(("letters", "folded_letters")):
            check(1)
            case = 2*source_id+cut
            cell = text_cell(source.chunks, mode)
            index = RepeatIndex(cell)
            target, planned = choose_plant(index, case, blocked)
            rows = [cell.passage(i, n) for i, n in zip(target, LENGTHS, strict=True)]
            plain_forks = forks(rows)
            decks = []
            for law in LAWS:
                from cz1759_model import signature_hits

                cipher, rejects = encode(rows, law, f"plant/{case}")
                pairs = forks(cipher)
                assert pairs == plain_forks
                observed = detect(cipher, pairs)
                assert observed == glyph_windows(cipher, pairs)
                assert set(planned) <= set(observed)
                # The five source constraints were drawn in this observable
                # boundary class. Include all detections in the class.
                depths = {(a, b): d for a, b, d in pairs}
                geometry = [(a, p, b, q, w) for a, p, b, q, w in observed
                            if min(p, q) == depths[a, b]+1
                            and (p+w == LENGTHS[a] or q+w == LENGTHS[b])]
                secondary = signature_hits(cipher)
                # The observed scan uses the same window scorer as the Eye pass.
                scanned = compare(index, LENGTHS, geometry)
                factors = planted_join_catalog(index, geometry)
                matched = score(index, target, LENGTHS, geometry, pairs, postfork_ties(cipher, pairs))
                literal = {geometry[i] for i in matched["full"]}
                recovered = grade_plant(factors, literal)
                recovered = (recovered and set(planned) <= set(literal)
                             and scanned["full"][0] >= len(literal))
                decks.append(dict(law=law, detected=len(observed), selected=len(geometry),
                                  selected_geometry=geometry, step1761_detected=len(secondary),
                                  step1761_planned=sum(w in secondary for w in planned),
                                  full=len(matched["full"]), trimmed=len(matched["trimmed"]),
                                  literal_geometry=sorted(literal), scan=scanned, factors=factors,
                                  recovered=recovered, row_rejects=rejects))
            receipts.append(dict(case=case, edition=source.edition, mode=mode, starts=target,
                                 planted=planned, rows_sha256=sha256("".join(rows).encode()).hexdigest(),
                                 decks=decks))
            index.view.cache_clear()
            index.relation.cache_clear()
    return dict(cases=receipts, recovered={law: sum(d["recovered"] for c in receipts
                                                 for d in c["decks"] if d["law"] == law)
                                          for law in LAWS})


def oracle():
    """Compare the indexed joins and forced caps with independent full enumeration."""
    from itertools import product
    from ps1877_scan import maximize

    generator = Random(seed("tiny-oracle"))
    for case in range(90):
        text = " ".join(generator.choices(("aaa", "aab", "bca", "bab"), k=11))
        cell = text_cell([("tiny", text)], "letters")
        lengths = (6, 7, 8)
        index = RepeatIndex(cell)
        windows = [(a, generator.randrange(3), b, generator.randrange(3), generator.randrange(1, 5))
                   for a, b in combinations(range(3), 2) for _ in range(generator.randrange(1, 4))]
        assignments = product(*(index.legal(n).tolist() for n in lengths))
        expected = 0
        for binding in assignments:
            rows = [cell.passage(i, n) for i, n in zip(binding, lengths, strict=True)]
            got = sum(cell.starts[binding[a]]+p != cell.starts[binding[b]]+q
                      and rows[a][p:p+w] == rows[b][q:q+w] for a, p, b, q, w in windows)
            expected = max(expected, got)
        for limit in (6500, 2):
            actual = maximize(index, lengths, windows, limit=limit)
            assert actual["lower"] <= expected <= actual["upper"], (case, expected, actual)
            if limit == 6500:
                assert actual["lower"] == actual["upper"] == expected, (case, expected, actual)
        index.view.cache_clear()
        index.relation.cache_clear()
    return dict(exhaustive_cases=90, bounded_intervals_checked=90)
