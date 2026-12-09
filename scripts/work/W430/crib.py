"""Fixed-source chart binding and whole-menu transfer statistic for W430."""

import itertools
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache

from layout import anchor, placement, short_name

QUOTES = ("We can tell you this it is possible but", "even we don't know how")
LETTERS = tuple("".join(c for c in quote.upper() if "A" <= c <= "Z") for quote in QUOTES)
ARM_NAMES = ("literal", "repeat-safe")
FRAMES = ("first", "24+")
SETTINGS = tuple(itertools.product(ARM_NAMES, FRAMES, (False, True)))
SEED_WIDTH = 8
FORECAST_FLOOR = 8


@dataclass(frozen=True)
class Slot:
    panel: str
    clause: int
    clock: int
    token: tuple
    visit: object

    def datum(self):
        return {
            "panel": short_name(self.panel),
            "clause": "AB"[self.clause],
            "visit": self.clock,
            "token": self.token,
            "body": self.visit.body,
            "row_pair": self.visit.pair,
            "rail": self.visit.rail,
            "glyph": self.visit.glyph,
        }


def sources():
    return {
        "literal": tuple(tuple((c,) for c in line) for line in LETTERS),
        "repeat-safe": tuple(tuple((c, i > 0 and line[i - 1] == c) for i, c in enumerate(line))
                             for line in LETTERS),
    }


def setting_name(setting):
    arm, frame, swap = setting
    return f"{arm}/{frame}/{'B-up' if swap else 'A-up'}"


def slots(tracks, source, panel):
    return tuple(
        tuple(Slot(panel, line, i, token, visit) for i, (token, visit) in enumerate(zip(tokens, track)))
        for line, (tokens, track) in enumerate(zip(source, tracks))
    )


def ordered(tracks):
    """Run the entire seed stage before processing either suffix."""
    seeds = (*tracks[0][:SEED_WIDTH], *tracks[1][:SEED_WIDTH])
    suffixes = (*tracks[0][SEED_WIDTH:], *tracks[1][SEED_WIDTH:])
    return seeds, suffixes


def known_types(source):
    return {token for line in source for token in line[:SEED_WIDTH]}


def opportunity_counts(source):
    known = known_types(source)
    return [
        {"full": sum(token in known for token in line),
         "suffix": sum(token in known for token in line[SEED_WIDTH:])}
        for line in source
    ]


def bind(observations, forward, reverse):
    for slot in observations:
        token, glyph = slot.token, slot.visit.glyph
        if token in forward and forward[token].visit.glyph != glyph:
            return "same type has different glyphs", forward[token], slot
        if glyph in reverse and reverse[glyph].token != token:
            return "same glyph has different types", reverse[glyph], slot
        forward.setdefault(token, slot)
        reverse.setdefault(glyph, slot)
    return None


def canonical_signature(items):
    first = {}
    return tuple(first.setdefault(item, i) for i, item in enumerate(items))


def partition_agrees(observations):
    return (
        canonical_signature(slot.token for slot in observations)
        == canonical_signature(slot.visit.glyph for slot in observations)
    )


def verify_conflict(conflict):
    if conflict is None:
        return
    kind, lhs, rhs = conflict
    if kind == "same type has different glyphs":
        assert lhs.token == rhs.token and lhs.visit.glyph != rhs.visit.glyph
    else:
        assert kind == "same glyph has different types"
        assert lhs.token != rhs.token and lhs.visit.glyph == rhs.visit.glyph


def describe_conflict(conflict):
    if conflict is None:
        return None
    kind, earlier, later = conflict
    return {"relation": kind, "positions": [earlier.datum(), later.datum()]}


def forced_doubles(tracks):
    route = sorted(itertools.chain.from_iterable(tracks), key=lambda slot: slot.visit.raw)
    return tuple((a, b) for a, b in zip(route, route[1:])
                 if b.visit.raw == a.visit.raw + 1 and a.token == b.token)


def forecast_counts(target, forward):
    return tuple(sum(slot.token in forward and forward[slot.token].visit.glyph == slot.visit.glyph
                     for slot in track)
                 for track in target)


def verify_roundtrip(observations):
    assert partition_agrees(observations)
    representatives = canonical_signature(slot.token for slot in observations)
    for i, slot in enumerate(observations):
        representative = observations[representatives[i]]
        assert representative.token == slot.token
        assert representative.visit.glyph == slot.visit.glyph
        prefix, last = divmod(representative.visit.glyph, 5)
        first, middle = divmod(prefix, 5)
        assert (first, middle, last) == slot.visit.digits


