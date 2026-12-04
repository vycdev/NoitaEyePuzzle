"""Replay linear and shared-phase constraints with W099's literal tagged types."""

import sys
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter

import crib
from scripts.work.W235 import replay
from scripts.work.W221 import audit as physical_audit

sys.path.insert(0, str(crib.ROOT / "scripts/work/W221"))
from scripts.work.W221 import geometry

MOD = 83
ALL = (1 << MOD) - 1
INVERSES = {k: pow(k, -1, MOD) for k in range(1, MOD)}
SEED = 2358312


def exact_chart(typed, raw, anchor, slope):
    keys, values = {}, {}
    for r, kind in typed.items():
        corrected = (raw[anchor + r] - slope * (anchor + r)) % MOD
        if keys.setdefault(kind, corrected) != corrected or values.setdefault(corrected, kind) != kind:
            return False
    return True


def slope_set(typed, raw, anchor):
    available = ALL
    for (a, left), (b, right) in combinations(typed.items(), 2):
        divisor = INVERSES[b - a]
        slope = (raw[anchor + b] - raw[anchor + a]) * divisor % MOD
        bit = 1 << slope
        available &= bit if left == right else ~bit
        if not available:
            break
    expected = frozenset(slope for slope in range(MOD) if exact_chart(typed, raw, anchor, slope))
    result = frozenset(slope for slope in range(MOD) if available & (1 << slope))
    assert result == expected
    return result


def graph_inputs(views, observations, anchors, physical=None):
    keysets = [[(i, item) for item in sorted(set(view.values()))] for i, view in enumerate(views)]
    edges = {}
    for relative in sorted(views[0].keys() & views[1].keys()):
        raw = [body[anchor + relative] for anchor, body in zip(anchors, observations)]
        if physical is not None:
            for record, anchor, glyph in zip(physical, anchors, raw):
                coordinates, digits, value = record[anchor + relative + 1]
                assert glyph == value and digits == physical_audit.base5(value) and len(set(coordinates)) == 3
        edges[relative] = ((0, views[0][relative]), (1, views[1][relative]), (raw[1] - raw[0]) % MOD)
    return keysets, edges


def phase_necessary(keysets, edges):
    keys = keysets[0] + keysets[1]
    fast = geometry.Differences(keys, MOD)
    independent = geometry.components_bfs(keys, edges.values(), MOD)
    for relative, (left, right, amount) in edges.items():
        if not fast.bind(left, right, amount):
            assert independent is None
            return "cycle", relative
    assert independent is not None
    conflicts = []
    for leg in keysets:
        for a, b in combinations(leg, 2):
            ar, av = fast.root(a)
            br, bv = fast.root(b)
            ia, da = independent[a]
            ib, db = independent[b]
            assert (ar == br) == (ia == ib)
            if ar == br:
                assert (av - bv - da + db) % MOD == 0
                if av == bv:
                    conflicts.append((a, b))
    if conflicts:
        return "collision", conflicts[0]
    return "conditions_pass", None


def change(body, absolute):
    out = list(body)
    blocked = {body[absolute]}
    if absolute:
        blocked.add(body[absolute - 1])
    if absolute + 1 < len(body):
        blocked.add(body[absolute + 1])
    out[absolute] = next((body[absolute] + delta) % MOD for delta in range(1, MOD)
                         if (body[absolute] + delta) % MOD not in blocked)
    assert crib.no_doubles(out)
    return out


def first_redundant_edge(edges):
    for r, (begin, end, _) in edges.items():
        adjacency = defaultdict(set)
        for other, (a, b, _) in edges.items():
            if other != r:
                adjacency[a].add(b)
                adjacency[b].add(a)
        reached, pending = {begin}, [begin]
        while pending:
            item = pending.pop()
            next_nodes = adjacency[item] - reached
            reached.update(next_nodes)
            pending.extend(next_nodes)
        if end in reached:
            return r
    raise AssertionError("no independently redundant phase edge")


def synthetic_types(reading, rng):
    history = "".join(rng.choice(tuple(replay.ALPHABET)) for _ in range(2))
    combined = history + reading.full
    expected = {r: replay.tag_at(combined, i + 2)
                for i, r in enumerate(range(reading.start, reading.stop))}
    assert tuple(expected.values()) == crib.model.tagged(combined)[2:]
    return expected


def synthetic_charts(views, rng):
    charts = []
    for typed in views:
        types = sorted(set(typed.values()))
        charts.append(dict(zip(types, rng.sample(range(MOD), len(types)))))
    return charts


def encode(views, charts, phases):
    out = []
    for typed, chart, phase in zip(views, charts, phases):
        inverse = {glyph: item for item, glyph in chart.items()}
        encoded = [(chart[item] + phase[r]) % MOD for r, item in typed.items()]
        assert all(inverse[(value - phase[r]) % MOD] == typed[r] for r, value in zip(typed, encoded))
        out.append(encoded)
    return out


