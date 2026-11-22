"""Probe or solve a synthetic practice packet in a single timed process."""
from heapq import heappop, heappush
from itertools import count
from pathlib import Path
import sys
from time import process_time

from cl1466_engine import load_case
from fs1576_cubes import (
    Cube, RowAtoms, assumptions, encode, exclude, frequency_order, model_masks,
    moves_from_masks, pin_row, root_masks, split, type_parts,
)
from fs1576_formula import build, checked_key, new_solver
from fs1576_runtime import ROOT, WORK, awake
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import FALSE


class Search:
    def __init__(self, solver, model, output, cpu, deadline):
        self.solver = solver
        self.model = model
        self.output = output
        self.limit = cpu
        self.deadline = deadline
        self.initial = model.formula.counts()
        self.build_cpu = process_time()
        self.started = awake()
        self.last_save = 0
        self.rows, self.probes, self.certificates = [], [], []
        self.status = "SEARCHING"

    def live(self, local_cpu):
        return process_time() < min(self.limit, local_cpu) and awake() < self.deadline

    def solve(self, given, local_cpu):
        while self.live(local_cpu):
            self.solver.conf_budget(240)
            self.solver.dec_budget(max(12_000, 2 * self.model.formula.variables))
            result = self.solver.solve_limited(assumptions=given)
            if process_time() > min(self.limit, local_cpu) or awake() >= self.deadline:
                return "CAPPED"
            if result is not None:
                return "SAT" if result else "UNSAT"
            if awake() - self.last_save >= 4:
                self.save()
        return "CAPPED"

    def witness(self, letter=None, cube=None):
        found_cpu = process_time()
        found_awake = awake()
        key = checked_key(self.model, self.solver)
        if cube is not None:
            assert cube.contains(encode(key["T"][letter]))
        for row in self.rows:
            if row.get("fixed") is not None:
                assert encode(key["T"][row["letter"]]).hex() == row["fixed"]
        self.certificates.append(dict(key=key, sha256=text_hash(key["plaintext"]),
                                      found_cpu=found_cpu, found_clock=found_awake,
                                      letter=letter, cube=cube.receipt() if cube is not None else None))

    def save(self):
        self.last_save = awake()
        write(self.output, dict(status=self.status, initial_cnf=self.initial,
                                final_cnf=self.model.formula.counts(), topology=dict(self.model.topology),
                                build_cpu=self.build_cpu, cpu=process_time(), clock=self.last_save,
                                root_present=self.model.names is not None,
                                rows=self.rows, probes=self.probes, certificates=self.certificates,
                                stats=self.solver.accum_stats()))


def read_cube(spec):
    row = spec["row"]
    return Cube(spec["moved_count"], tuple(spec["prefix"]), bytes.fromhex(row) if row is not None else None)


def pilot(search, plan):
    model, letter = search.model, plan["letter"]
    atoms = RowAtoms(model, letter, types=model.n == 43)
    for spec in plan["probes"]:
        cube = read_cube(spec["cube"])
        given = assumptions(atoms.literals(cube))
        if spec["root_count"] is None or spec["root_count"] > 0:
            assert FALSE not in given
        start = process_time()
        started = awake()
        status = search.solve(given, start + plan["seconds"])
        cpu = process_time() - start
        if status == "SAT":
            search.witness(letter, cube)
        search.probes.append(dict(spec, status=status, cpu=cpu, awake=awake() - started,
                                  assumptions=len(given), end_cpu=process_time()))
        search.save()
    search.status = "COMPLETE"


def baseline(search):
    if not search.solver.propagate()[0]:
        search.status = "UNSAT"
        return
    result = search.solve([], search.limit)
    if result == "SAT":
        search.witness()
    search.status = result


def chart(case, root, model, limit):
    letters, counts = frequency_order(case)
    rows = []
    for letter in letters:
        if letter in case.moves:
            continue
        bank = moves_from_masks(root_masks(case, root, letter))
        assert bank and all(a == b for a, b in zip(root_masks(case, root, letter),
                                                  model_masks(model.moves[letter]), strict=True))
        if len(bank) == 1:
            continue
        rows.append((letter, counts[letter], bank))
        if len(rows) == limit:
            break
    return rows


