"""Exact reader-domain propagation and key projection for FREELEAN29."""
from fm1577_encoding import assumptions
from wl1585_coordinates import conjugate, reposition


def key_literals(pool, key):
    return assumptions(pool, key["q"], key["T"]) + [
        row[site] for row, site in zip(pool.reader, key["readers"], strict=True)
    ]


def block_readers(pool, readers):
    pool.formula.add(*(-row[site] for row, site in zip(pool.reader, readers, strict=True)))


def rotate_key(key, shift):
    n = len(key["q"])
    mapping = [(site+shift) % n for site in range(n)]
    return key | {"readers": [mapping[site] for site in key["readers"]],
                  "q": reposition(key["q"], mapping),
                  "T": [conjugate(row, mapping) for row in key["T"]]}


def prune_readers(solver, pool):
    """Delete a literal only when assuming it gives a unit conflict."""
    domains = [list(range(pool.n)) for _ in pool.reader]
    rounds = []
    before = solver.accum_stats()
    while True:
        deleted = []
        probes = 0
        for letter, sites in enumerate(domains):
            for site in sites:
                probes += 1
                consistent, _ = solver.propagate(assumptions=[pool.reader[letter][site]])
                if not consistent:
                    deleted.append((letter, site))
        rounds.append(dict(probes=probes, deleted=deleted))
        for letter, site in deleted:
            pool.formula.add(-pool.reader[letter][site])
            domains[letter].remove(site)
        consistent, _ = solver.propagate()
        if not consistent or not deleted:
            break
    after = solver.accum_stats()
    assert after["decisions"] == before["decisions"], (before, after)
    return dict(consistent=consistent, domains=domains, rounds=rounds,
                decisions=after["decisions"]-before["decisions"])
