"""Enumerate legal two- and three-row puzzle schedules under supplied prefixes."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb
from random import Random
from time import process_time
from unittest.mock import patch

import ch1704_native
from cl1466_engine import LayoutCase
from eh1708_solver import route_cores
from fm1577_common import encrypt
from ft1578_runtime import awake
from rc1879_moves import (bans, fits_prefix, legal_sources, move_steps, prefix_messages,
                           row_legal, shape, support_requirements)
from rr1702_solver import restrict_root
from wr1784_rule import request


def layout(packet):
    return LayoutCase(**(packet | {k: dict(packet[k]) for k in ('names', 'moves')}))


def native_root(library, scratch):
    with patch.object(ch1704_native, 'NATIVE_LIBRARY', library):
        return ch1704_native.NativeRoot(scratch)


def propagate(native, case, rows, held, cap):
    with patch.object(ch1704_native, 'prefix_packet', request):
        return native.propagate(case, rows, held, cap)


def pulled(row, n):
    return [(old + 1) % n for old in row]


def first_conflicts(messages, readers, routes, names, n):
    """Find the first reset-binding conflict for each message in archive order."""
    slots = dict(names)
    glyphs = {glyph: slot for slot, glyph in names}
    first = []
    for message in messages:
        deck = list(range(n))
        for time, (x, glyph) in enumerate(message):
            slot = deck[readers[x]]
            if slots.get(slot, glyph) != glyph or glyphs.get(glyph, slot) != slot:
                first.append(time)
                break
            slots[slot], glyphs[glyph] = glyph, slot
            deck = [deck[i] for i in routes[x]]
        else:
            first.append(None)
    return first


def rank_groups(packet, root, rows):
    case = layout(packet)
    assert root['root_consistent'] and root['root_complete']
    routes = [pulled(row, case.n) for row in rows]
    cores = route_cores(case, root, routes, combine_both=True)
    available = tuple(x for x in range(1, case.a) if x not in case.moves)
    messages = prefix_messages(packet)
    first = first_conflicts(messages, case.readers, routes, packet['names'], case.n)
    early = Counter(x for message, index in zip(messages, first, strict=True)
                    if index is not None for x, _ in message[:index])
    implication = {x: sum((Fraction(1, mask.bit_count()) for mask in cores if mask & (1 << x)),
                          Fraction(0)) for x in available}
    ordered = []
    for size in (2, 3):
        groups = []
        for group in combinations(available, size):
            selected = sum(1 << x for x in group)
            missed = sum(not mask & selected for mask in cores)
            groups.append((missed, -sum(implication[x] for x in group),
                           -sum(early[x] for x in group), group))
        ordered.extend((group, missed) for missed, _, _, group in sorted(groups))
    evidence = dict(cores=[[x for x in available if mask & (1 << x)] for mask in cores],
                    row_order=sorted(available, key=lambda x: (-implication[x], -early[x], x)),
                    scores={x: dict(core_weight=str(implication[x]), first_conflict_count=early[x])
                            for x in available}, first_supplied_conflicts=first,
                    group_counts={size: sum(len(group) == size for group, _ in ordered) for size in (2, 3)},
                    core_survivors={size: sum(len(group) == size and missed == 0 for group, missed in ordered)
                                    for size in (2, 3)})
    return ordered, evidence


def domains(masks, n):
    required, optional = [], []
    for dest, mask in enumerate(masks):
        identity = 1 << ((dest + 1) % n)
        if not mask & identity:
            required.append(dest)
        elif mask & ~identity:
            optional.append(dest)
    return required, optional


def supports(required, optional, clauses):
    """Enumerate every zero-, three- or four-site support covering the clauses."""
    from rc1879_moves import covering_supports

    # Compress the allowed positions before calling the existing hitting-set
    # enumerator. Mandatory sites discharge clauses they already hit.
    allowed = sorted(required + optional)
    mapping = {site: i for i, site in enumerate(allowed)}
    old_required = sum(1 << x for x in required)
    compact = [1 << mapping[x] for x in required]
    compact.extend(sum(1 << i for i, site in enumerate(allowed) if clause & (1 << site))
                   for clause in clauses if not clause & old_required)
    if 0 in compact:
        return
    for support in covering_supports(compact, len(allowed)):
        yield tuple(allowed[i] for i in support)


def options(masks, needed, extra, clauses, check):
    n = len(masks)
    identity = tuple(range(n))
    for i, support in enumerate(supports(needed, extra, clauses)):
        if i % 256 == 0:
            check()
        for sources in legal_sources(support):
            if all(masks[dest] & (1 << ((src + 1) % n)) for dest, src in zip(support, sources, strict=True)):
                row = list(identity)
                for dest, src in zip(support, sources, strict=True):
                    row[dest] = src
                yield tuple(row)


def option_bound(needed, extra):
    return sum(weight * comb(len(extra), size - len(needed)) for size, weight in ((0, 1), (3, 2), (4, 3))
               if len(needed) <= size <= len(needed) + len(extra))


def enumerate_group(packet, root, rows, group, missed, native, cap, check=lambda: None):
    """Filter on necessary domains, then check every surviving joint replacement."""
    started = process_time()
    start_awake = awake()
    counts = Counter()
    solutions = []
    cap_cpu = started + cap

    def alive():
        check()
        if process_time() >= cap_cpu:
            raise TimeoutError('per-group CPU allowance')

    def finish(status):
        return solutions, dict(rows=group, status=status, missed_cores=missed, solutions=len(solutions),
                               cpu_seconds=round(process_time() - started, 6),
                               awake_seconds=round(awake() - start_awake, 6), search=dict(counts))

    if missed:
        return finish('CORE_REJECTED')
    case = layout(packet)
    n, readers = case.n, case.readers
    messages = prefix_messages(packet)
    working = [list(row) for row in rows]
    routes = [pulled(row, n) for row in working]
    steps = [move_steps(row, n) for row in working]
    held = [x for x in range(case.a) if x not in group and x not in case.moves]
    observed = bans(packet['crib'], packet['ciphertext'], case.a)
    if any(not shape(working[x]) or not row_legal(working[x], x, readers, n, observed[x])
           for x in range(case.a) if x not in group):
        return finish('ILLEGAL_FIXED_ROW')
    if any(working[x] != row for x, row in case.moves.items()):
        return finish('ILLEGAL_FIXED_ROW')

    # The archived filter uses a wider move law. Its contradictions and arc
    # restrictions are necessary for L1249; exact shape is checked below.
    structural = lambda row, x, sites, width: row_legal(row, x, sites, width) and shape(row)
    with patch.dict(restrict_root.__globals__, legal_row=structural):
        narrowed, _ = restrict_root(case, root, routes, group)
        if narrowed is None:
            return finish('SEGMENT_REJECTED')
        if native is not None:
            alive()
            stronger = propagate(native, case, working, held, max(1, min(8, int(cap_cpu - process_time()))))
            if stronger is not None:
                counts['native_completed'] += 1
                if not stronger['root_consistent']:
                    return finish('PROPAGATION_REJECTED')
                masks = [a & b for a, b in zip(narrowed['root_domains'], stronger['root_domains'], strict=True)]
                if not all(masks[:(case.a + 1) * n]):
                    return finish('PROPAGATION_REJECTED')
                narrowed = dict(narrowed, root_domains=masks)
            else:
                counts['native_capped'] += 1

        def visit(todo, current):
            alive()
            by_row = {}
            for x in todo:
                row_masks = current['root_domains'][x*n:(x+1)*n].copy()
                for y in observed[x]:
                    row_masks[readers[y]] &= ~(1 << readers[x])
                if not all(row_masks):
                    return
                needed, extra = domains(row_masks, n)
                by_row[x] = option_bound(needed, extra), x, row_masks, needed, extra
            bound, x, row_masks, needed, extra = min(by_row.values())
            if not bound:
                return
            left = tuple(y for y in todo if y != x)
            clauses = []
            if not left:
                last_steps = steps.copy()
                last_steps[x] = ()
                clauses = support_requirements(messages, packet['names'], readers, last_steps, x, n)
            for row in options(row_masks, needed, extra, clauses, alive):
                counts['row_options'] += 1
                if counts['row_options'] % 64 == 0:
                    alive()
                working[x], routes[x], steps[x] = row, pulled(row, n), move_steps(row, n)
                if left:
                    reduced, _ = restrict_root(case, current, routes, left)
                    if reduced is not None:
                        visit(left, reduced)
                else:
                    counts['prefix_replays'] += 1
                    if fits_prefix(messages, packet['names'], readers, steps, n):
                        solutions.append(tuple(tuple(working[y]) for y in group))

        try:
            visit(group, narrowed)
        except TimeoutError:
            return finish('CAPPED')
    return finish('COMPLETE')


def independent_rows(n):
    """Generate the full small-deck menu by literal support permutations."""
    identity = tuple(range(n))
    yield identity
    for width in (3, 4):
        for sites in combinations(identity, width):
            for images in permutations(sites):
                if any(site == image for site, image in zip(sites, images, strict=True)):
                    continue
                row = list(identity)
                for site, image in zip(sites, images, strict=True):
                    row[site] = image
                if width == 3 or all(row[row[site]] == site for site in sites):
                    yield tuple(row)


def literal_bind(packet, selected, messages):
    """Independently infer reset names by literal physical updates."""
    n, readers = packet['n'], packet['sites']
    by_slot = dict(packet['names'])
    by_glyph = {glyph: slot for slot, glyph in packet['names']}
    for text, cipher in messages:
        deck = list(range(n))
        for x, glyph in zip(text, cipher, strict=True):
            slot = deck[readers[x]]
            if by_slot.get(slot, glyph) != glyph or by_glyph.get(glyph, slot) != slot:
                return False
            by_slot[slot], by_glyph[glyph] = glyph, slot
            deck = [deck[(old + 1) % n] for old in selected[x]]
    return True


def toy_reference(packet, group, planted, solo):
    messages = [(list(x for x in text if x is not None), cipher[:sum(x is not None for x in text)])
                for text, cipher in zip(packet['crib'], packet['ciphertext'], strict=True)]
    menu = list(independent_rows(packet['n']))
    rows = list(planted)
    candidates = []
    for x in group:
        test_messages = messages[:1] + [messages[solo[x]]]
        kept = []
        for row in menu:
            rows[x] = row
            if literal_bind(packet, rows, test_messages):
                kept.append(row)
        candidates.append(kept)
    result = set()
    for replacement in product(*candidates):
        for x, row in zip(group, replacement, strict=True):
            rows[x] = row
        if literal_bind(packet, rows, messages):
            result.add(replacement)
    return result, list(map(len, candidates))


def toy(seed, n, size, native):
    rng = Random(seed)
    a = 4
    group = tuple(range(1, size + 1))
    sites = [0, 2, 4, 6]
    identity = tuple(range(n))
    menu = list(independent_rows(n))
    truth = [identity, *rng.sample(menu[1:], 3)]
    reset = rng.sample(range(n), n)
    # Row zero provides a sparse reset anchor. Solo messages independently
    # filter the literal Cartesian product; mixed messages test joint consistency.
    text = [[0] * (n - 3 - seed % 3)]
    solo = {}
    for x in group:
        solo[x] = len(text)
        text.append([x] * (2 * n) + [0] * n)
    text.extend([[rng.randrange(a) for _ in range(2*n)] for _ in range(3)])
    cipher = encrypt(text, reset, truth, sites)
    packet = dict(n=n, a=a, sites=sites, names=[], moves=[(0, list(identity))], lm='-',
                  source_model='-', ciphertext=cipher, crib=[row[:-1] + [None] for row in text])
    wrong = list(truth)
    for x in group:
        wrong[x] = rng.choice([row for row in menu if row != truth[x]])
    expected, sizes = toy_reference(packet, group, truth, solo)
    root = propagate(native, layout(packet), wrong, [], 5)
    assert root is not None and root['root_consistent']
    ranked, evidence = rank_groups(packet, root, wrong)
    actual, stats = enumerate_group(packet, root, wrong, group, dict(ranked)[group], native, 40)
    assert stats['status'] == 'COMPLETE' and len(actual) == len(set(actual)) and set(actual) == expected, (
        seed, sizes, len(expected), stats)
    assert tuple(truth[x] for x in group) in expected
    return dict(seed=seed, cards=n, error_rows=group, reference_menu_sizes=sizes,
                exact_solutions=len(expected), trial=stats, rank=next(i for i, (g, _) in enumerate(ranked, 1)
                                                                      if g == group),
                core_survivors=evidence['core_survivors'])
