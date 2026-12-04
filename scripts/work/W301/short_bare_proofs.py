"""Independently check the two one-split intermediate bare exclusions."""
from itertools import combinations
import time

from decision_runner import BULK, eye, literal_legal, save, utc
from intermediate import intermediate


def literal_star(bodies, groups, labels, pivot, minimum):
    outside = sorted(set(labels) - {pivot})
    count = 0

    def legal(rest):
        nonlocal count
        bag = tuple(sorted((pivot, *rest)))
        count += 1
        return literal_legal(bodies, groups, bag, 2)

    # Every size>=3 legal bag projects onto its first two nonpivot glyphs.
    layer = [pair for pair in combinations(outside, 2) if legal(pair)]
    admitted = []
    for size in range(3, 6):
        if size >= minimum:
            admitted.extend(tuple(sorted((pivot, *other))) for other in layer)
        if size < 5:
            layer = [(*other, x) for other in layer for x in outside
                     if x > other[-1] and legal((*other, x))]
    return sorted(admitted), count


def run():
    start = time.process_time()
    routes = eye()
    both = {}
    for arm, groups in intermediate():
        if arm == "merge13":
            continue
        tape = (BULK / f"{arm}_bare17.proof").read_bytes()
        first, *children = tape
        assert first < 83 and all(a < 83 for a in children)
        checked = {}
        for route, bodies in routes.items():
            assert time.process_time() - start < 30
            root, tests = literal_star(bodies, groups, range(83), first, 3)
            assert len(root) == len(children)
            branch = []
            for slot, next_pivot in zip(root, children, strict=True):
                left = set(range(83)) - set(slot)
                smallest = len(left) - 15 * 5
                assert next_pivot in left and smallest >= 3
                alternatives, child_tests = literal_star(bodies, groups, left, next_pivot,
                                                          smallest)
                assert not alternatives
                branch.append({"root_bag": slot, "remaining_pivot": next_pivot,
                               "minimum_bag_size": smallest, "tests": child_tests})
            checked[route] = {"root_pivot": first, "root_tests": tests, "branches": branch}
        assert checked["physical"] == checked["csv"]
        both[arm] = checked
    save("intermediate_bare_prefix", {"utc": utc(), "proofs": both,
                                     "cpu_seconds": time.process_time() - start})
    print(both, time.process_time() - start, flush=True)


if __name__ == "__main__":
    run()
