"""Necessary position-support constraints from named reset trajectories."""

from collections import Counter, defaultdict
from dataclasses import dataclass

from rp1598_clauses import ReturnPath, adjacent_rows, bits, close_units, initial_units, subsume
from sp1809_support import case_from, support_bit

SHORT = 4
FULL_SPLIT = 24


@dataclass
class Anchors:
    clauses: list
    arcs: tuple
    windows: list
    short: list
    counts: dict


def extract(packet):
    case = case_from(packet)
    n = case.n
    all_sites = (1 << n) - 1
    reset = packet["reset"]
    inverse = {g: p for p, g in enumerate(reset)}
    arcs = [list(row) for row in adjacent_rows(case)]
    arcs[0] = [1 << p if mask & (1 << p) else 0 for p, mask in enumerate(arcs[0])]
    clauses = set()
    windows = set()
    counts = Counter()

    def touch(trace):
        clauses.add(frozenset(trace))

    def no_single(trace):
        visits = Counter(trace)
        for cell, times in visits.items():
            if times == 1:
                clauses.add(frozenset(-bit if bit == cell else bit for bit in visits))

    for text, glyphs in zip(case.crib, case.ciphertext, strict=True):
        seen = {}
        reads = [case.readers[x] for x in text]
        phases = [(p + t) % n for t, p in enumerate(reads)]
        phase_seen = defaultdict(dict)
        trace_cache = {}

        def trace(phase, start, end):
            if phase not in trace_cache:
                trace_cache[phase] = [support_bit(n, x, (phase-t-1) % n) if x else None
                                      for t, x in enumerate(text)]
            return [lit for lit in trace_cache[phase][start:end] if lit is not None]

        def endpoint(phase, start, end, glyph):
            # Impose the earliest departure indicated by any other observation
            # on the otherwise untouched forward path.
            for t in range(start, end):
                if phases[t] == phase and glyphs[t] != glyph:
                    touch(trace(phase, start, t))
                    return

        for end, (phase, glyph) in enumerate(zip(phases, glyphs, strict=True)):
            root = inverse[glyph]
            same = phase == root
            counts["sightings"] += 1
            counts["reset_matches" if same else "reset_deviations"] += 1
            if same:
                no_single(trace(phase, 0, end))
            else:
                # The actual card must have departed its own clean path.
                # The different reset card predicted at the reader must
                # also have departed its clean path at least once.
                touch(trace(root, 0, end))
                touch(trace(phase, 0, end))

            start, origin, start_read = seen.get(glyph, (0, root, False))
            seen[glyph] = (end, phase, True)
            gap = end - start
            if origin != phase:
                counts["deviating_windows"] += 1
                splits = (range(start, end + 1) if gap <= FULL_SPLIT else
                          (start, start + gap//4, start + gap//2, end - gap//4, end))
                for middle in splits:
                    touch(trace(origin, start, middle) + trace(phase, middle, end))
            else:
                counts["matching_windows"] += 1
                no_single(trace(phase, start, end))
            endpoint(origin, start + int(start_read), end, glyph) if not start_read else None
            # The same pure phase cannot change its glyph with zero touches.
            for other, t in phase_seen[phase].items():
                if other != glyph:
                    touch(trace(phase, t, end))
            phase_seen[phase][glyph] = end

            initial = (origin - start) % n
            if gap == 0:
                if initial != reads[end]:
                    touch(())
                continue
            if start_read:
                endpoint_start = start + 1
            else:
                endpoint_start = start
            initial_mask = 1 << initial
            if endpoint_start == start and reads[start] == initial and glyphs[start] != glyph:
                initial_mask = 0
            layer = (initial_mask, *(all_sites ^ (1 << p) for p in reads[start+1:end]), 1 << reads[end])
            window = ReturnPath(tuple(text[start:end]), layer)
            windows.add(window)
            if gap == 1 and initial_mask:
                # A known one-step path pins both ends of the same row.
                row = arcs[text[start]]
                source, dest = (initial - 1) % n, reads[end]
                row[source] &= 1 << dest
                for p in range(n):
                    if p != source:
                        row[p] &= ~(1 << dest)

    arc_table = tuple(map(tuple, arcs))
    clauses.update(frozenset({lit}) for lit in initial_units(arc_table, n))
    if any(not mask for row in arc_table for mask in row):
        clauses.add(frozenset())
    for p in range(n):
        clauses.add(frozenset({-support_bit(n, 0, p)}))
    ordered = sorted(windows, key=lambda w: (len(w.letters), w.letters, w.sites))
    counts["distinct_windows"] = len(ordered)
    short = []
    for w in ordered:
        if len(w.letters) > SHORT:
            break
        reduced = prune(w, arc_table, n)
        if reduced is None:
            clauses.add(frozenset())
            break
        short.append(reduced)
    counts["short_windows"] = len(short)
    counts["raw_clauses"] = len(clauses)
    return Anchors(subsume(clauses), arc_table, ordered, short, dict(counts))


def prune(window, arcs, n):
    """Delete sites outside all routes allowed by the shared arc domains."""
    layers = list(window.sites)
    for t, x in enumerate(window.letters):
        reach = 0
        for src in bits(layers[t]):
            reach |= arcs[x][(src - 1) % n]
        layers[t + 1] &= reach
        if not layers[t + 1]:
            return None
    for t in reversed(range(len(window.letters))):
        row, dest = arcs[window.letters[t]], layers[t + 1]
        layers[t] = sum(1 << p for p in bits(layers[t]) if row[(p-1) % n] & dest)
    return ReturnPath(window.letters, tuple(layers))


def units(packet, constraints, width):
    return close_units((), constraints.clauses, packet["n"], packet["a"], width)


def follows(window, push, n):
    """A physical one-card replay of the actual row maps."""
    if not window.sites[0]:
        return False
    position = next(bits(window.sites[0]))
    for x, allowed in zip(window.letters, window.sites[1:], strict=True):
        position = push[x][(position - 1) % n]
        if not (allowed >> position) & 1:
            return False
    return True
