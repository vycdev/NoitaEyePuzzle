"""Project relaxed glyph-return paths to signed move-support clauses.

A positive literal 1 + letter*n + position means that the post-advance
position is in the letter's move support. The pass receives no reset or rows.
"""
from collections import Counter
from dataclasses import dataclass

PROBE_GAP = 6
MAX_CUT_WIDTH = 8
WAVES = 3


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def advance(bitmask, n):
    return (bitmask >> 1) | ((bitmask & 1) << (n - 1))


def retreat(bitmask, n, all_sites):
    return ((bitmask << 1) & all_sites) | (bitmask >> (n - 1))


@dataclass(frozen=True)
class ReturnPath:
    letters: tuple
    sites: tuple


def return_paths(case):
    """Consecutive returns suffice to partition each glyph's observed trajectory."""
    all_sites = (1 << case.n) - 1
    windows = set()
    count = 0
    for text, glyphs in zip(case.crib, case.ciphertext, strict=True):
        seen = {}
        reads = [case.readers[x] for x in text]
        for t, glyph in enumerate(glyphs):
            start = seen.get(glyph)
            seen[glyph] = t
            if start is None:
                continue
            count += 1
            layers = (1 << reads[start],
                      *(all_sites ^ (1 << p) for p in reads[start + 1:t]),
                      1 << reads[t])
            windows.add(ReturnPath(tuple(text[start:t]), layers))
    return sorted(windows, key=lambda w: (len(w.letters), w.letters, w.sites)), count


def adjacent_rows(case):
    """Allowed destinations per letter and post-advance source, from step 1595."""
    n = case.n
    rows = [[(1 << n) - 1] * n for _ in range(case.a)]
    for text, glyphs in zip(case.crib, case.ciphertext, strict=True):
        for t, (x, y) in enumerate(zip(text, text[1:])):
            q, dest = (case.readers[x] - 1) % n, case.readers[y]
            if glyphs[t] != glyphs[t + 1]:
                rows[x][q] &= ~(1 << dest)
                continue
            rows[x][q] &= 1 << dest
            for source in range(n):
                if source != q:
                    rows[x][source] &= ~(1 << dest)
    return tuple(map(tuple, rows))


def initial_units(rows, n):
    result = set()
    for x, row in enumerate(rows):
        for q, dests in enumerate(row):
            pos = 1 << q
            v = 1 + x * n + q
            incoming_moves = any(mask & pos for p, mask in enumerate(row) if p != q)
            if not dests & pos:
                result.add(v)
            if not dests & ~pos or not incoming_moves:
                result.add(-v)
    return result


def close_units(units, clauses, n, a, width):
    """Ordinary unit propagation with the support cardinality consequences."""
    fixed = set(units)
    while True:
        if any(-lit in fixed for lit in fixed):
            return None
        added = set()
        for x in range(a):
            row = range(1 + x * n, 1 + (x + 1) * n)
            on = sum(v in fixed for v in row)
            undecided = [v for v in row if v not in fixed and -v not in fixed]
            if on > width or (on == 1 and not undecided):
                return None
            if on == width or (on == 0 and len(undecided) == 1):
                added.update(-v for v in undecided)
            if on == 1 and len(undecided) == 1:
                added.update(undecided)
        for clause in clauses:
            if not fixed.isdisjoint(clause):
                continue
            remaining = [lit for lit in clause if -lit not in fixed]
            if not remaining:
                return None
            if len(remaining) == 1:
                added.add(remaining[0])
        if added <= fixed:
            return fixed
        fixed.update(added)


def restrict_rows(rows, fixed, n):
    restricted = []
    for x, row in enumerate(rows):
        first = 1 + x * n
        inactive = sum(1 << q for q in range(n) if -(first + q) in fixed)
        active = sum(1 << q for q in range(n) if first + q in fixed)
        moving_sources = row if not (inactive or active) else tuple(
            mask & (1 << q) if inactive & (1 << q) else
            mask & ~(inactive | (active & (1 << q)))
            for q, mask in enumerate(row))
        restricted.append(moving_sources)
    return restricted


def edge_labels(n, a):
    """An edge requires an inactive fixed point or two active move endpoints."""
    return [[[
        1 << (2 * (x * n + q) + 1) if q == dest else
        (1 << (2 * (x * n + q))) | (1 << (2 * (x * n + dest)))
        for dest in range(n)] for q in range(n)] for x in range(a)]


