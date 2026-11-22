"""Require the first hidden glyph to land on a W4 reader after the known prefix."""

from contextlib import nullcontext
from pathlib import Path
import sys
from unittest.mock import patch

import cf1583_worker
from cl1466_engine import load_case
from fm1577_common import awake, read, write
from fm1577_encoding import build
from lg1603_worker import restrict
from sc1409_replay_sat import FALSE, TRUE


def boundary_glyphs(packet, cropped):
    """Export one ciphertext glyph per open boundary, with no hidden letters."""
    return [line[len(prefix)] if len(prefix) < len(line) else None
            for line, prefix in zip(packet["ciphertext"], cropped["crib"], strict=True)]


def add_boundaries(pool, glyphs):
    """Project the missing final transport onto the unread destination sites.

    With a bijective deck, the glyph is readable exactly when it is absent
    from every unread site. For any selected arc into such a site, the glyph
    must differ from the arc's source glyph before the move. This projects
    the exact update without allocating another symbolic deck or letters.
    """
    details = dict(observations=sum(glyph is not None for glyph in glyphs),
                   unique_observations=0, existing_states=0, projected_states=0,
                   clauses=0, variables=0)
    if pool.names is None:
        return details
    formula = pool.formula
    unread = sorted(set(range(pool.n)) - set(pool.readers))
    observations = {}
    for path, crib, glyph in zip(pool.paths, pool.case.crib, glyphs, strict=True):
        if glyph is not None:
            observations[path[-1], glyph] = (path, crib)
    details["unique_observations"] = len(observations)
    existing, projected, emitted = set(), set(), set()
    previous = formula.counts()

    def exclude(deck, slot, glyph, guard=TRUE):
        if deck.permutation is not None:
            terms = (-deck.positions_for(glyph).get(slot, FALSE),)
        else:
            terms = tuple(-bit if glyph >> offset & 1 else bit
                          for offset, bit in enumerate(deck.bits(slot)))
        clause = tuple(sorted(set((-guard, *terms)) - {FALSE}))
        if TRUE not in clause and not any(-lit in clause for lit in clause) and clause not in emitted:
            emitted.add(clause)
            formula.add(*clause)

    with formula.section("first_hidden_reader"):
        for (state, glyph), (path, crib) in observations.items():
            if state in pool.decks:
                existing.add(state)
                for destination in unread:
                    exclude(pool.decks[state], destination, glyph)
                continue
            source, move = pool.decks[path[-2]], pool.moves[crib[-1]]
            projected.add(state)
            for destination in unread:
                for old, arc in move.inverse[destination].items():
                    exclude(source, old, glyph, arc)
    current = formula.counts()
    return details | dict(existing_states=len(existing), projected_states=len(projected),
                          clauses=current["clauses"] - previous["clauses"],
                          variables=current["variables"] - previous["variables"])


def independent_positions(packet, key, glyphs=None):
    """Replay by pushing the position of each glyph from the common reset."""
    n, a, sites = (packet[name] for name in ("n", "a", "sites"))
    q, rows, text = (key[name] for name in ("q", "T", "plaintext"))
    assert len(set(sites)) == len(sites) == a
    assert sorted(q) == list(range(n)) and len(rows) == a
    assert all(sorted(row) == list(range(n)) and sum(i != old for i, old in enumerate(row)) <= 4
               for row in rows)
    assert all(q[slot] == value for slot, value in packet["names"])
    assert all(rows[x] == row for x, row in packet["moves"])
    assert "sites" not in key or key["sites"] == sites
    routes = [[row.index((old - 1) % n) for old in range(n)] for row in rows]
    reset = [q.index(glyph) for glyph in range(n)]
    boundary = []
    if glyphs is None:
        glyphs = [None] * len(packet["crib"])
    for line, crib, cipher, next_glyph in zip(text, packet["crib"], packet["ciphertext"], glyphs, strict=True):
        positions = reset
        for letter, known, glyph in zip(line, crib, cipher, strict=True):
            assert type(letter) is int and 0 <= letter < a
            assert known is None or letter == known
            assert positions[glyph] == sites[letter]
            positions = [routes[letter][pos] for pos in positions]
        if next_glyph is not None:
            position = positions[next_glyph]
            assert position in sites
            boundary.append(position)
    return dict(messages=len(text), letters=sum(map(len, text)), readable_boundaries=len(boundary))


def search(output, stop, cap, prefix_path, glyph_path):
    restrict([prefix_path, glyph_path, output, output.with_suffix(".json.tmp")])
    packet, case = read(prefix_path), load_case(prefix_path)
    glyphs = read(glyph_path) if glyph_path else None
    if glyphs is not None:
        assert len(glyphs) == len(case.crib)
        assert all(glyph is None or type(glyph) is int and 0 <= glyph < case.n for glyph in glyphs)
    details, verified = None, None
    verified_seconds = None

    def build_with_boundaries(solver, case, law):
        nonlocal details
        pool = build(solver, case, law)
        details = add_boundaries(pool, glyphs)
        return pool

    def publish(result):
        nonlocal verified, verified_seconds
        if result["certificate"] is not None and verified is None:
            verified = independent_positions(packet, result["certificate"], glyphs)
            verified_seconds = awake() - (stop - cap)
        write(output, result | dict(boundary=details, independent_replay=verified,
                                    first_verified_awake_seconds=verified_seconds))

    context = patch.object(cf1583_worker, "build", build_with_boundaries) if glyphs is not None else nullcontext()
    with context:
        cf1583_worker.search("prefix", packet, case, deadline=stop, publish=publish)


if __name__ == "__main__":
    from br1619_worker import setup

    setup()
    output, stop, cap, prefix, glyphs = sys.argv[1:]
    search(Path(output), float(stop), float(cap), Path(prefix), None if glyphs == "-" else Path(glyphs))
