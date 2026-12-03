"""Count and independently verify W065 support obstructions without a key search."""

import hashlib
import itertools
import random
import time
from collections import defaultdict

import screen

RECEIPT = screen.ROOT / "results/work/W065/support_receipt.json"
PARTNERS = frozenset(screen.partners(False))
BASE_PROSE = frozenset(range(30)) | frozenset(screen.ranks(".,!?'\":-"))
MIXED_PROSE = frozenset(screen.ranks("".join(c for c in screen.ALPHABET if c in screen.PROSE)))
PROSE_SLOTS = {38: BASE_PROSE, 53: MIXED_PROSE}
GENERAL_WIDTHS = (38, 53, 61, 67)
EXTRA_READ_BUDGETS = (0, 1, 2, 4, 8)


def build_intervals(body, deck, ordinary, partners):
    assert partners <= ordinary
    pinned = {deck[site] for site in ordinary - partners}
    partner_cards = {deck[site] for site in partners}
    known_ordinary = pinned | partner_cards
    first_outside = []
    optional = []
    room = []
    last = {}
    for clock, glyph in enumerate(body):
        room.append(len(ordinary) - len(pinned) - (clock > 0))
        if glyph in last:
            if last[glyph] + 1 < clock:
                optional.append((last[glyph] + 2, clock))
        elif glyph in partner_cards:
            optional.append((0, clock))
        elif glyph not in known_ordinary:
            first_outside.append((clock, glyph))
        pinned.discard(glyph)
        last[glyph] = clock
    assert min(room, default=0) >= 0
    return first_outside, optional, room


def best_cuts(intervals, room):
    best_ending_here = []
    predecessor = []
    for cut, capacity in enumerate(room):
        starts = [0] * (cut + 1)
        for start, end in intervals:
            if start <= cut <= end:
                starts[start] += 1
        coverage = list(itertools.accumulate(starts))
        values = [coverage[-1] - capacity]
        values.extend(
            score + coverage[-1] - coverage[prior] - capacity
            for prior, score in enumerate(best_ending_here)
        )
        best_choice = max(range(len(values)), key=values.__getitem__)
        best_ending_here.append(values[best_choice])
        predecessor.append(best_choice - 1)

    score = max(best_ending_here, default=0)
    if score <= 0:
        return 0, []
    cuts = []
    cut = best_ending_here.index(score)
    while cut >= 0:
        cuts.append(cut)
        cut = predecessor[cut]
    return score, cuts[::-1]


def verify_cuts(body, deck, ordinary, partners, cuts):
    appearances = defaultdict(list)
    for position, glyph in enumerate(body):
        appearances[glyph].append(position)

    optional_ends = set()
    first_outside = []
    mandatory = [0] * len(body)
    for site, glyph in enumerate(deck):
        positions = appearances.get(glyph)
        if site not in ordinary:
            if positions:
                first_outside.append((positions[0], glyph))
        elif site not in partners:
            final = positions[0] if positions else len(body) - 1
            for cut in range(final + 1):
                mandatory[cut] += 1
        elif positions and any(cut <= positions[0] for cut in cuts):
            optional_ends.add(positions[0])
        if positions:
            for first, second in zip(positions, positions[1:]):
                if any(first + 1 < cut <= second for cut in cuts):
                    optional_ends.add(second)

    assert cuts == sorted(set(cuts))
    room_at_cuts = [len(ordinary) - mandatory[cut] - bool(cut) for cut in cuts]
    return sorted(first_outside), len(optional_ends), room_at_cuts


def certify(body, deck, ordinary, partners, reference=None):
    first, optional, room = build_intervals(body, deck, ordinary, partners)
    bonus, cuts = best_cuts(optional, room)
    if reference is None:
        reference = body
    checked_first, covered, capacities = verify_cuts(reference, deck, ordinary, partners, cuts)
    assert first == checked_first
    assert covered - sum(capacities) == bonus
    return {
        "first_outside_count": len(first),
        "first_outside_witnesses": first,
        "clock_cuts": cuts,
        "covered_optional_intervals": covered,
        "discretionary_capacity": capacities,
        "total_outside_lower_bound": len(first) + bonus,
    }


