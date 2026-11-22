"""Zero-decision refutation for one candidate W4 reader layout."""
from collections import Counter
from pathlib import Path
import sys

from ck1571_transport import CheckedCadical
from cl1466_engine import load_case
from fm1577_common import awake, write
from fm1577_encoding import build, opening_root
from fm1577_worker import SEED, limit_reads, solve


def moves_filter(case, root, expired):
    """Check necessary move relations using known reads only."""
    n, a = case.n, case.a
    width = 4
    moves = [root["root_domains"][x*n:(x+1)*n] for x in range(a)]
    diagonal = [1 << ((site+1) % n) for site in range(n)]
    full = (1 << n) - 1
    passive = set()
    two_step = set()
    for crib, cipher in zip(case.crib, case.ciphertext, strict=True):
        end = crib.index(None) if None in crib else len(crib)
        readers = [case.readers[x] for x in crib[:end]]
        for start, read_site in enumerate(readers):
            dest, guards = read_site, set()
            for t in range(start, min(end - 1, start + 12)):
                dest = (dest - 1) % n
                guards.add((crib[t], dest))
                if (cipher[t+1] == cipher[start]) != (readers[t+1] == dest):
                    passive.add(tuple(sorted(guards)))
            if start+2 < end and cipher[start] == cipher[start+2]:
                two_step.add((crib[start], crib[start+1], read_site, readers[start+2]))
    passive = sorted(passive, key=lambda row: (len(row), row))
    two_step = sorted(two_step)

    for iteration in range(1, 33):
        if expired():
            return "CAPPED", "time", iteration
        previous = [row[:] for row in moves]
        for row in moves:
            if 0 in row:
                return "UNSAT", "empty_move_destination", iteration
            singleton = [mask for mask in row if mask.bit_count() == 1]
            if len(singleton) != len(set(singleton)):
                return "UNSAT", "duplicate_move_source", iteration
            used = sum(singleton)
            for dest, mask in enumerate(row):
                if mask.bit_count() > 1:
                    row[dest] &= full ^ used
            if 0 in row:
                return "UNSAT", "empty_move_destination", iteration
            sources = [0] * n
            for dest, mask in enumerate(row):
                while mask:
                    bit = mask & -mask
                    sources[bit.bit_length()-1] |= 1 << dest
                    mask ^= bit
            if 0 in sources:
                return "UNSAT", "empty_move_source", iteration
            for source, options in enumerate(sources):
                if options.bit_count() == 1:
                    row[options.bit_length()-1] &= 1 << source
            displaced = [d for d, mask in enumerate(row) if not mask & diagonal[d]]
            if len(displaced) > width:
                return "UNSAT", "width", iteration
            if len(displaced) == width:
                for d, mask in enumerate(row):
                    if mask & diagonal[d]:
                        row[d] = diagonal[d]

        for x, y, source, dest in two_step:
            mid_sources = moves[y][dest]
            source_bit = 1 << source
            mids = 0
            for mid in range(n):
                if mid_sources & (1 << mid) and moves[x][mid] & source_bit:
                    mids |= 1 << mid
            if not mids:
                return "UNSAT", "two_step", iteration
            moves[y][dest] &= mids
            for mid, mask in enumerate(moves[x]):
                if not mids & (1 << mid):
                    moves[x][mid] = mask & (full ^ source_bit)

        for guards in passive:
            possible = []
            for x, dest in guards:
                mask = moves[x][dest]
                if not mask & diagonal[dest]:
                    break  # This path already has a forced displacement.
                if mask != diagonal[dest]:
                    possible.append((x, dest))
                    if len(possible) > 1:
                        break
            else:
                if not possible:
                    return "UNSAT", "passive_path", iteration
                x, dest = possible[0]
                moves[x][dest] &= full ^ diagonal[dest]
        if moves == previous:
            return "ROOT_COMPLETE", "move_fixed_point", iteration
    return "ROOT_COMPLETE", "move_round_limit", iteration


def refute(case, deadline, output=None):
    started = awake()
    root = opening_root(case, "W4")
    if root["status"] == "UNSAT":
        return dict(status="UNSAT", layer="opening", seconds=awake()-started, decisions=0)
    status, reason, rounds = moves_filter(case, root, lambda: awake() >= deadline)
    interim = dict(status=status, layer=reason, rounds=rounds, seconds=awake()-started, decisions=0)
    if status != "ROOT_COMPLETE":
        return interim
    if output:
        write(output, interim | {"status": "CAPPED", "layer": "building_E+P"})
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool = build(solver, case, "W4", root)
        consistent, implied = solver.propagate()
        assert not implied and solver.accum_stats()["decisions"] == 0
        return dict(status="ROOT_COMPLETE" if consistent else "UNSAT", layer="E+P",
                    rounds=rounds, seconds=awake()-started, decisions=0,
                    formula=pool.formula.counts())


if __name__ == "__main__":
    mode, packet, output, start, cap = sys.argv[1:]
    packet, output, start, cap = Path(packet), Path(output), float(start), float(cap)
    if mode == "solve":
        solve("W4", packet, output, start, cap, None, None)
    else:
        assert mode == "refute"
        limit_reads([packet, output, output.with_suffix(output.suffix + ".tmp")])
        write(output, refute(load_case(packet), start + cap, output))
