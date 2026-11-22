"""Step 1580 move-domain propagation with an explicit domain export."""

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
            return "CAPPED", "time", iteration, moves
        previous = [row[:] for row in moves]
        for row in moves:
            if 0 in row:
                return "UNSAT", "empty_move_destination", iteration, moves
            singleton = [mask for mask in row if mask.bit_count() == 1]
            if len(singleton) != len(set(singleton)):
                return "UNSAT", "duplicate_move_source", iteration, moves
            used = sum(singleton)
            for dest, mask in enumerate(row):
                if mask.bit_count() > 1:
                    row[dest] &= full ^ used
            if 0 in row:
                return "UNSAT", "empty_move_destination", iteration, moves
            sources = [0] * n
            for dest, mask in enumerate(row):
                while mask:
                    bit = mask & -mask
                    sources[bit.bit_length()-1] |= 1 << dest
                    mask ^= bit
            if 0 in sources:
                return "UNSAT", "empty_move_source", iteration, moves
            for source, options in enumerate(sources):
                if options.bit_count() == 1:
                    row[options.bit_length()-1] &= 1 << source
            displaced = [d for d, mask in enumerate(row) if not mask & diagonal[d]]
            if len(displaced) > width:
                return "UNSAT", "width", iteration, moves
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
                return "UNSAT", "two_step", iteration, moves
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
                    return "UNSAT", "passive_path", iteration, moves
                x, dest = possible[0]
                moves[x][dest] &= full ^ diagonal[dest]
        if moves == previous:
            return "ROOT_COMPLETE", "move_fixed_point", iteration, moves
    return "ROOT_COMPLETE", "move_round_limit", iteration, moves

