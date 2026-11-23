"""Count support sets that pass the stock opening domains, one row at a time."""
from collections import Counter
from itertools import combinations, permutations
from math import prod
import resource

from cl1466_engine import load_case
from fm1577_common import awake, read
from fm1577_encoding import opening_root
from sl1653_checks import fixtures
from sl1653_run import OUT, ROOTS, begin, checkpoint
from wf1641_fullcrop import checked
from wf1635_search import move_width


def has_matching(edges, depth, available):
    if depth == len(edges):
        return True
    options = edges[depth] & available
    while options:
        arc = options & -options
        if has_matching(edges, depth + 1, available ^ arc):
            return True
        options ^= arc
    return False


def support_sets(row_domains):
    n = len(row_domains)
    bits = [1 << site for site in range(n)]
    # Put origin indices in the after-advance coordinate system.
    unrotated = [(mask >> 1) | ((mask & 1) << (n - 1)) for mask in row_domains]
    displaced = [row & ~bits[site] for site, row in enumerate(unrotated)]
    mandatory = tuple(site for site, row in enumerate(unrotated) if not row & bits[site])
    fixed = {site for site, row in enumerate(unrotated) if row == bits[site]}
    optional = [site for site in range(n) if site not in mandatory and site not in fixed]
    mandatory_mask = sum(bits[site] for site in mandatory)
    for size in (0, 2, 3, 4, 5):
        if size < len(mandatory):
            continue
        for extra in combinations(optional, size - len(mandatory)):
            mask = mandatory_mask + sum(bits[site] for site in extra)
            edges = [displaced[site] & mask for site in mandatory + extra]
            if all(edges) and has_matching(sorted(edges, key=int.bit_count), 0, mask):
                yield mask


def literal_check():
    checked_rows = 0
    for _, case, _, _, _ in fixtures():
        n = case.n
        domains = opening_root(case, "W5")["root_domains"]
        for letter in range(case.a):
            row_domains = domains[letter * n:(letter + 1) * n]
            expected = set()
            for row in permutations(range(n)):
                moved = [site for site, old in enumerate(row) if site != old]
                if len(moved) <= 5 and all(mask & (1 << ((old + 1) % n))
                                           for mask, old in zip(row_domains, row, strict=True)):
                    expected.add(sum(1 << site for site in moved))
            assert set(support_sets(row_domains)) == expected
            checked_rows += 1
    return checked_rows


def main():
    start_cpu = resource.getrusage(resource.RUSAGE_SELF)
    assert begin("LOCAL_SPACE") == "STARTED"
    start = awake()
    stage = read(OUT / "STAGE3.json")["roots"]
    selected = read(OUT / "STAGE4.json")["eligible_for_proposal"]
    assert len(selected) >= 2 and set(selected) <= set(ROOTS)
    results = {}
    for root in selected:
        run = stage[root]["smallest_solved"]
        case = load_case(checked(run["packet"]))
        clues = dict(read(checked(run["hints"]))["supports"])
        n = case.n
        domains = opening_root(case, "W5")["root_domains"]
        counts = []
        for letter in run["letters"]:
            masks = set(support_sets(domains[letter * n:(letter + 1) * n]))
            assert sum(1 << site for site in clues[letter]) in masks
            counts.append(dict(letter=letter, count=len(masks), by_size=dict(Counter(
                mask.bit_count() for mask in masks))))
        results[root] = dict(letters=counts, product_upper_bound=prod(row["count"] for row in counts))
    with move_width(5):
        verified = literal_check()
    usage = resource.getrusage(resource.RUSAGE_SELF)
    checkpoint("LOCAL_SPACE", status="MEASURED", literal_check_rows=verified, roots=results,
               seconds=round(awake()-start, 3), cpu_seconds=round(
                   usage.ru_utime + usage.ru_stime - start_cpu.ru_utime - start_cpu.ru_stime, 3))


if __name__ == "__main__":
    main()