def decode_letter(search, stats, bank, atoms, upper_cpu, settings):
    """Process the active partition, leaving every capped leaf in the domain."""
    serial = count()
    order = settings["ordering"]
    agenda = []

    def enqueue(part):
        cube = part.cube
        depth = len(cube.prefix) + int(cube.row is not None)
        priority = (depth, -part.size) if order == "breadth" else (-part.size, depth)
        heappush(agenda, (priority, next(serial), part))

    # Always probe the three types first, in identity/triangle/double-swap order.
    for part in type_parts(bank):
        heappush(agenda, ((-1, part.cube.kind), next(serial), part))
    deferred = []
    formula = search.model.formula
    while agenda and stats["surviving"] > 1 and search.live(upper_cpu):
        _, _, part = heappop(agenda)
        cube = part.cube
        given = assumptions(atoms.literals(cube))
        assert FALSE not in given
        start = process_time()
        used_cap = min(settings["probe_cpu"], upper_cpu - start, search.limit - start)
        result = search.solve(given, start + used_cap)
        row = dict(letter=stats["letter"], cube=cube.receipt(), count=part.size, status=result,
                   probe_cap=used_cap, cpu=process_time()-start)
        search.probes.append(row)
        if result == "UNSAT":
            exclude(formula, given)
            stats["surviving"] -= part.size
            stats["discarded"] += 1
        elif result == "CAPPED":
            can_split = (len(cube.prefix) < settings["prefix_depth"]
                         or len(cube.prefix) == cube.kind <= settings["prefix_depth"])
            if part.size > 1 and can_split:
                # At complete support depth this resolves the remaining orientations/pairings.
                for child in split(bank, part):
                    enqueue(child)
            else:
                deferred.append(part)
        else:
            search.witness(stats["letter"], cube)
        stats["cpu"] = process_time() - stats["cpu_started"]
        stats["probed"] += 1
        search.save()
        if result == "SAT":
            return "SAT"
    active = [part for _, _, part in agenda] + deferred
    assert stats["surviving"] == sum(part.size for part in active)
    if stats["surviving"] == 0:
        return "UNSAT"
    if stats["surviving"] == 1:
        part, = active
        code = bank[part.start]
        pin_row(formula, atoms, code)
        stats["fixed"] = code.hex()
        search.save()
        started = process_time()
        result = search.solve([], started + 300)
        stats["full_solve"] = dict(status=result, cpu=process_time() - started)
        if result == "SAT":
            search.witness()
        return result
    return "CAPPED"


def decoder(search, case, root, settings):
    if not search.solver.propagate()[0]:
        search.status = "UNSAT"
        return
    weights = settings["letter_weights"]
    chosen = chart(case, root, search.model, len(weights))
    atoms = {letter: RowAtoms(search.model, letter) for letter, _, _ in chosen}
    search.rows = [dict(letter=letter, frequency=freq, start=len(bank), surviving=len(bank),
                        discarded=0, fixed=None, cpu=0, probed=0, full_solve=None)
                   for letter, freq, bank in chosen]
    search.save()
    search.status = "CAPPED"
    for i, (stats, (letter, _, bank)) in enumerate(zip(search.rows, chosen, strict=True)):
        if not search.live(search.limit):
            break
        start = process_time()
        stats["cpu_started"] = start
        quota = (search.limit - start) * weights[i] / sum(weights[i:len(chosen)])
        status = decode_letter(search, stats, bank, atoms[letter], start + quota, settings)
        stats["cpu"] = process_time() - start
        search.save()
        if status in ("SAT", "UNSAT"):
            search.status = status
            break


def guard_files(allowed):
    """Permit only exported generated files and forbid repository answer areas."""
    allowed = {Path(p).resolve() for p in allowed}
    allowed.add((WORK / "frozen/ck1571_transport.py").resolve())
    allowed.add((WORK / "frozen/dt1568_paths.py").resolve())

    def guard(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes, Path)):
            return
        path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
        if path in allowed:
            return
        if (path.is_relative_to(ROOT / "generated") or path.is_relative_to(ROOT / "scratch")
                or "answers" in path.parts or "truth" in path.parts):
            raise PermissionError(f"Unexported practice file: {path}")

    sys.addaudithook(guard)


def main(mode, packet, root_path, output, cpu, wall, plan):
    allowed = [packet, root_path, output, output + ".tmp"]
    if plan != "-":
        allowed.append(plan)
    guard_files(allowed)
    case, root = load_case(packet), read(root_path)
    assert not case.names and case.moves == {0: list(range(case.n))}
    assert len(case.crib) == 9 and sum(map(len, case.crib)) == 1027
    compact = case.n > 64
    with new_solver(compact) as solver:
        model = build(solver, case, root, compact)
        search = Search(solver, model, output, int(cpu), float(wall))
        search.save()
        if model.names is None:
            search.status = "UNSAT_ROOT"
        elif mode == "pilot":
            pilot(search, read(plan))
        elif mode == "baseline":
            baseline(search)
        else:
            assert mode == "decoder"
            decoder(search, case, root, read(plan))
        search.save()


if __name__ == "__main__":
    main(*sys.argv[1:])
