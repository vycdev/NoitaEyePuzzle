"""Compare the recursive practice tree with eager SAT and literal card walks."""

from collections import Counter
from itertools import product
from pathlib import Path
import sys

from cf1583_worker import transfer
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from cu1651_checks import PlainGlucose
from cu1651_worker import support
from cw1655_worker import condition, coordinates, lookahead, partition, prepare
from cw1656_checks import timeout_check
from cw1656_worker import configure_worker, leaf_id, leaf_order, timed_solver
from fm1577_common import awake, read, replay, write
from fm1577_encoding import witness
from fm1577_toys import key_signature, packet
from rs1661_worker import Search
from sc1409_sat import FixedValues, SEED
from we1647_checks import fixtures, literal_candidates
from wf1635_checks import oracle, physical_decode, physical_encode
from wf1635_search import move_width


def eager(case):
    keys = set()
    with CheckedCadical() as solver:
        pool, _ = prepare(solver, case)
        values = ProjectedModel(FixedValues(solver))
        while solver.solve():
            key, _ = witness(pool, values)
            signature = key_signature(key)
            assert signature not in keys
            keys.add(signature)
            pool.formula.add(*(-lit for lit in transfer(pool, key)))
    return keys


def check_case(case, freeze, stop, bridge, forced):
    data = packet(case)
    candidates = literal_candidates(case)
    expected = oracle(case, candidates)
    assert eager(case) == expected
    settings = freeze["split_settings"]
    frequency = Counter(x for body in case.crib for x in body)
    letters = sorted(frequency, key=lambda x: (-frequency[x], x))[:3]
    policy = freeze["recursive"] | dict(depth=2, flags=2, allowances=[0, 0])
    recovered = {}
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool, opening = prepare(solver, case)
        if forced:
            plan = [dict(letter=0, site=0, propagated=[0, 0])]
        else:
            small = settings | dict(flag_count=2)
            plan = lookahead(solver, pool, letters, small)[0] if (
                pool.names is not None and solver.propagate()[0]) else []
        flags, live, _, _, _ = partition(solver, pool, opening, letters, plan)
        order = leaf_order(plan, live)
        search = Search(solver, pool, flags, order, letters, policy, settings["conflict_ladder"])
        values = ProjectedModel(FixedValues(solver))

        def collect(node, cutoff):
            key, _ = witness(pool, values)
            assert replay(data, key, "W5") == len(case.ciphertext)
            assert physical_encode(key["plaintext"], key["q"], key["T"], case.readers) == case.ciphertext
            assert physical_decode(case, key["q"], key["T"]) == key["plaintext"]
            signature = key_signature(key)
            assert signature not in recovered
            recovered[signature] = (node.path, key)
            pool.formula.add(*(-lit for lit in transfer(pool, key)))
            return False

        with timed_solver(solver, bridge) as timer:
            assert search.run(stop, timer, collect, lambda: None) == "UNSAT"
        assert set(recovered) == expected
        if forced:
            assert any(len(path) == 2 for path in search.groups), "Fixture did not reach depth two"
        tree = search.record()

    def assignments(path):
        rows = [(plan, path[0])]
        rows.extend((search.groups[path[:index]]["flags"], path[index])
                    for index in range(1, len(path)))
        return [(x, site, int(bit))
                for split, bits in rows for (x, site), bit in zip(coordinates(split), bits, strict=True)]

    preclosed = {(leaf_id(bits),) for bits in product((0, 1), repeat=len(flags))
                 if bits not in live}
    terminals = preclosed | {path for path, node in search.nodes.items() if node.status != "split"}
    empty, exhausted, dropped_prefixes = 0, 0, 0
    projected = {path: [] for path in terminals}
    for signature, (observed_path, key) in recovered.items():
        matching = [path for path in terminals if all(
            (signature[1][letter][site] != site) == bit for letter, site, bit in assignments(path))]
        assert matching == [observed_path]
        projected[observed_path].append(key)

    def refute(items, keys):
        assert awake() < stop
        with PlainGlucose() as independent:
            pool, _ = prepare(independent, case)
            for key in keys:
                pool.formula.add(*(-lit for lit in transfer(pool, key)))
            assumptions = []
            if pool.names is not None:
                for letter, site, bit in items:
                    lit = support(pool, letter, site)
                    assumptions.append(lit if bit else -lit)
            assert independent.solve(assumptions=assumptions) is False

    for path in sorted(terminals):
        keys = projected[path]
        refute(assignments(path), keys)
        empty += not keys
        exhausted += bool(keys)
    for path, group in search.groups.items():
        prefix = assignments(path)
        for dropped in group["dropped_prefixes"]:
            items = [(x, site, int(bit)) for (x, site), bit in
                     zip(coordinates(group["flags"]), dropped)]
            refute(prefix + items, [])
            dropped_prefixes += 1
    return dict(literal_candidates=len(candidates), keys=len(expected), depth=max(tree["depths"], default=0),
                partitions=len(search.groups), independent_empty_children=empty,
                independent_exhausted_after_models=exhausted, independent_dropped_prefixes=dropped_prefixes)


def run(output, stop, frozen, bridge):
    configure_worker([frozen, bridge, output, output.with_suffix(".json.tmp")])
    freeze = read(frozen)
    timer = timeout_check(bridge)
    results = {}
    with move_width(5):
        for tag, case in fixtures():
            results[tag] = check_case(case, freeze, stop, bridge, False)
        for reader in range(6):
            q = list(range(6))
            rows = [[1, 2, 3, 4, 0, 5]]
            text = [[0]]
            readers = [reader]
            case = LayoutCase(6, 1, dict(enumerate(q)), {},
                              physical_encode(text, q, rows, readers), text, "-", "-", readers)
            results[f"forced-depth-two-reader-{reader}"] = check_case(case, freeze, stop, bridge, True)
    assert sum(row["depth"] == 2 for row in results.values()) >= 6
    assert sum(row["independent_empty_children"] for row in results.values()) > 0
    write(output, dict(status="PASS", timeout=timer, cases=results))


if __name__ == "__main__":
    out, stop, frozen, bridge = sys.argv[1:]
    run(Path(out), float(stop), Path(frozen), Path(bridge))
