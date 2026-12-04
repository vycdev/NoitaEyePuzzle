"""Bound the effect of at most two letter changes in the shared moon clause."""

import json
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter

import audit
import clock
import screen

MOD = 83
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
FAMILIES = ("stationary", "unit", "linear", "quadratic")


def repeat_cells(text, retained, backwards=False):
    groups = defaultdict(list)
    for cell in retained:
        groups[text[cell]].append(cell)
    if backwards:
        return tuple((group[-1], cell) for group in reversed(list(groups.values())) for cell in reversed(group[:-1]))
    return tuple((group[0], cell) for group in groups.values() for cell in group[1:])


def coefficients(i, j):
    return j - i, (j - i) * (i + j - 1) // 2


def independent_symbolic(coords):
    """Reduce equations with unevaluated right-hand sides, apart from the two fixed gauges."""
    rows = [list(coefficients(a, b)) + [int(i == j) for j in range(len(coords))]
            for i, (a, b) in enumerate(coords)]
    for col in (0, 1):
        pivot = next((p for p in range(col, len(rows)) if rows[p][col] % MOD), None)
        if pivot is None:
            raise AssertionError("a mask made the quadratic phase underdetermined")
        rows[col], rows[pivot] = rows[pivot], rows[col]
        inverse = pow(rows[col][col] % MOD, -1, MOD)
        rows[col] = [(v * inverse) % MOD for v in rows[col]]
        for i, row in enumerate(rows):
            if i != col:
                rows[i] = [(a - row[col] * b) % MOD for a, b in zip(row, rows[col])]
    return tuple(tuple((i, val) for i, val in enumerate(row[2:]) if val) for row in rows)


def build_patterns(clause):
    plans = []
    for size in (0, 1, 2):
        for erased in combinations(range(len(clause)), size):
            retained = tuple(i for i in range(len(clause)) if i not in erased)
            first = repeat_cells(clause, retained)
            spans = tuple(coefficients(i, j) for i, j in first)
            a, b = spans[0]
            other, determinant = next((i, (a * e - c * b) % MOD) for i, (c, e) in enumerate(spans)
                                      if (a * e - c * b) % MOD)
            c, e = spans[other]
            reverse = repeat_cells(clause, retained, backwards=True)
            plans.append({"erased": erased, "kept": retained, "primary_pairs": first,
                          "span": spans, "inverse": pow(a % MOD, -1, MOD),
                          "second_pivot": (other, a, b, c, e, pow(determinant, -1, MOD)),
                          "audit_pairs": reverse, "audit_elimination": independent_symbolic(reverse),
                          "symbol_count": len({clause[p] for p in retained}),
                          "partition": audit.canonical([clause[p] for p in retained])})
    return plans


def head_candidates(plan, raw):
    deltas = tuple(raw[j] - raw[i] for i, j in plan["primary_pairs"])
    second, a, b, c, e, inv = plan["second_pivot"]
    y0, y1 = deltas[0], deltas[second]
    params = ((0, 0), (1, 0), (y0 * plan["inverse"] % MOD, 0),
              ((e * y0 - b * y1) * inv % MOD, (a * y1 - c * y0) * inv % MOD))
    successes = {}
    for family, (rate, acceleration) in zip(FAMILIES, params):
        if all((d - x * rate - y * acceleration) % MOD == 0 for (x, y), d in zip(plan["span"], deltas)):
            adjusted = {(raw[p] - clock.phase(p, rate, acceleration)) % MOD for p in plan["kept"]}
            if len(adjusted) == plan["symbol_count"]:
                successes[family] = (rate, acceleration)
    return successes


def separately_check_head(plan, raw):
    rhs = tuple((raw[b] - raw[a]) % MOD for a, b in plan["audit_pairs"])
    a, b = plan["audit_pairs"][0]
    linear = rhs[0] * pow((b - a) % MOD, -1, MOD) % MOD
    constraints = [sum(rhs[i] * c for i, c in row) % MOD for row in plan["audit_elimination"]]
    options = ((0, 0), (1, 0), (linear, 0), tuple(constraints[:2]))
    checked = {}
    for family, (r, a) in zip(FAMILIES, options):
        shift = [clock.phase(i, r, a) for i in plan["kept"]]
        exposed = [(raw[i] - v) % MOD for i, v in zip(plan["kept"], shift)]
        if audit.canonical(exposed) == plan["partition"]:
            checked[family] = (r, a)
    return checked


def repair(text, anchor, body, erased, params):
    if not clock.in_bounds(text, anchor, body):
        return None
    raw = body[anchor + text.start:anchor + text.stop]
    old = text.full
    known, inverse = {}, {}
    names = [(raw[i] - clock.phase(i + text.start, *params)) % MOD for i in range(len(old))]
    for i, (letter, glyph) in enumerate(zip(old, names)):
        if i + text.start not in erased:
            if known.setdefault(letter, glyph) != glyph or inverse.setdefault(glyph, letter) != letter:
                return None
    fresh = iter(ch for ch in LETTERS if ch not in known)
    repaired = list(old)
    for rel in erased:
        i = rel - text.start
        glyph = names[i]
        if glyph not in inverse:
            inverse[glyph] = next(fresh)
        repaired[i] = inverse[glyph]
    assert len(set(inverse.values())) == len(inverse)
    direct = {letter: glyph for glyph, letter in inverse.items()}
    for j, (letter, glyph) in enumerate(zip(repaired, raw), text.start):
        assert (direct[letter] + clock.phase(j, *params)) % MOD == glyph
    altered = tuple(rel for rel in erased if repaired[rel - text.start] != old[rel - text.start])
    return altered


