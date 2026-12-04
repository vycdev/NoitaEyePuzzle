"""Screen one common clause insertion or deletion with both literal variant flanks."""

from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter

import crib
import shared_repair
from scripts.work.W235 import replay
from scripts.work.W221 import audit as physical_audit

ALPHABET = tuple(replay.ALPHABET)
INSERT = "?"
SEED = 2351501
PLANS = tuple((kind, position) for kind, stop in (("deletion", 15), ("insertion", 16))
              for position in range(1, stop))


def amended(source, plan, letter):
    kind, position = plan
    clause = source.clause
    aft = position + (kind == "deletion")
    return crib.prior.Source(source.lead, clause[:position] + letter + clause[aft:], source.noun, source.verb)


def edit_letters(plan):
    return ALPHABET if plan[0] == "insertion" else ("",)


def known_conflict(letters, raw):
    seen = {}
    for i, (letter, glyph) in enumerate(zip(letters, raw)):
        if letter == INSERT:
            continue
        earlier, first = seen.setdefault(glyph, (i, letter))
        if first != letter:
            return (earlier, i), seen
    return None, seen


def independent_pool(letters, raw):
    # Sorting by glyph is independent of the trial ledger's chronological bindings.
    by_glyph = defaultdict(set)
    inverse = defaultdict(set)
    for glyph, letter in sorted(zip(raw, letters)):
        by_glyph[glyph].add(letter)
        inverse[letter].add(glyph)
    exact = all(len(names) == 1 for names in by_glyph.values())
    return exact, exact and max(map(len, inverse.values())) <= 3


def probe(source, plan, anchor, observed, physical=None):
    template = amended(source, plan, INSERT if plan[0] == "insertion" else "")
    begin, end = anchor + template.start, anchor + template.stop
    if not 0 <= begin <= end <= len(observed):
        return None
    raw = observed[begin + 2:end]
    partly_known = template.full[2:]
    assert len(raw) == len(partly_known)
    conflict, seen = known_conflict(partly_known, raw)
    if conflict is not None:
        i, j = conflict
        assert raw[i] == raw[j] and partly_known[i] != partly_known[j]
        assert INSERT not in (partly_known[i], partly_known[j])
        if physical is not None:
            a, b = physical[begin + 3 + i], physical[begin + 3 + j]
            assert a[1] == b[1] == physical_audit.base5(raw[i]) and set(a[0]).isdisjoint(b[0])
        return dict(any_pool=set(), three_pool=set(), fixed=set())
    options = set(edit_letters(plan))
    if INSERT in partly_known:
        raw_insert = raw[partly_known.index(INSERT)]
        if raw_insert in seen:
            options.intersection_update((seen[raw_insert][1],))
    result = dict(any_pool=set(), three_pool=set(), fixed=set())
    for letter in edit_letters(plan):
        full = amended(source, plan, letter)
        exact, capped = independent_pool(full.full[2:], raw)
        assert exact == (letter in options)
        if not exact:
            continue
        result["any_pool"].add(letter)
        if not capped:
            continue
        result["three_pool"].add(letter)
        tags = crib.types({"X": full})["X"]
        tested = crib.at_leg(full, tags, anchor, observed)
        typed = replay.relative_types((full.lead, full.clause, "", full.noun, full.verb))
        assert typed == tags
        expected = replay.equality_pairs(typed) == replay.equality_pairs(dict(zip(typed, raw)))
        assert tested.exact == expected
        if tested.exact:
            result["fixed"].add(letter)
    return result


def splice(prefix_size, centre, rng, length=64):
    prefix = []
    for p in range(prefix_size):
        blocked = set(prefix[-1:])
        if p == prefix_size - 1:
            blocked.add(centre[0])
        prefix.append(rng.choice([glyph for glyph in range(83) if glyph not in blocked]))
    full = prefix + centre
    while len(full) < length:
        full.append(rng.choice([glyph for glyph in range(83) if glyph != full[-1]]))
    assert crib.no_doubles(full)
    return full


