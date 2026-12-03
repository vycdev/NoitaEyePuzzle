"""Finite conditional rejection of copied spans, without producing a chart."""

from collections import defaultdict, deque
from functools import lru_cache
from itertools import product
from random import Random
from time import perf_counter

from replay import explicit_rows, source_phases
from run import ALPHABET, CLOCKS, RESULT, dump, load_eye, now, read_passages

WIDTH = 41
STARTS = tuple(product(range(WIDTH), repeat=2))
ALL_STARTS = (1 << len(STARTS)) - 1
SEED = 2026120313801
ZERO = (0, 0, 0)


def affine_clock(body, divider, clock):
    """At each cell return its zero-start row and initial-phase coefficient."""
    row, active = 0, 1
    trace = []
    for glyph in body:
        trace.append((row, active))
        if glyph != divider or clock == "advance":
            row = (row + 1) % WIDTH
        elif clock == "reset":
            row, active = 0, 0
    return tuple(trace)


def independent_clock(body, divider, clock):
    if clock == "advance":
        return tuple((i % WIDTH, 1) for i in range(len(body)))
    text = "".join(" " if glyph == divider else "A" for glyph in body)
    rows = source_phases(text, clock)
    first_space = text.find(" ")
    if clock == "hold" or first_space < 0:
        return tuple((row, 1) for row in rows[:-1])
    return tuple((row, int(i <= first_space)) for i, row in enumerate(rows[:-1]))


def subtract(lhs, rhs):
    return tuple((a - b) % WIDTH for a, b in zip(lhs, rhs))


def add(lhs, rhs):
    return tuple((a + b) % WIDTH for a, b in zip(lhs, rhs))


@lru_cache(maxsize=None)
def zero_mask(a, b, c):
    if not a and not b:
        return ALL_STARTS if not c else 0
    if b:
        inv = pow(b, -1, WIDTH)
        return sum(1 << (WIDTH * u + (-(a * u + c) * inv) % WIDTH) for u in range(WIDTH))
    u = -c * pow(a, -1, WIDTH) % WIDTH
    return ((1 << WIDTH) - 1) << (WIDTH * u)


@lru_cache(maxsize=16384)
def symbolic_projection(edges):
    graph = defaultdict(list)
    for x, y, term in edges:
        graph[x].append((y, term))
        graph[y].append((x, subtract(ZERO, term)))
    offsets = {}
    surviving = ALL_STARTS
    for root in graph:
        if root in offsets:
            continue
        offsets[root] = ZERO
        order = [root]
        queue = deque([root])
        while queue:
            x = queue.popleft()
            for y, term in graph[x]:
                implied = add(offsets[x], term)
                if y in offsets:
                    surviving &= zero_mask(*subtract(implied, offsets[y]))
                    if not surviving:
                        return 0, "row_cycle"
                else:
                    offsets[y] = implied
                    order.append(y)
                    queue.append(y)
        if len(order) > WIDTH:
            return 0, "bank_width"
        for i, x in enumerate(order):
            for y in order[:i]:
                surviving &= ~zero_mask(*subtract(offsets[x], offsets[y]))
                if not surviving:
                    return 0, "coordinate_collision"
    return surviving, "passes_projection"


@lru_cache(maxsize=None)
def relative_phase_groups(effects):
    masks = {}
    for index, (u, v) in enumerate(STARTS):
        signature = tuple((a * u + b * v) % WIDTH for a, b in effects)
        masks[signature] = masks.get(signature, 0) | 1 << index
    return masks


def numeric_legal(edges, values):
    """Weighted union and numeric comparison within each resulting bank class."""
    parent = {}
    shift = {}

    def representative(node):
        if node not in parent:
            parent[node] = node
            shift[node] = 0
        distance = 0
        while node != parent[node]:
            distance += shift[node]
            node = parent[node]
        return node, distance % WIDTH

    for (x, y, _), value in zip(edges, values):
        a, px = representative(x)
        b, py = representative(y)
        if a == b:
            if (py - px) % WIDTH != value:
                return False
        else:
            parent[b] = a
            shift[b] = (value - py + px) % WIDTH

    occupied = defaultdict(set)
    for node in parent:
        root, coordinate = representative(node)
        if coordinate in occupied[root]:
            return False
        occupied[root].add(coordinate)
    return True