def independent_excerpt(text, anchor, body, erased, params):
    if not clock.in_bounds(text, anchor, body):
        return False
    cells = [(j, letter) for j, letter in enumerate(text.full, text.start) if j not in erased]
    expected = [letter for _, letter in cells]
    supplied = [(body[anchor + j] - clock.phase(j, *params)) % MOD for j, _ in cells]
    return audit.canonical(supplied) == audit.canonical(expected)


def mask_controls(source, plans):
    rng = Random(2212256)
    roster = {plan["erased"]: plan for plan in plans}
    counts = {}
    for family in FAMILIES:
        for i in range(12):
            text = source["AB"[i % 2]]
            # Alternate the number of changed cells independently of the excerpt version.
            erased = tuple(sorted(rng.sample(range(15), 1 + (i // 2) % 2)))
            plan = roster[erased]
            new = list(text.full)
            inverse_start = -text.start
            names = dict(zip(LETTERS, rng.sample(range(MOD), len(LETTERS))))
            for rel in erased:
                position = inverse_start + rel
                new[position] = rng.choice([ch for ch in LETTERS if ch != new[position]])
            params = {"stationary": (0, 0), "unit": (1, 0),
                      "linear": (rng.randrange(2, MOD), 0),
                      "quadratic": (rng.randrange(MOD), rng.randrange(1, MOD))}[family]
            raw = [(names[ch] + clock.phase(rel, *params)) % MOD for rel, ch in enumerate(new, text.start)]
            head = raw[inverse_start:inverse_start + 15]
            assert head_candidates(plan, head)[family] == params
            assert separately_check_head(plan, head)[family] == params
            assert repair(text, inverse_start, raw, erased, params) is not None
            assert independent_excerpt(text, inverse_start, raw, erased, params)
        counts[family] = 12
    return counts


def audit_corpus(source, plans, bodies, physical):
    minimal = {}
    totals = Counter()
    for panel, body in bodies.items():
        for anchor in range(len(body) - 14):
            raw_head = body[anchor:anchor + 15]
            head_min = {}
            complete = {}
            for plan in plans:
                candidates = head_candidates(plan, raw_head)
                assert candidates == separately_check_head(plan, raw_head)
                totals["audited_anchor_mask_combinations"] += 1
                size = len(plan["erased"])
                for family, params in candidates.items():
                    totals[f"{family}_passing_masks"] += 1
                    head_min.setdefault(family, size)
                    erased = plan["erased"]
                    for version, text in source.items():
                        exact = repair(text, anchor, body, erased, params)
                        assert (exact is not None) == independent_excerpt(text, anchor, body, erased, params)
                        if exact is None:
                            continue
                        totals["full_repaired_mask_witnesses"] += 1
                        key = (family, version)
                        if key not in complete or len(exact) < len(complete[key]):
                            complete[key] = exact
                    for i in plan["kept"]:
                        physical_glyph = physical[panel][anchor + i + audit.TRIM]
                        assert physical_glyph[1] == audit.base5(raw_head[i]) and physical_glyph[2] == raw_head[i]
                        totals["physical_head_cells_replayed"] += 1
            minimal[panel, anchor] = head_min, complete
    return minimal, totals


def summarize(minimal, sites=None):
    anchors = minimal if sites is None else clock.all_anchors(sites)
    head = {family: Counter() for family in FAMILIES}
    full = {family: {version: Counter() for version in ("A", "B")} for family in FAMILIES}
    for key in anchors:
        h, f = minimal[key]
        for family in FAMILIES:
            head[family][h.get(family, "no_repair")] += 1
            for version in ("A", "B"):
                witness = f.get((family, version))
                full[family][version][len(witness) if witness is not None else "no_repair"] += 1
    result = {"distinct_anchors": len(anchors), "head_minimum": head, "complete_minimum_including_unbounded": full}
    if sites is not None:
        pairing = {}
        for family in FAMILIES:
            counts = Counter()
            mixed_hits = set()
            for site in sites:
                left, right = (minimal[leg][1] for leg in site.legs)
                for order in screen.ORDERS:
                    if (family, order[0]) in left and (family, order[1]) in right:
                        counts[order] += 1
                        if order[:1] != order[1:]:
                            mixed_hits.add(site.legs)
            direct = audit.direct_statistics(mixed_hits)
            assert direct == screen.maximum_disjoint_bodies(tuple(tuple(panel for panel, _ in legs) for legs in mixed_hits))
            pairing[family] = dict(counts=counts, disjoint_mixed_pairs=direct)
        result["pairs"] = pairing
    return result


def main():
    started = perf_counter()
    rows, bodies, physical = audit.load_frames()
    source, _ = screen.load_sources({})
    clause = source["A"].clause
    plans = build_patterns(clause)
    plants = mask_controls(source, plans)
    minimal, audits = audit_corpus(source, plans, bodies, physical)
    stats = {"mask_plants_passed": plants, "full_rank_masks": len(plans), "audits": audits,
             "all_bodies": summarize(minimal), "original": summarize(minimal, tuple(clock.atlas_sites(rows, False))),
             "expanded": summarize(minimal, tuple(clock.atlas_sites(rows, True))),
             "complete_witnesses": [{"body": panel, "anchor": anchor, "family": family, "version": version,
                                     "changed_clause_positions": mask}
                                    for (panel, anchor), (_, endings) in minimal.items()
                                    for (family, version), mask in endings.items()],
             "seconds": perf_counter() - started}
    (audit.OUT / "edits.json").write_text(json.dumps(stats, indent=2) + "\n")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