def check_pair(train, target, replay):
    seed, tail = ordered(train)
    target_seed, target_tail = ordered(target)
    target_all = target_seed + target_tail
    forward, reverse = {}, {}
    seed_fail = bind(seed, forward, reverse)
    if replay:
        assert (seed_fail is None) == partition_agrees(seed)
        verify_conflict(seed_fail)
    if seed_fail:
        return False, "training seed", seed_fail, (0, 0), (0, 0)

    counts = forecast_counts(target, forward)
    tails = forecast_counts(tuple(track[SEED_WIDTH:] for track in target), forward)
    train_fail = bind(tail, forward, reverse)
    target_fail = bind(target_all, forward, reverse) if train_fail is None else None
    if replay:
        assert (train_fail is None) == partition_agrees(seed + tail)
        assert (train_fail is None and target_fail is None) == partition_agrees(seed + tail + target_all)
        verify_conflict(train_fail)
        verify_conflict(target_fail)
        for track, count, suffix_count in zip(target, counts, tails):
            indirect = [any(row.token == slot.token and row.visit.glyph == slot.visit.glyph
                            for row in seed) for slot in track]
            assert sum(indirect) == count and sum(indirect[SEED_WIDTH:]) == suffix_count
    if train_fail:
        return False, "training suffix", train_fail, counts, tails
    if target_fail:
        return False, ("target seed" if target_fail[2].clock < SEED_WIDTH else "target suffix"), target_fail, counts, tails
    if replay:
        verify_roundtrip(seed + tail + target_all)
    if sum(counts) < FORECAST_FLOOR or not all(counts):
        return False, "insufficient forecasts", None, counts, tails
    return True, "exact transfer", None, counts, tails


def maximum_disjoint(edges, count):
    neighbor = [set() for _ in range(count)]
    for i, j in edges:
        neighbor[i].add(j)
        neighbor[j].add(i)

    @lru_cache(None)
    def best(remaining):
        if not remaining:
            return 0
        head, *rest = remaining
        return max([best(tuple(rest))] + [
            1 + best(tuple(other for other in rest if other != j))
            for j in rest if j in neighbor[head]
        ])

    return best(tuple(i for i, adj in enumerate(neighbor) if adj))


def make_windows(panels, source_by_arm):
    return {
        setting: {
            name: placement(visits, anchor(visits, setting[1]), setting[2],
                            tuple(map(len, source_by_arm[setting[0]])))
            for name, visits in panels.items()
        }
        for setting in SETTINGS
    }


def examine(windows, source_by_arm, detail=False):
    scores = {}
    for setting, menu in windows.items():
        source = source_by_arm[setting[0]]
        panels = [(name, slots(tracks, source, name)) for name, tracks in menu.items() if tracks is not None]
        stages, edges, explanations = Counter(), set(), {}
        panel_status = {}
        for i, (name, train) in enumerate(panels):
            if detail:
                seed, tail = ordered(train)
                forward, reverse = {}, {}
                seed_fail = bind(seed, forward, reverse)
                full_fail = seed_fail or bind(tail, forward, reverse)
                assert (full_fail is None) == partition_agrees(seed + tail)
                doubles = forced_doubles(train)
                assert all(a.visit.glyph != b.visit.glyph for a, b in doubles)
                if full_fail is None:
                    verify_roundtrip(seed + tail)
                panel_status[short_name(name)] = {
                    "body_start": [track[0].visit.body for track in train],
                    "body_last": [track[-1].visit.body for track in train],
                    "first_row_pair": train[0][0].visit.pair,
                    "seed": describe_conflict(seed_fail),
                    "full": describe_conflict(full_fail),
                    "forced_adjacent": [[a.datum(), b.datum()] for a, b in doubles],
                }
            for j, (other, target) in enumerate(panels):
                if i == j:
                    continue
                passed, stage, conflict, counts, tails = check_pair(train, target, replay=detail)
                stages[stage] += 1
                if passed:
                    edges.add((min(i, j), max(i, j)))
                if detail and stage in ("target seed", "target suffix", "exact transfer"):
                    explanations[f"{short_name(name)}->{short_name(other)}"] = {
                        "stage": stage,
                        "forecasts": counts,
                        "suffix_forecasts": tails,
                        "conflict": describe_conflict(conflict),
                    }
        matching = maximum_disjoint(edges, len(panels))
        if detail:
            unordered_edges = sorted((short_name(panels[i][0]), short_name(panels[j][0])) for i, j in edges)
            scores[setting_name(setting)] = {
                "panels": panel_status,
                "stages": dict(stages),
                "eligible_directed_transfers": sum(stages.values()),
                "undirected_edges": unordered_edges,
                "disjoint": matching,
                "forecasts_after_qualified_seed": explanations,
            }
        else:
            scores[setting_name(setting)] = matching
    return scores


def shuffle_types(source, rng):
    known = known_types(source)
    counts = Counter(token for line in source for token in line[SEED_WIDTH:])
    groups = defaultdict(list)
    for token in sorted(known.intersection(counts)):
        groups[(counts[token], token[1:])].append(token)
    rename = {}
    for group in groups.values():
        rearranged = list(group)
        rng.shuffle(rearranged)
        rename.update(zip(group, rearranged))
    shuffled = tuple(
        line[:SEED_WIDTH] + tuple(rename.get(token, token) for token in line[SEED_WIDTH:])
        for line in source
    )
    old_tail = tuple(token for line in source for token in line[SEED_WIDTH:])
    new_tail = tuple(token for line in shuffled for token in line[SEED_WIDTH:])
    assert Counter(old_tail) == Counter(new_tail)
    assert canonical_signature(old_tail) == canonical_signature(new_tail)
    assert tuple(token in known for token in old_tail) == tuple(token in known for token in new_tail)
    return shuffled, sorted(map(len, groups.values()), reverse=True)