@lru_cache(maxsize=16384)
def numeric_projection(edges):
    effects = tuple(sorted(set(term[:2] for _, _, term in edges)))
    effects_index = {term: i for i, term in enumerate(effects)}
    indexes = tuple((effects_index[term[:2]], term[2]) for _, _, term in edges)
    accepted = 0
    for signature, mask in relative_phase_groups(effects).items():
        values = tuple((signature[index] + const) % WIDTH for index, const in indexes)
        if numeric_legal(edges, values):
            accepted |= mask
    return accepted


def from_alignment(lhs, rhs, left_path, right_path, divider):
    assert len(lhs) == len(rhs) == len(left_path) == len(right_path)
    disagreements = []
    ordinary = []
    for offset, (x, y, (q, active), (r, other_active)) in enumerate(
        zip(lhs, rhs, left_path, right_path)
    ):
        if x == divider or y == divider:
            if x != y:
                disagreements.append(offset)
            continue
        ordinary.append((x, y, (-active % WIDTH, other_active, (r - q) % WIDTH)))
    return tuple(disagreements), tuple(ordinary)


def verify_projection(lhs, rhs, source_path, target_path, independent_source, independent_target, divider):
    mismatches, edges = from_alignment(lhs, rhs, source_path, target_path, divider)
    independent_mismatches = tuple(
        i for i in range(len(lhs)) if (lhs[i] == divider) != (rhs[i] == divider)
    )
    assert mismatches == independent_mismatches
    if len(mismatches) > 1:
        return mismatches, 0, "divider_mismatch"
    alternate = tuple(
        (x, y, (-independent_source[i][1] % WIDTH,
                independent_target[i][1],
                (independent_target[i][0] - independent_source[i][0]) % WIDTH))
        for i, (x, y) in enumerate(zip(lhs, rhs)) if divider not in (x, y)
    )
    accepted, reason = symbolic_projection(edges)
    checked = numeric_projection(alternate)
    assert accepted == checked
    return mismatches, accepted, reason


def check_pair(left, right, start, other, length, divider, clock):
    a, b = slice(start, start + length), slice(other, other + length)
    return verify_projection(
        left[a], right[b],
        affine_clock(left, divider, clock)[a], affine_clock(right, divider, clock)[b],
        independent_clock(left, divider, clock)[a], independent_clock(right, divider, clock)[b],
        divider,
    )