def make_plants(sources):
    rng = Random(SEED)
    eligible = {kind: [] for kind in ("insertion", "deletion")}
    clean = {kind: [] for kind in eligible}
    for plan in PLANS:
        for letter in edit_letters(plan):
            eligible[plan[0]].append((plan, letter))
            variants = {v: amended(sources[v], plan, letter) for v in "AB"}
            tagged = crib.types(variants)
            if all(not repeats for repeats in crib.repeat_neighbors(tagged).values()):
                clean[plan[0]].append((plan, letter))
    out = []
    for arm, menu in (("three_pool", eligible), ("fixed", clean)):
        for kind, alternatives in menu.items():
            assert alternatives
            for case in range(12):
                plan, letter = rng.choice(alternatives)
                order = ("AB", "BA")[case % 2]
                bodies = []
                supplied_key_checks = 0
                for v in order:
                    full = amended(sources[v], plan, letter)
                    if arm == "three_pool":
                        body = splice(12 + full.start, shared_repair.encode(full.full, rng), rng)
                        supplied_key_checks += len(full.full)
                    else:
                        alphabet = sorted(set(full.full), key=crib.model.RANK.get)
                        body, history, chart_entries = crib.synthetic_body(full, 12, alphabet, rng)
                        chart = {(token, tag): name for token, tag, name in chart_entries}
                        for i, raw in enumerate(body[12 + full.start:12 + full.stop], 2):
                            assert chart[replay.tag_at(history + full.full, i)] == raw
                            supplied_key_checks += 1
                    assert crib.no_doubles(body)
                    bodies.append(body)
                left, right = [probe(sources[v], plan, 12, body) for v, body in zip(order, bodies)]
                assert letter in left[arm] & right[arm]
                shifted = probe(sources[order[1]], plan, 11, bodies[1])
                out.append(dict(arm=arm, kind=kind, plan=plan, letter=letter, order=order,
                                shifted=bool(left[arm] & shifted[arm]), glyph_cells=supplied_key_checks))
    return dict(plants=out, source_eligible={arm: {k: len(v) for k, v in menu.items()}
                                            for arm, menu in (("three_pool", eligible), ("fixed", clean))})


def main():
    started = perf_counter()
    hashes = {}
    sources, _ = crib.prior.load_sources(hashes)
    rows = crib.framing.passages(hashes)
    _, bodies, physical = physical_audit.load_frames()
    placements = [crib.prior.Site(row.identifier, offset, tuple((panel, anchor + offset) for panel, anchor in row.legs))
                  for row in rows for offset in range(row.width - 15 + 1)]
    assert len(placements) == 263
    stats = {scope: {kind: {order: Counter() for order in crib.ORDERS} for kind in ("deletion", "insertion")}
             for scope in ("all", "original")}
    known_probes = {}
    witnesses = {method: set() for method in ("any_pool", "three_pool", "fixed")}
    for site in placements:
        for plan in PLANS:
            known = []
            for panel, anchor in site.legs:
                options = {}
                for v, source in sources.items():
                    key = (panel, anchor, plan, v)
                    if key not in known_probes:
                        known_probes[key] = probe(source, plan, anchor, bodies[panel], physical[panel])
                    options[v] = known_probes[key]
                known.append(options)
            for order in crib.ORDERS:
                left, right = [leg[v] for leg, v in zip(known, order)]
                if left is None or right is None:
                    continue
                count = dict(plans=1, bounded=len(edit_letters(plan)))
                for method in witnesses:
                    choices = left[method] & right[method]
                    count[method] = len(choices)
                    for letter in choices:
                        clause = amended(sources["A"], plan, letter).clause
                        witnesses[method].add((site.identifier, site.offset, order, clause))
                stats["all"][plan[0]][order].update(count)
                if site.offset in crib.prior.OFFSETS:
                    stats["original"][plan[0]][order].update(count)
    unique = Counter()
    for plan in PLANS:
        unique[plan[0]] += len(edit_letters(plan))
    distinct_clauses = {kind: len({amended(sources["A"], plan, letter).clause
                                 for plan in PLANS if plan[0] == kind for letter in edit_letters(plan)})
                        for kind in unique}
    control = make_plants(sources)
    summary = dict(totals=stats, distinct_clauses=distinct_clauses, edit_menu=unique,
                   witnesses={model: sorted(rows) for model, rows in witnesses.items()}, controls=control,
                   independent_leg_placements=len(known_probes), input_sha256=replay.load("primary.json")["input_sha256"],
                   wall_seconds=perf_counter() - started)
    crib.save("shared_indel.json", summary)
    print(stats)
    print("witnesses", {k: sorted(v) for k, v in witnesses.items()}, "seconds", summary["wall_seconds"])


if __name__ == "__main__":
    main()
