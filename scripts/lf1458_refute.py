"""Exact root refutation for a clamped synthetic L1249 reader layout."""
import sys
from dataclasses import dataclass
from itertools import takewhile
from pathlib import Path

from lb1394_common import PREFIXES, parse_packet
from lf1458_build import PROP
from lf1458_common import ANSWERS, ASSETS, PACKETS, PYTHON, awake, guard, load, write
from sc1409_replay_io import Case

PROP_CAP = 12
CLAUSE_CAP = 35
FRACTIONS = ("7/16", "3/8", "1/4", "1/8", "0")


@dataclass
class ClampedCase(Case):
    sites: tuple

    @property
    def readers(self):
        return self.sites


def pack_case(label, fraction):
    packet = parse_packet(PACKETS / f"{label}.txt")
    cipher, crib = packet["ciphertext"], packet["crib"]
    if fraction == "0":
        # Keep only anonymously shared ciphertext prefixes and the first
        # reset emission. In a deterministic deck, a shared ciphertext path
        # from the same reset follows one common sequence of hidden letters.
        sizes = []
        for i, text in enumerate(cipher):
            shared = [sum(1 for _ in takewhile(lambda pair: pair[0] == pair[1],
                                              zip(text, other)))
                      for j, other in enumerate(cipher) if i != j]
            sizes.append(max(1, *shared))
        crib = [[None]*size for size in sizes]
    else:
        numerator, denominator = map(int, fraction.split("/"))
        sizes = PREFIXES if fraction == FRACTIONS[0] else [
            round(len(row)*numerator/denominator) for row in cipher]
        crib = [list(row[:size]) for size, row in zip(sizes, crib, strict=True)]
        assert all(x >= 0 for row in crib for x in row)
    ct = [list(row[:size]) for size, row in zip(sizes, cipher, strict=True)]
    lm = ASSETS / f"lm_{packet['language']}.bin"
    score = ASSETS / f"S_{packet['language']}.bin"
    return Case(29, 27, {}, {0: list(range(29))}, ct, crib, str(lm), str(score))


def graph(case, readers):
    ids = {(): 0}
    edges, observations = [], []
    for known, cipher in zip(case.crib, case.ciphertext, strict=True):
        size = next((t for t, x in enumerate(known) if x is None), len(known))
        prefix = ()
        for t, x in enumerate(known[:size]):
            observations.append((ids[prefix], readers[x], cipher[t]))
            if t+1 == size:
                break
            extended = (*prefix, x)
            if extended not in ids:
                ids[extended] = len(ids)
                edges.append((ids[prefix], ids[extended], x))
            prefix = extended
    return len(ids), edges, observations


def format_rows(rows):
    return "".join(" ".join(map(str, row))+"\n" for row in rows)


def prop_packet(case, path):
    n, a = case.n, case.a
    q = [case.names.get(site, -1) for site in range(n)]
    turns = [case.moves.get(x, [-1]*n) for x in range(a)]
    states, edges, obs = graph(case, range(a))
    path.write_text(format_rows([(n, a, 4, PROP_CAP-1, 0, 1458, 0), q, *turns,
                                 (states, len(edges), len(obs)), *edges, *obs]))


def clause_child(case, masks, output, exact_toy=False):
    import rs1455_solve as clamped
    from pysat.solvers import Cadical300

    root = load(masks)
    engine = clamped.engine
    encoding, options, knobs, _, policy = clamped.dispatch("readers_clamped", case, root)
    with Cadical300() as solver:
        solver.configure({"seed": engine.SEED, **knobs})
        formula = engine.MeteredFormula(solver)
        model = encoding(formula, case, root, *options)
        for path in model.paths:
            model.extend(path, len(path)-1)
        solver.set_phases(formula.phases)
        consistent, implied = solver.propagate()
        assert not implied and not solver.accum_stats()["decisions"]
        exact = solver.solve() if exact_toy else None
        write(output, dict(status="ROOT_COMPLETE" if consistent else "UNSAT",
                           counts=formula.counts(), policy=policy, exact_sat=exact,
                           toy_check=exact_toy))


def retain(status):
    return status != "UNSAT"


def finish(child, output):
    if child["watchdog"] == "AWAKE_TIMEOUT":
        return dict(status="CAPPED")
    if child["returncode"] or child["watchdog"]:
        raise RuntimeError(f"Refuter error: {child}; see adjacent log")
    result = load(output)
    assert result["status"] in {"UNSAT", "ROOT_COMPLETE", "CAPPED"}
    return result


def one_layout(case, packet, layout, directory, exact_toy=False):
    started = awake()
    row = dict(id=layout["id"])
    if not layout["row_zero_legal"]:
        return dict(row, status="UNSAT", layer="identity", seconds=awake()-started)

    directory.mkdir(exist_ok=True, parents=True)
    readers = directory / "readers.txt"
    readers.write_text(format_rows([layout["readers"]]))
    result = directory / "prop.json"
    child = guard.child([PROP, packet, result, "--rd-free", "--rv-prop", "--rv-root-only",
                         "--reader-layout", readers], directory / "prop", PROP_CAP)
    root = finish(child, result)
    row["prop"] = dict(status=root["status"], timing=child,
                       operations=root.get("operations"))
    if root["status"] != "ROOT_COMPLETE":
        return dict(row, status=root["status"], layer="PROP", depth=1, seconds=awake()-started)

    # Keep only the direct implied domains and the registered prefix input.
    # In particular the hidden tail and every answer stay outside this child.
    constrained = directory / "case.json"
    write(constrained, dict(vars(case), sites=layout["readers"]))
    sat = directory / "clause.json"
    argv = [PYTHON, "-B", Path(__file__), "clause", constrained, result, sat]
    if exact_toy:
        argv.append("toy-exhaustive")
    child = guard.child(argv, directory / "clause", CLAUSE_CAP)
    clause = finish(child, sat)
    row["clause"] = dict(**clause, timing=child)
    return dict(row, status=clause["status"], layer="clauses", depth=2, seconds=awake()-started)


def scan(label, fraction, directory, layouts):
    started = awake()
    directory.mkdir(parents=True, exist_ok=True)
    case = pack_case(label, fraction)
    packet = directory / "prefix.txt"
    prop_packet(case, packet)
    results = [one_layout(case, packet, layout, directory / layout["id"]) for layout in layouts]
    retained = sorted((r for r in results if retain(r["status"])), key=lambda r: -r["depth"])
    survivors = [row["id"] for row in retained]
    truth = ANSWERS / f"{label}.json"
    actual = tuple(load(truth).get("readers", tuple(29*x//27 for x in range(27)))) if truth.exists() else None
    true_id = next((r["id"] for r in layouts if tuple(r["readers"]) == actual), None)
    if true_id and true_id not in survivors:
        raise AssertionError(f"Soundness failure: {label}, {fraction}, {true_id}")
    return dict(case=label, fraction=fraction,
                known=sum(x is not None for row in case.crib for x in row),
                input_positions=sum(map(len, case.ciphertext)), true_layout=true_id,
                true_rank=survivors.index(true_id)+1 if true_id else None, survivors=survivors,
                seconds=awake()-started, rows=results)


if __name__ == "__main__":
    verb, a, b, c, *extra = sys.argv[1:]
    assert verb == "clause"
    # JSON object keys are strings on disk. Case stores integer coordinates.
    path = Path(a)
    data = load(path)
    data.update(names={int(k): v for k, v in data["names"].items()},
                moves={int(k): v for k, v in data["moves"].items()})
    # Build in memory to keep the pinned input intact.
    case = ClampedCase(**data)
    clause_child(case, Path(b), Path(c), bool(extra))
