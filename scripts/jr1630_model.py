"""Anonymous joint-return motifs and constructive shared-deck witnesses."""

from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from random import Random

N, A = 83, 27
READERS = tuple(N * letter // A for letter in range(A))
GAPS = (4, 7, 10)
WITNESS_TRIALS = 256
CONSTRUCT_SEED = 16300083


def packed(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def digest(value):
    return sha256(packed(value)).hexdigest()


def stencil(gap):
    return (0, 1, 2, gap, gap + 1, gap + 2)


def positions(geometry):
    gap, offset, other_gap = geometry
    assert gap in GAPS and other_gap in GAPS and 1 <= offset <= gap
    return tuple(sorted(set(stencil(gap)) | {offset + time for time in stencil(other_gap)}))


def endpoints(geometry):
    gap, offset, other_gap = geometry
    return ((0, gap), (offset, offset + other_gap))


def rename(glyphs):
    names = {}
    return tuple(names.setdefault(glyph, len(names)) for glyph in glyphs)


def tie_mask(letters, geometry, start=0):
    return sum((letters[start + left] == letters[start + right]) << bit
               for bit, (left, right) in enumerate(endpoints(geometry)))


def observations(bodies):
    """Collapse the same coordinates on a shared deck prefix through the last sighting."""
    found = {}
    for body_id, body in enumerate(bodies):
        returns = [tuple(gap for gap in GAPS if start + gap + 2 < len(body)
                         and body[start] == body[start + gap])
                   for start in range(len(body))]
        for start, gaps in enumerate(returns):
            for gap in gaps:
                for offset in range(1, gap + 1):
                    for other_gap in returns[start + offset]:
                        geometry = (gap, offset, other_gap)
                        times = positions(geometry)
                        final = start + times[-1]
                        prefix = tuple(body[:final + 1])
                        key = (geometry, start, prefix)
                        motif = (geometry, rename(body[start + t] for t in times))
                        found.setdefault(key, (motif, []))[1].append(body_id)
    return [(motif, start, tuple(ids)) for (_, start, _), (motif, ids) in found.items()]


@dataclass(frozen=True)
class Witness:
    reset: tuple
    letters: tuple
    moves: tuple


def replay(witness, readers, width):
    """Independently move named cards by positions and check every physical rule."""
    reset, letters, moves = witness.reset, witness.letters, witness.moves
    n = len(reset)
    assert sorted(reset) == list(range(n))
    assert len(readers) == len(set(readers)) == len(moves)
    reader_set = set(readers)
    assert reader_set <= set(range(n))
    pushes = []
    for reader, row in zip(readers, moves, strict=True):
        sources, targets = {s for s, _ in row}, {u for _, u in row}
        assert len(row) == len(sources) <= width and sources == targets <= set(range(n))
        assert all(s != u for s, u in row)
        image = dict(row)
        push = tuple(image.get((site - 1) % n, (site - 1) % n) for site in range(n))
        assert sorted(push) == list(range(n)) and push[reader] not in reader_set
        pushes.append(push)
    sites = tuple(reset.index(glyph) for glyph in range(n))
    output = []
    for letter in letters:
        assert 0 <= letter < len(readers)
        output.append(sites.index(readers[letter]))
        sites = tuple(pushes[letter][site] for site in sites)
    assert all(x != y for x, y in zip(output, output[1:]))
    return tuple(output)


def verify_motif(witness, motif, mask, readers, width):
    geometry, pattern = motif
    times = positions(geometry)
    assert len(witness.letters) == times[-1] + 1
    assert tie_mask(witness.letters, geometry) == mask
    output = replay(witness, readers, width)
    projected = tuple(output[t] for t in times)
    # Deliberately check the full relation directly instead of using the matcher's relabelling.
    assert all((a == b) == (projected[i] == projected[j])
               for i, a in enumerate(pattern) for j, b in enumerate(pattern))
    return output


def from_pulls(reset, letters, pulls):
    n = len(reset)
    return Witness(tuple(reset), tuple(letters),
                   tuple(tuple(sorted(((old - 1) % n, target) for target, old in enumerate(row)
                                      if (old - 1) % n != target)) for row in pulls))


def letter_classes(geometry, mask):
    times = positions(geometry)
    groups = list(range(times[-1] + 1))
    for bit, (left, right) in enumerate(endpoints(geometry)):
        if mask & (1 << bit):
            groups = [groups[left] if group == groups[right] else group for group in groups]
    return rename(groups)


def job_options(job, letters, groups, slots, capacity):
    """A swap uses rotating coordinates, converted back at each use of its row."""
    left, right = job
    a, b = slots[left], slots[right]
    options = []
    reserved = set(slots.values())
    for time in range(left, right):
        letter = letters[time]
        phase = time + 1
        u, v = (a - phase) % N, (b - phase) % N
        pre = (READERS[letter] - 1) % N
        if (pre == u and v in READERS) or (pre == v and u in READERS):
            continue
        uses = groups[letter]
        # Keep the swap away from every reserved glyph coordinate on its other uses.
        if any((u + other + 1) % N in reserved or (v + other + 1) % N in reserved
               for other in uses if other != time):
            continue
        options.append((letter, u, v, capacity if len(uses) == 1 else 1))
    return options


def schedule(options, rng, check):
    """Pack short swap jobs into legal fixed rows, longest choice lists last."""
    rows = defaultdict(list)
    order = sorted(range(len(options)), key=lambda i: len(options[i]))
    for choices in options:
        rng.shuffle(choices)
        choices.sort(key=lambda item: -item[3])
    fuel = 4096

    def search(index):
        nonlocal fuel
        fuel -= 1
        if index == len(order):
            return True
        if fuel <= 0:
            return False
        if fuel % 128 == 0:
            check()
        for letter, left, right, capacity in options[order[index]]:
            row = rows[letter]
            if len(row) == capacity or any(left in pair or right in pair for pair in row):
                continue
            row.append((left, right))
            if search(index + 1):
                return True
            row.pop()
        return False

    if search(0):
        return tuple(tuple(sorted(edge for u, v in rows[letter] for edge in ((u, v), (v, u))))
                     for letter in range(A))
    return None


def construct(motif, mask, width, check):
    """Sufficient construction. Each return transports its glyph via one short swap."""
    geometry, pattern = motif
    times = positions(geometry)
    classes = letter_classes(geometry, mask)
    seen = defaultdict(list)
    for time, glyph in zip(times, pattern, strict=True):
        seen[glyph].append(time)
    jobs = [pair for track in seen.values() for pair in zip(track, track[1:])]
    rng = Random(int(digest((CONSTRUCT_SEED, motif, mask, width)), 16))
    capacity = width // 2
    for attempt in range(1, WITNESS_TRIALS + 1):
        check()
        name = rng.sample(range(A), max(classes) + 1)
        letters = tuple(name[group] for group in classes)
        groups = defaultdict(list)
        for time, letter in enumerate(letters):
            groups[letter].append(time)
        slots = {t: (READERS[letters[t]] + t) % N for t in times}
        if len(set(slots.values())) != len(slots):
            continue
        options = [job_options(job, letters, groups, slots, capacity) for job in jobs]
        if any(not choices for choices in options):
            continue
        rows = schedule(options, rng, check)
        if rows is not None:
            initial = {slots[track[0]]: glyph for glyph, track in seen.items()}
            rest = iter(g for g in range(N) if g not in seen)
            reset = tuple(initial[site] if site in initial else next(rest) for site in range(N))
            return Witness(reset, letters, rows), attempt
    return None, WITNESS_TRIALS


def grade(observed, table, words=None):
    totals, hits, truths, false_clauses = Counter(), Counter(), Counter(), 0
    selected = []
    for motif, start, bodies in observed:
        geometry, _ = motif
        by_geometry = "/".join(map(str, geometry))
        totals[by_geometry] += 1
        hit = motif in table
        if words is not None:
            masks = {tie_mask(words[body], geometry, start) for body in bodies}
            assert len(masks) == 1
            mask = masks.pop()
            truths[f"{mask}:{int(hit)}"] += 1
            false_clauses += hit and mask == 3
        if hit:
            hits[by_geometry] += 1
            selected.append(dict(motif=motif, start=start, bodies=bodies, proof=table[motif]))
    return dict(eligible=len(observed), hits=len(selected), counts_by_geometry=totals, hits_by_geometry=hits,
                endpoint_truth=truths if words is not None else None,
                simultaneous_tie_hits=false_clauses if words is not None else None,
                hit_coordinates=selected)


def witness_row(witness, motif, mask, readers, width, keep=False):
    output = verify_motif(witness, motif, mask, readers, width)
    row = dict(sha256=digest(asdict(witness)), emissions_sha256=digest(output),
               max_moved=max(map(len, witness.moves)), characters=len(output), tie_mask=mask)
    if keep:
        row["witness"] = asdict(witness)
    return row