def finite_true_minimum(deck, ordinary, partners, length):
    truth = {}
    for source in itertools.product(range(len(deck)), repeat=length):
        price = sum(p not in ordinary for p in source)
        for schedule in itertools.product(sorted(partners), repeat=length):
            cards = list(deck)
            body = []
            for p, q in zip(source, schedule):
                read = cards[p]
                body.append(read)
                cards[p] = cards[q]
                cards[q] = read
            key = tuple(body)
            truth[key] = min(price, truth.get(key, length))
    return truth


def tiny_cert_checks():
    ordinary, partners = frozenset((0, 1, 2)), frozenset((0, 1))
    checked = 0
    gains = 0
    tight = 0
    witness_body = (3, 0, 1, 2, 3)
    witness = None
    for deck in ((0, 1, 2, 3), (2, 3, 0, 1)):
        truth = finite_true_minimum(deck, ordinary, partners, length=5)
        assert len(truth) == 4**5
        for body, optimum in truth.items():
            first, intervals, room = build_intervals(body, deck, ordinary, partners)
            certificate = certify(body, deck, ordinary, partners)
            lower = certificate["total_outside_lower_bound"]
            exhaustive = 0
            for mask in range(1 << len(body)):
                cuts = tuple(clock for clock in range(len(body)) if mask & (1 << clock))
                coverage = sum(
                    any(start <= cut <= end for cut in cuts) for start, end in intervals
                )
                exhaustive = max(exhaustive, coverage - sum(room[cut] for cut in cuts))
            assert lower == len(first) + exhaustive
            assert lower <= optimum
            checked += 1
            gains += lower > len(first)
            tight += lower == optimum
            if deck == (0, 1, 2, 3) and body == witness_body:
                assert len(first) == 1 and lower == optimum == 2
                witness = {"body": body, "deck": deck, "optimum": optimum, **certificate}
    assert checked == 2 * 4**5 and witness is not None
    return {"ciphertexts_checked": checked, "tight_lower_bounds": tight, "strict_gains": gains,
            "source_schedule_combinations": 2 * 4**5 * 2**5, "witness": witness}


def least_pair_inventory(n1, n2, overlap, extras):
    r1 = max(0, n1 - extras)
    r2 = max(0, n2 - extras)
    return max(r1, r2, r1 + r2 - overlap)


def tiny_pair_checks():
    subsets = tuple(
        set(subset) for size in range(6) for subset in itertools.combinations(range(5), size)
    )
    count = 0
    for first, second in itertools.product(subsets, repeat=2):
        for extras in range(6):
            expected = next(
                len(keep) for keep in subsets
                if len(first - keep) <= extras and len(second - keep) <= extras
            )
            assert least_pair_inventory(len(first), len(second), len(first & second), extras) == expected
            count += 1
    return count


def check_noncyclic_plants():
    rng = random.Random(screen.SEED)
    chart = list(range(83))
    encoded_glyphs = 0
    for keyword_reset in (False, True):
        for plain in screen.PLANT[:-1]:
            deck = screen.initial_deck(chart, keyword_reset)
            sites = screen.ranks(plain)
            schedule = rng.choices(sorted(PARTNERS), k=len(sites))
            assert all(p in BASE_PROSE for p in sites)
            assert schedule[:15] != schedule[15:30]
            cards = list(deck)
            body = []
            for read_site, partner in zip(sites, schedule):
                body.append(cards[read_site])
                screen.swap(cards, read_site, partner)
            for ordinary in PROSE_SLOTS.values():
                lower = certify(body, deck, ordinary, PARTNERS)["total_outside_lower_bound"]
                assert lower == 0
            encoded_glyphs += len(body)
    return {"packets": 2, "bodies": 16, "glyphs": encoded_glyphs}