def proper_phase(views, charts, rng):
    phase = {}
    indices = sorted(views[0].keys() | views[1].keys())
    for r in indices:
        forbidden = {(phase[r - 1] + chart[typed[r - 1]] - chart[typed[r]]) % MOD
                     for typed, chart in zip(views, charts) if r in typed and r - 1 in typed}
        phase[r] = rng.choice([glyph for glyph in range(MOD) if glyph not in forbidden])
    return phase


def synthetic(sources):
    rng = Random(SEED)
    fixed = crib.types(sources)
    report = []
    for order in crib.ORDERS:
        for replicate in range(6):
            anchors = [-sources[v].start for v in order]
            views = [synthetic_types(sources[v], rng) for v in order]
            scored = [fixed[v] for v in order]
            rate = 1 if replicate < 3 else rng.randrange(1, MOD)
            for _ in range(256):
                charts = synthetic_charts(views, rng)
                linear = [{r: rate * (anchor + r) % MOD for r in view} for anchor, view in zip(anchors, views)]
                observed = encode(views, charts, linear)
                if all(crib.no_doubles(body) for body in observed):
                    break
            assert all(crib.no_doubles(body) for body in observed)
            assert all(rate in slope_set(view, glyphs, anchor)
                       for view, glyphs, anchor in zip(scored, observed, anchors))
            repeated = next(j for i, j in combinations(scored[0], 2) if scored[0][i] == scored[0][j])
            damaged = change(observed[0], anchors[0] + repeated)
            assert rate not in slope_set(scored[0], damaged, anchors[0])

            charts = synthetic_charts(views, rng)
            phase = proper_phase(views, charts, rng)
            observed = encode(views, charts, [phase, phase])
            assert all(crib.no_doubles(body) for body in observed)
            nodes, edges = graph_inputs(scored, observed, anchors)
            assert phase_necessary(nodes, edges)[0] == "conditions_pass"
            redundant = first_redundant_edge(edges)
            damaged = change(observed[1], anchors[1] + redundant)
            assert phase_necessary(*graph_inputs(scored, [observed[0], damaged], anchors))[0] == "cycle"
            report.append(dict(order=order, rate=rate, linear_mutation=repeated, shared_phase_mutation=redundant))
    return report


def survey(sources, rows, bodies, physical):
    typed = crib.types(sources)
    known, linear_hits = {}, []
    for v, source in sources.items():
        for panel, body in bodies.items():
            for anchor in range(-source.start, len(body) - source.stop + 1):
                for relative in typed[v]:
                    _, digits, value = physical[panel][anchor + relative + 1]
                    assert body[anchor + relative] == value and physical_audit.base5(value) == digits
                allowed = slope_set(typed[v], body, anchor)
                known[panel, anchor, v] = allowed
                if allowed:
                    linear_hits.append((panel, anchor, v, sorted(allowed)))
    totals = {scope: {order: Counter() for order in crib.ORDERS} for scope in ("all", "original")}
    survivors = []
    for row in rows:
        panels, starts = zip(*row.legs)
        observations = [bodies[p] for p in panels]
        phys = [physical[p] for p in panels]
        for offset in range(row.width - 15 + 1):
            anchors = [start + offset for start in starts]
            for order in crib.ORDERS:
                candidates = [known.get((panel, anchor, v)) for panel, anchor, v in zip(panels, anchors, order)]
                if None in candidates:
                    continue
                left, right = candidates
                shared = left & right
                keys, edges = graph_inputs([typed[v] for v in order], observations, anchors, phys)
                status, evidence = phase_necessary(keys, edges)
                for scope in ("all", "original") if offset in crib.prior.OFFSETS else ("all",):
                    totals[scope][order].update(bounded=1, fixed_zero=int(0 in shared), fixed_one=int(1 in shared),
                                               common_linear=int(bool(shared)), off_by_body=int(bool(left and right)))
                    totals[scope][order][status] += 1
                if shared or left and right or status == "conditions_pass":
                    survivors.append(dict(row=row.identifier, offset=offset, order=order, rated=sorted(shared),
                                          each=[sorted(left), sorted(right)], graph=status, evidence=evidence))
    return totals, len(known), linear_hits, survivors


def main():
    started = perf_counter()
    hashes = {}
    sources, _ = crib.prior.load_sources(hashes)
    rows = crib.framing.passages(hashes)
    _, bodies, physical = physical_audit.load_frames()
    qualification = synthetic(sources)
    totals, count, hits, survivors = survey(sources, rows, bodies, physical)
    report = dict(control=qualification, totals=totals, individual_screened=count, linear_hits=hits,
                  survivors=survivors, input_sha256=replay.load("primary.json")["input_sha256"],
                  wall_seconds=perf_counter() - started)
    crib.save("tagged_phase.json", report)
    print(totals)
    print("individual", count, "hits", len(hits), "survivors", survivors, "seconds", report["wall_seconds"])


if __name__ == "__main__":
    main()
