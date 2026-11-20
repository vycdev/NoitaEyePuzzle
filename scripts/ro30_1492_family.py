"""Enumerate the frozen family F coordinates on prime and composite decks."""
from math import gcd
from pathlib import Path

from lf1458_family import family as prime_family
from sc1409_replay_io import read, write


def family(n, a):
    coordinates = {}
    repeated = []
    for kind, candidates in (("stride", range(1, n)), ("floor", range(a))):
        for reverse in (False, True):
            indices = range(a - 1, -1, -1) if reverse else range(a)
            for value in candidates:
                name = f"{kind}-{value:02d}" + ("-rev" if reverse else "")
                if kind == "stride" and n // gcd(n, value) < a:
                    repeated.append(name)
                    continue
                sites = [value * x if kind == "stride" else (n * x + value) // a for x in indices]
                readers = tuple((site - sites[0]) % n for site in sites)
                assert len(set(readers)) == a
                coordinates.setdefault(readers, []).append(name)
    rows = [dict(id=aliases[0], aliases=aliases, readers=list(sites), row_zero_legal=n - 1 not in sites)
            for sites, aliases in coordinates.items()]
    return rows, repeated


def freeze(destination):
    old, rejected = family(29, 27)
    history = read(Path("results/layoutfam_1458_20261119/FAMILY.json"))["29"]
    assert old == history == [dict(row, readers=list(row["readers"])) for row in prime_family(29, 27)]
    assert not rejected
    rows, repeated = family(30, 27)
    legal = [row["id"] for row in rows if row["row_zero_legal"]]
    menu = [row["id"] for row in rows if row["row_zero_legal"] and "floor-00" not in row["aliases"]]
    assert len(rows) == 26 and len(legal) == 3 and len(menu) == 2
    write(destination, dict(cards=30, alphabet=27, layouts=rows, unique=len(rows),
                            repeated_reader_descriptors=repeated, legal=legal, non_default=menu,
                            row_zero_rule="Identity move advances one card; normalized reader 0 cannot emit twice. Site 29 must be empty.",
                            non_floor_rule="Exclude the coordinates with the floor-00 alias, as in step 1475.",
                            dev_four_distinct_possible=len(legal) >= 4, predecessor_29_exact=True))


if __name__ == "__main__":
    import sys
    freeze(Path(sys.argv[1]))