def pair_checks(primary, independent):
    cells = []
    for first, second in itertools.combinations(screen.NAMES, 2):
        a, b = set(primary[first]), set(primary[second])
        separate = len(a), len(b), len(a & b)
        counter = count_by_physical_incidence(independent[first], independent[second])
        assert separate == counter
        values = {
            str(e): least_pair_inventory(*separate, e) for e in EXTRA_READ_BUDGETS
        }
        assert values["0"] == len(a | b)
        cells.append({"bodies": [first, second], "distinct": separate, "required": values})

    survivors = {}
    for width in GENERAL_WIDTHS:
        for extra in (0, len(PARTNERS)):
            key = f"{width}+{extra}"
            survivors[key] = {
                str(e): sum(pair["required"][str(e)] <= width + extra for pair in cells)
                for e in EXTRA_READ_BUDGETS
            }
    return {"pairs": cells, "pair_counts_within_bound": survivors}


def count_by_physical_incidence(first, second):
    incidence = [0] * 125
    for glyph in first:
        incidence[glyph] |= 1
    for glyph in second:
        incidence[glyph] |= 2
    both = incidence.count(3)
    return incidence.count(1) + both, incidence.count(2) + both, both


def full_certificates(raw, physical, chart):
    framing_results = {}
    for frame, start in (("canonical", 1), ("after_indicator", 2)):
        primary = {panel: raw[panel][start:] for panel in screen.NAMES}
        independent = {panel: physical[panel][start:] for panel in screen.NAMES}
        row = {"common_reset_bounds": pair_checks(primary, independent), "fixed_resets": {}}
        for deck_name, keyword in (("ascending", False), ("keyword", True)):
            deck = screen.initial_deck(chart, keyword)
            priorities = {
                chart[rank]: index for index, rank in enumerate(screen.replay.FRONT) if keyword
            }
            assert deck == sorted(chart, key=lambda glyph: (priorities.get(glyph, 83), glyph))
            scopes = {}
            for width, ordinary in PROSE_SLOTS.items():
                values = {}
                for panel in screen.NAMES:
                    cert = certify(primary[panel], deck, ordinary, PARTNERS, independent[panel])
                    cert["first_outside_plain_characters"] = "".join(
                        screen.ALPHABET[deck.index(glyph)] for _, glyph in cert["first_outside_witnesses"]
                    )
                    values[panel] = cert
                scopes[str(width)] = values
            row["fixed_resets"][deck_name] = scopes
        framing_results[frame] = row
    return framing_results


def main():
    start = time.perf_counter()
    note_bytes = screen.NOTE.read_bytes()
    protocol = note_bytes.split(b"## Follow-up", 1)[1].split(b"\n## ", 1)[0].strip()
    assert len(PARTNERS) == 11 and {len(sites) for sites in PROSE_SLOTS.values()} == {38, 53}
    controls = {
        "tiny_certificates": tiny_cert_checks(),
        "tiny_pair_masks": tiny_pair_checks(),
        "noncyclic_plants": check_noncyclic_plants(),
    }
    print("All support controls passed.", flush=True)
    raw = screen.read_eye(screen.CSV_PATH.read_bytes())
    physical = screen.replay.physical_panels(screen.NAMES, screen.triangles)
    assert raw == physical
    chart = sorted({glyph for panel in screen.NAMES for glyph in raw[panel][1:]})
    framing_results = full_certificates(raw, physical, chart)
    screen.write_json(RECEIPT, {
        "protocol_tail_sha256": hashlib.sha256(protocol).hexdigest(),
        "controls": controls,
        "partner_sites": sorted(PARTNERS),
        "framings": framing_results,
        "runtime_seconds": time.perf_counter() - start,
    })


if __name__ == "__main__":
    main()
