"""Independent classification and all-size count of saturated lag-11 keys."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from math import factorial, perm
from pathlib import Path
import resource
from time import process_time

from graph import READERS, classify, verify
from quotient import NOTE, OUT, ROOT, load, write


LABEL_PERMUTATIONS = tuple(permutations(range(3)))
RR_ROOTS = ((0, 4), (2, 4))
RN_ROOTS = ((0, 1), (1, 2))


def exchange(value, pair):
    a, b = pair
    return b if value == a else a if value == b else value


def period(rows, active, cut):
    """Period of the completed permutation at the cut state (active, cut)."""
    start = active, cut
    current = rows[active][cut], active
    count = 1
    while current != start:
        letter, previous = current
        current = rows[letter][previous], letter
        count += 1
        assert count <= 9
    return count


def completions(n, partial):
    if len(set(partial.values())) != len(partial):
        return
    missing = sorted(set(range(n)) - set(partial))
    rest = sorted(set(range(n)) - set(partial.values()))
    for order in permutations(rest):
        completed = dict(partial)
        completed.update(zip(missing, order))
        yield tuple(completed[i] for i in range(n))


def rr_templates(root):
    swap_labels = tuple(READERS.index(site) for site in root)
    for first, third in product(LABEL_PERMUTATIONS, repeat=2):
        second = tuple(exchange(value, swap_labels) for value in first)
        for cut in range(3):
            yield (first, second, third), 2, cut


def rn_templates(root):
    active = next(c for c, reader in enumerate(READERS) if reader in root)
    for common, third in product(LABEL_PERMUTATIONS, repeat=2):
        yield (common, common, third), active, common.index(active)


def rr_partials(root, rows, cut, exits, outside):
    first = {b: READERS[label] for b, label in zip(exits, rows[0])}
    first.update({READERS[0]: exits[0], READERS[1]: exits[1]})
    other_reader = next(site for site in root if site != READERS[2])
    base = {b: READERS[label] for b, label in zip(exits, rows[2])}
    base.update({READERS[2]: exits[2], other_reader: base[exits[cut]]})
    for exit_site in outside:
        if exit_site != exits[2]:
            yield first, {**base, exits[cut]: exit_site}


def rn_partials(root, rows, active, cut, exits):
    outside_start = next(site for site in root if site not in READERS)
    first = {b: READERS[label] for b, label in zip(exits, rows[0])}
    first.update({READERS[0]: exits[0], READERS[1]: exits[1]})
    if active == 0:
        first[outside_start], first[exits[cut]] = READERS[active], outside_start
    else:
        first[outside_start] = outside_start
    third = {b: READERS[label] for b, label in zip(exits, rows[2])}
    third[READERS[2]] = exits[2]
    yield first, third


def instantiate(root, n, rows, active, cut):
    outside = [i for i in range(n) if i not in READERS]
    if active != 2:
        outside = [site for site in outside if site not in root]
    for exits in permutations(outside, 3):
        if active == 2:
            choices = rr_partials(root, rows, cut, exits, outside)
        else:
            choices = rn_partials(root, rows, active, cut, exits)
        for first, third in choices:
            for p0, p2 in product(completions(n, first), completions(n, third)):
                p1 = tuple(exchange(site, root) for site in p0)
                yield tuple(tuple(inverse.index(site) for site in range(n)) for inverse in (p0, p1, p2))


def closed_count(n, root, template_count):
    outside = n - 3
    if root in RR_ROOTS and n >= 6:
        return template_count * perm(outside, 3) * (outside - 1) * factorial(n - 5) ** 2
    if root in RN_ROOTS and n >= 7:
        return template_count * perm(outside - 1, 3) * factorial(n - 6) * factorial(n - 4)
    return 0


def run_templates():
    quotient = load(OUT / "QUOTIENT.json")["counts"]
    all_roots = {}
    controls = {}
    for root in RR_ROOTS + RN_ROOTS:
        rr = root in RR_ROOTS
        minimum_n = 6 if rr else 7
        choices = rr_templates(root) if rr else rn_templates(root)
        histogram = Counter()
        accepted = []
        generated = set()
        digest = sha256()
        short_control = None
        for rows, active, cut in choices:
            length = period(rows, active, cut)
            histogram[length] += 1
            if length != 9:
                if short_control is None:
                    key = next(instantiate(root, minimum_n, rows, active, cut))
                    short_control = verify(key, pair_result=classify(key))
                    assert short_control["last_lag"] == length + 2
                continue

            accepted.append({"rows": rows, "active": active, "cut": cut})
            for key in instantiate(root, minimum_n, rows, active, cut):
                assert key not in generated
                generated.add(key)
                assert verify(key, pair_result=classify(key))["last_lag"] == 11
                digest.update(bytes(site for row in key for site in row))

        assert short_control is not None
        controls[str(root)] = short_control
        assert len(accepted) == (18 if rr else 4)
        assert len(generated) == closed_count(minimum_n, root, len(accepted))
        all_roots[str(root)] = {"candidate_cut_period_counts": histogram, "cut_templates": accepted,
                                "minimum_n": minimum_n, "minimum_n_verified": len(generated),
                                "key_stream_sha256": digest.hexdigest()}

    for n_text, orbits in quotient.items():
        for root, values in orbits.items():
            key = tuple(map(int, root.strip("()").split(", ")))
            template_count = len(all_roots.get(root, {}).get("cut_templates", ()))
            assert closed_count(int(n_text), key, template_count) == values["all"].get("11", 0)

    root = RR_ROOTS[0]
    outside = [1, 3, 5]
    accepted = all_roots[str(root)]["cut_templates"][0]
    first, third = next(rr_partials(root, accepted["rows"], accepted["cut"], outside, outside))
    wrong_reader = next(reader for reader in root if reader != READERS[2])
    third[wrong_reader] = third[outside[(accepted["cut"] + 1) % 3]]
    assert not list(completions(6, third))
    return {"counts": all_roots, "short_cycle_controls": controls, "wrong_transfer_rejected": True,
            "quotient_cells_agree": sum(map(len, quotient.values()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run"))
    parser.add_argument("utc", help="UTC time from date -u")
    args = parser.parse_args()
    started = process_time()
    section = NOTE.read_text().split("## Follow-up 2", 1)[1].split("\n## Next\n", 1)[0]
    paths = (Path(__file__), ROOT / "scripts/work/W244/graph.py", OUT / "QUOTIENT.json", OUT / "DIRECT_REPLAY.json")
    protocol = {"section_sha256": sha256(section.encode()).hexdigest(), "cpu_seconds": 90,
                "files": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in paths}}
    freeze = "TEMPLATES_FREEZE.json"
    if args.stage == "freeze":
        write(freeze, {"utc": args.utc, "protocol": protocol})
        return
    assert load(OUT / freeze)["protocol"] == protocol
    resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
    write("TEMPLATES.json", {**run_templates(), "utc_start": args.utc, "cpu_seconds": process_time() - started})


if __name__ == "__main__":
    main()
