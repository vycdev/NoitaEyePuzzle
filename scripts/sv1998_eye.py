"""One gated physical replay and necessary opening checks for a flagged order."""

from functools import cache
from hashlib import sha1
from itertools import product
import json
from random import Random

from os1967_filter import Census
from sz1996_practice import digest, geometry
from vd1852_stat import opening_geometry

from sv1998_practice import unframe
from sv1998_stat import N, orders


def checked_json(payload, blob):
    assert sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest() == blob
    return json.loads(payload)


def replay(payload, blob, archive):
    packet, headers, names = [], [], []
    directions = 0
    data = checked_json(payload, blob)["messages"]
    for name, message in sorted(data.items(), key=lambda item: item[1]["engine_id"]):
        rows = message["rows"]
        values, cells = unframe(zip(rows[::2], rows[1::2], strict=True))
        for value, positions, trigram in zip(values, cells, message["trigrams"], strict=True):
            assert value == trigram["value"]
            assert [list(p) for p in positions] == trigram["coordinates"]
            assert [rows[r][c] for r, c in positions] == trigram["digits"]
        assert values == message["values"]
        assert len({p for cell in cells for p in cell}) == sum(map(len, rows))
        names.append(name)
        headers.append(values[0])
        packet.append(values[1:])
        directions += sum(map(len, rows))
    assert (names, headers, directions) == (archive["names"], archive["headers"], archive["directions"])
    assert list(map(len, packet)) == archive["lengths"]
    assert set().union(*map(set, packet)) == set(range(N))
    assert all(x != y for row in packet for x, y in zip(row, row[1:]))
    assert opening_geometry(packet) == (archive["opening_pairs"], archive["opening_tree"])
    assert digest(packet) == archive["body_sha256"]
    return packet


def separated(sites, advance):
    return all((u + advance) % N not in sites for u in sites)


def pattern(row):
    seen = {}
    return [seen.setdefault(u, len(seen)) for u in row]


def intersect(census, by_body, advance, check):
    """Find schedules with a common first-space reader and legal initial reader sites."""
    @cache
    def suffix(state):
        check()
        for selected, _, children in census.edges(state):
            tails = [suffix(child) for child in children]
            if all(tail is not None for tail in tails):
                return ((state[1], selected), *(item for tail in tails for item in tail))
        return None

    def combine(state, s):
        if state[0] != 0:
            return suffix(state)
        check()
        _, t, mask, _ = state
        wanted = sum(1 << i for i in range(len(by_body))
                     if mask & (1 << i) and by_body[i][t] == s)
        for selected, _, children in census.edges(state):
            if selected == wanted:
                tails = [combine(child, s) for child in children]
                if all(tail is not None for tail in tails):
                    return ((t, selected), *(item for tail in tails for item in tail))
        return None

    def masks(witness):
        return tuple(sum(1 << t for t, chosen in witness if chosen & (1 << i))
                     for i in range(len(by_body)))

    result = []
    for site in range(N):
        # Each initial anchor can end only at its first occurrence of the space site.
        head = [row[:row.index(site)] if site in row else row for row in by_body]
        ordinary = {u for row in head for u in row}
        if len(ordinary) > 26 or not separated(ordinary | {site}, advance):
            continue
        witness = combine(census.roots[0], site)
        if witness is not None:
            bits = masks(witness)
            assert census.contains(bits)
            result.append(dict(space_site=site,
                               schedule_example=[[t for t in range(census.k) if mask & (1 << t)]
                                                 for mask in bits]))
    suffix.cache_clear()
    return result


def opening_checks(packet, hypothesis, handoff, check):
    assert handoff["body_order"] == geometry()["names"]
    # 1967 used one consistent arbitrary glyph naming across all bodies.
    renaming = {}
    canonical = [[renaming.setdefault(g, len(renaming)) for g in row[:24]] for row in packet]
    assert canonical == handoff["canonical_openings"]
    advance = hypothesis["advance"]
    q = orders()[2][hypothesis["order"]]
    sites = [[(int(q[g]) - advance*t) % N for t, g in enumerate(row[:24])] for row in packet]
    candidates = []
    for name, row in zip(handoff["body_order"], sites, strict=True):
        by_length = []
        for length in range(1, 17):
            before, space = row[:length], row[length]
            if space not in before and separated(set(before) | {space}, advance):
                by_length.append(dict(length=length, space_site=space, pattern=pattern(before)))
        candidates.append(dict(body=name, u=row[:17], first_word_candidates=by_length))
    results = []
    for k in (12, 18, 24):
        for arm, costs in handoff["rankings"].items():
            glyphs = [row[:k] for row in canonical]
            census = Census(glyphs, costs, check)
            allowed = intersect(census, [row[:k] for row in sites], advance, check)
            results.append(dict(k=k, arm=arm, compatible=bool(allowed),
                                consistent_space_sites_and_examples=allowed))
    return dict(hypothesis=hypothesis, bodies=candidates, schedules=results)


def toy_audit(check):
    """Compare compatible first-space sites with exhaustive short schedule pairs."""
    rng = Random(1998)
    checks, positive = 0, 0
    for draw in range(24):
        k = 4 + draw % 2
        m = rng.randrange(1, N)
        first = rng.sample(range(N), k)
        shared = draw % 4
        last = first[:shared] + rng.sample([g for g in range(N) if g not in first], k - shared)
        glyphs = [first, last]
        sites = [[(g - m*t) % N for t, g in enumerate(row)] for row in glyphs]
        census = Census(glyphs, ((0, None), (0, 0), (0, 0), (None, 0)), check)
        expected = set()
        for masks in product(range(1 << k), repeat=2):
            if not census.contains(masks):
                continue
            first_space = [next((t for t in range(k) if mask & (1 << t)), k) for mask in masks]
            anchors = {row[t] for row, t in zip(sites, first_space, strict=True) if t < k}
            ordinary = {u for row, t in zip(sites, first_space, strict=True) for u in row[:t]}
            if len(anchors) == 1 and not anchors & ordinary and separated(ordinary | anchors, m):
                expected.update(anchors)
        observed = {row["space_site"] for row in intersect(census, sites, m, check)}
        assert observed == expected
        checks += 1
        positive += bool(expected)
    assert 0 < positive < checks
    return dict(schedules_checked=checks, compatible_toys=positive)