def signed_labels(mask):
    return (-(j // 2 + 1) if j % 2 else j // 2 + 1 for j in bits(mask))


def reachable(window, rows, n, labels):
    """Return backward-viable layers and the literals common to all paths."""
    letters, sites = window.letters, window.sites
    all_sites = (1 << n) - 1
    back = [0] * len(sites)
    back[-1] = sites[-1]
    for t in range(len(letters) - 1, -1, -1):
        row, target = rows[letters[t]], back[t + 1]
        sources = advance(sites[t], n)
        live = sum(1 << q for q in bits(sources) if row[q] & target)
        if not live:
            return None, 0
        back[t] = retreat(live, n, all_sites)

    unavoidable = {next(bits(back[0])): 0}
    for t, x in enumerate(letters):
        following = {}
        for p, required in unavoidable.items():
            q = (p - 1) % n
            for dest in bits(rows[x][q] & back[t + 1]):
                if following.get(dest) == 0:
                    continue
                through = required | labels[x][q][dest]
                following[dest] = following.get(dest, through) & through
        unavoidable = following
    return back, unavoidable[next(bits(sites[-1]))]


def cuts(window, back, n):
    """Hit the pure-advance trace before it leaves a viable layer or two ends disagree."""
    letters, sites = window.letters, window.sites
    gap = len(letters)
    start, end = next(bits(sites[0])), next(bits(sites[-1]))
    if (start - gap) % n != end and gap <= MAX_CUT_WIDTH:
        for t in range(gap + 1):
            yield {1 + x * n + (start - j - 1 if j < t else end + gap - j - 1) % n
                   for j, x in enumerate(letters)}

    for t in range(1, gap + 1):
        if not back[t] & (1 << ((start - t) % n)):
            yield {1 + letters[j] * n + (start - j - 1) % n for j in range(t)}
            break
    for t in range(gap - 1, -1, -1):
        if not sites[t] & (1 << ((end + gap - t) % n)):
            yield {1 + letters[j] * n + (end + gap - j - 1) % n for j in range(t, gap)}
            break


def subsume(clauses):
    by_literal = {}
    kept = []
    for clause in sorted(clauses, key=lambda c: (len(c), tuple(sorted(c)))):
        if any(previous <= clause for lit in clause for previous in by_literal.get(lit, ())):
            continue
        kept.append(sorted(clause))
        if not clause:
            break
        for lit in clause:
            by_literal.setdefault(lit, []).append(clause)
    return kept


def derive(case, width):
    n, a = case.n, case.a
    assert not case.names and not case.moves
    windows, count = return_paths(case)
    rows = adjacent_rows(case)
    initial = initial_units(rows, n)
    baseline = close_units(initial, (), n, a, width)
    labels = edge_labels(n, a)
    clauses = set()
    passes = []
    fixed = baseline
    for _ in range(WAVES):
        if fixed is None:
            clauses.add(frozenset())
            break
        before = len(clauses)
        base_rows = restrict_rows(rows, fixed, n)
        probes = {}

        def emit(literals):
            clause = frozenset(literals)
            if (len(clause) <= MAX_CUT_WIDTH and fixed.isdisjoint(clause)
                    and all(-lit not in clause for lit in clause)):
                clauses.add(frozenset(lit for lit in clause if -lit not in fixed))

        for window in windows:
            back, necessary = reachable(window, base_rows, n, labels)
            if back is None:
                emit(())
                break
            for lit in signed_labels(necessary):
                emit((lit,))
            for clause in cuts(window, back, n):
                emit(clause)
            if len(window.letters) > PROBE_GAP:
                continue
            for x in sorted(set(window.letters)):
                for v in range(1 + x * n, 1 + (x + 1) * n):
                    if v in fixed or -v in fixed:
                        continue
                    for assumed in (v, -v):
                        if assumed not in probes:
                            units = close_units(fixed | {assumed}, (), n, a, width)
                            probes[assumed] = None if units is None else restrict_rows(rows, units, n)
                        trial = probes[assumed]
                        if trial is None:
                            emit((-assumed,))
                            continue
                        viable, implied = reachable(window, trial, n, labels)
                        if viable is None:
                            emit((-assumed,))
                        else:
                            for lit in signed_labels(implied):
                                emit((-assumed, lit))
        passes.append(dict(new_clauses=len(clauses) - before, support_probes=len(probes)))
        following = close_units(baseline, clauses, n, a, width)
        if following == fixed:
            break
        fixed = following

    # Export every newly fixed bit as a unit, then remove subsumed clauses.
    if fixed is None:
        clauses.add(frozenset())
    else:
        clauses.update(frozenset((lit,)) for lit in fixed - baseline)
    final = subsume(clauses)
    return dict(clauses=final, windows=count, distinct_windows=len(windows),
                windows_by_gap=dict(sorted(Counter(len(w.letters) for w in windows).items())),
                length_counts=dict(sorted(Counter(map(len, final)).items())),
                waves=passes, baseline_units=sorted(baseline or ()),
                final_units=sorted(fixed or ()), proved_conflict=not all(final))


def support(rows, n):
    return {1 + x * n + p if p != old else -(1 + x * n + p)
            for x, row in enumerate(rows) for p, old in enumerate(row)}


def verify_key(derived, rows, n):
    signature = support(rows, n)
    for clause in derived["clauses"]:
        if signature.isdisjoint(clause):
            raise AssertionError(f"PATH-UNSOUND: valid support violates clause {clause}")
    if not set(derived["final_units"]) <= signature:
        raise AssertionError("PATH-UNSOUND: unit propagation excludes a valid support")
    false_bits = {lit for lit in signature if lit < 0}
    baseline = false_bits.intersection(derived["baseline_units"])
    final = false_bits.intersection(derived["final_units"])
    assert baseline <= final
    return dict(false_bits=len(false_bits), baseline_false_fixed=len(baseline),
                final_false_fixed=len(final), additional_false_fixed=len(final - baseline),
                final_false_fraction=len(final) / len(false_bits) if false_bits else 0,
                additional_false_fraction=len(final - baseline) / len(false_bits) if false_bits else 0)
