"""Source-independent zero doubles for a unit-advance Separator deck."""


def obeys_n(sites, move):
    """Test the reader bank and the destination of the emitted space card."""
    n = len(move)
    occupied = set(sites)
    space_source = (sites[-1] - 1) % n
    return (all((p - 1) % n not in occupied for p in occupied)
            and move.index(space_source) not in occupied)


def add_no_doubles(formula, n, bank, moves, space_site):
    """Use occupancy literals and destination-to-source move literals.

    Omitted bank sites are unoccupied. Omitted arcs are impossible.
    A move literal of None denotes a fixed true arc.
    """
    space_source = (space_site - 1) % n
    for site, occupied in bank.items():
        neighbor = bank.get((site - 1) % n)
        if neighbor is not None:
            formula.add([-occupied, -neighbor])
        row = moves[site]
        if space_source in row:
            arc = row[space_source]
            formula.add([-occupied] if arc is None else [-occupied, -arc])