def planted_pairs(passages):
    rng = Random(SEED)
    controls = []
    for trial in range(24):
        passage = passages[trial % len(passages)]
        clock = CLOCKS[trial % len(CLOCKS)]
        for attempt in range(1, 1001):
            seed = rng.getrandbits(64)
            local = Random(seed)
            chart = local.sample(range(83), 83)
            wiring = explicit_rows(tuple(chart))
            divider = chart[-1]
            starts = (0, 0) if trial % 2 == 0 else tuple(local.randrange(1, 41) for _ in range(2))
            prefix_a = "".join(local.choices(ALPHABET + " " * 5, k=passage.start))
            prefix_b = "".join(local.choices(ALPHABET + " " * 5, k=passage.other_start))
            shared = list(local.choices(ALPHABET[:-1], k=passage.length))
            shared[passage.length // 3] = " "
            edit = 2 * passage.length // 3
            changed = shared.copy()
            changed[edit] = " "
            texts = (prefix_a + "".join(shared), prefix_b + "".join(shared), prefix_b + "".join(changed))

            def encode(text, initial):
                start_through = text.find(" ") if clock == "reset" and " " in text else len(text)
                phases = source_phases(text, clock)
                return tuple(wiring[(q + initial * (i <= start_through)) % WIDTH][ALPHABET.index(c)]
                             for i, (c, q) in enumerate(zip(text, phases)))

            left, right, altered = (encode(text, phase) for text, phase in zip(texts, (*starts, starts[1])))
            if all(a != b for panel in (left, right, altered) for a, b in zip(panel, panel[1:])):
                break
        else:
            raise RuntimeError(f"planted pair {trial} exhausted its draw limit")
        starts_bit = 1 << (starts[0] * WIDTH + starts[1])
        exact = check_pair(left, right, passage.start, passage.other_start, passage.length, divider, clock)
        mixed = check_pair(left, altered, passage.start, passage.other_start, passage.length, divider, clock)
        assert not exact[0] and exact[1] & starts_bit
        assert mixed[0] == (edit,) and mixed[1] & starts_bit
        other_labels = [value for value in range(83) if value != divider]
        renaming = dict(zip(other_labels, local.sample(other_labels, len(other_labels))))
        renaming[divider] = divider
        sham = tuple(renaming[glyph] for glyph in right)
        assert len(set(renaming.values())) == 83 and renaming[divider] == divider
        assert all(a != b for a, b in zip(sham, sham[1:]))
        control = check_pair(left, sham, passage.start, passage.other_start, passage.length, divider, clock)
        assert not control[0]
        controls.append({
            "seed": seed, "draws": attempt, "clock": clock, "template": passage.name,
            "true_starts": starts, "divider": divider,
            "true_start_retained": True, "one_edit_true_start_retained": True,
            "zero_start_retained": bool(exact[1] & 1),
            "exact_start_pair_count": bin(exact[1]).count("1"),
            "one_edit_start_pair_count": bin(mixed[1]).count("1"),
            "sham_start_pair_count": bin(control[1]).count("1"),
        })
    return controls


def eye_projection(body, passages):
    comparisons = []
    for divider, clock in product(sorted(set().union(*map(set, body))), CLOCKS):
        phases = tuple(affine_clock(panel, divider, clock) for panel in body)
        independent = tuple(independent_clock(panel, divider, clock) for panel in body)
        for passage in passages:
            a = slice(passage.start, passage.start + passage.length)
            b = slice(passage.other_start, passage.other_start + passage.length)
            u, v = passage.source, passage.target
            mismatches, start_mask, reason = verify_projection(
                body[u][a], body[v][b], phases[u][a], phases[v][b],
                independent[u][a], independent[v][b], divider,
            )
            comparisons.append([
                divider, clock, passage.name, mismatches, bool(start_mask & 1),
                bin(start_mask).count("1"), reason,
            ])
    return comparisons


def main():
    start, begun = now(), perf_counter()
    assert check_pair((0, 1), (1, 0), 0, 0, 2, 82, "hold")[1] == 0
    cycle = check_pair(tuple(range(41)), tuple(range(1, 41)) + (0,), 0, 0, 41, 82, "hold")
    assert bin(cycle[1]).count("1") == 41 * 40 and cycle[1] & 2
    passages = read_passages()
    controls = planted_pairs(passages)
    plants_verified = now()
    _, body, _, input_hashes = load_eye()
    comparisons = eye_projection(body, passages)
    dump(RESULT / "copy_projection.json", {
        "start_utc": start, "plants_verified_utc": plants_verified, "end_utc": now(),
        "seconds": perf_counter() - begun,
        "inputs": input_hashes,
        "seed": SEED, "positive_and_matched_controls": controls,
        "tiny_cycle_start_pair_count": 0, "full_cycle_start_pair_count": bin(cycle[1]).count("1"),
        "columns": ["divider", "clock", "window", "divider_disagreements",
                    "zero_start_compatible", "start_pair_count", "projection_reason"],
        "cases": comparisons,
    })


if __name__ == "__main__":
    main()
