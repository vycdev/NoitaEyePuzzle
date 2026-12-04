"""Shared-chart intact-reset model and physical certificate replay."""

from dataclasses import dataclass
import gzip
import hashlib
import itertools
from pathlib import Path
import shutil
import sys
import tempfile
from time import perf_counter, process_time

import pysolvers
from pysat.solvers import Glucose42

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W236"
GENERATED = ROOT / "generated/work_W236"
sys.path.insert(0, str(ROOT / "scripts/work/W203"))
from exceptions import at_most
from phase import ANCHOR
from replay import physical_eyes, read
from rup_replay import check as check_rup
from screen import NAMES, w049, write_json
from shadow import body_tapes, exact_signed

tempfile.tempdir = str(GENERATED)
TRIM = 24
PHASES = (0, 1, 2)


@dataclass
class Panel:
    phase: int
    gate: int | None
    tape: list
    cuts: tuple


@dataclass
class Formula:
    clauses: list
    size: int
    glyphs: dict
    panels: list
    classes: int
    anchor: int

    def witness(self, model):
        selected = set(v for v in model if v > 0)
        chart = {}
        for label, bits in self.glyphs.items():
            colors = [c for c, bit in enumerate(bits) if bit in selected]
            if self.classes == 3 and len(colors) != 1:
                raise ValueError("model did not give each glyph exactly one class")
            chart[label] = colors[0] if colors else -1
        phases, cuts = [], []
        for options in self.panels:
            panel, = (p for p in options if p.gate is None or p.gate in selected)
            positions = [i for i, bit in enumerate(panel.cuts, 1) if bit in selected]
            if len(positions) > 1:
                raise ValueError("model contains multiple cuts")
            phases.append(panel.phase)
            cuts.append(positions[0] if positions else None)
        return {"chart": sorted(chart.items()), "phases": phases, "cuts": cuts}

    def assumptions(self, chart, phases=None, cuts=None):
        bits = [bit if chart[label] == c else -bit
                for label, variables in self.glyphs.items() for c, bit in enumerate(variables)]
        if phases is not None:
            for index, (phase, options) in enumerate(zip(phases, self.panels, strict=True)):
                panel, = (p for p in options if p.phase == phase)
                if panel.gate is not None:
                    bits.append(panel.gate)
                if cuts is not None:
                    bits.extend(bit if i == cuts[index] else -bit
                                for i, bit in enumerate(panel.cuts, 1))
        return bits


def assemble(tapes_by_panel, labels, classes=1, anchor=ANCHOR, min_side=1):
    """One tape per admitted phase per panel, in natural order."""
    top = 0

    def allocate(count):
        nonlocal top
        start = top + 1
        top += count
        return tuple(range(start, top + 1))

    glyphs = {glyph: allocate(classes) for glyph in labels}
    clauses = [(glyphs[anchor][0],)]
    if classes == 3:
        for bits in glyphs.values():
            clauses.extend(exact_signed(bits, 1))
        for c in range(classes):
            clauses.append(tuple(bits[c] for bits in glyphs.values()))

    panels = []
    for options in tapes_by_panel:
        gates = allocate(len(options)) if len(options) > 1 else (None,)
        if len(gates) > 1:
            clauses.extend(exact_signed(gates, 1))
        panel = []
        for (phase, tape), gate in zip(options, gates, strict=True):
            guards = () if gate is None else (-gate,)
            count = len(tape)
            cuts = allocate(max(count - 1, 0))
            illegal_cuts = [r for i, r in enumerate(cuts, start=1)
                            if min(i, count - i) < min_side]
            clauses.extend(guards + (-r,) for r in illegal_cuts)
            budget, top = at_most(cuts, 1, top)
            clauses.extend(budget)
            incoming = [allocate(classes) for _ in tape]
            outgoing = [allocate(classes) for _ in tape]
            for i, triple in enumerate(tape):
                if classes == 3:
                    for side in (incoming[i], outgoing[i]):
                        clauses.extend(guards + rule for rule in exact_signed(side, 1))
                for c in range(classes):
                    members = tuple(glyphs[g][c] for g in triple)
                    terms = members + (outgoing[i][c], -incoming[i][c])
                    clauses.extend(guards + rule for rule in exact_signed(terms, 2))
                    if i:
                        join = guards + (cuts[i - 1],)
                        left, right = outgoing[i - 1][c], incoming[i][c]
                        clauses.extend((join + (-left, right), join + (left, -right)))
                        paired = tuple(glyphs[g][c] for g in tape[i - 1]) + members
                        terms = paired + (outgoing[i][c], -incoming[i - 1][c])
                        clauses.extend(join + rule for rule in exact_signed(terms, 3))
            panel.append(Panel(phase, gate, tape, cuts))
        panels.append(panel)
    return Formula(list(dict.fromkeys(clauses)), top, glyphs, panels, classes, anchor)


def make_tapes(bodies, choices, trim=TRIM):
    return [tuple((phase, body_tapes([body], phase, trim)[0]) for phase in options)
            for body, options in zip(bodies, choices, strict=True)]


def band(tape, members):
    """Prefix range including both endpoints, with no chosen entering state."""
    level = low = high = 0
    for triple in tape:
        level += sum(g in members for g in triple) - 1
        low = min(low, level)
        high = max(high, level)
    return low, high, level


def class_events(tape, chart):
    return [tuple(sum(chart[g] == c for g in triple) for c in PHASES) for triple in tape]


def literal_segment(events):
    missing = None
    links = 0
    for counts in events:
        if counts == (1, 1, 1):
            continue
        if sorted(counts) != [0, 1, 2]:
            return False, links
        doubled = counts.index(2)
        if missing is not None:
            if doubled != missing:
                return False, links
            links += 1
        missing = counts.index(0)
    return True, links


def split_at(items, cut):
    return (items,) if cut is None else (items[:cut], items[cut:])


def replay_witness(tapes_by_panel, witness, classes, labels, anchor=ANCHOR, min_side=1):
    chart = dict(witness["chart"])
    if set(chart) != set(labels) or chart[anchor] != 0:
        raise ValueError("witness did not cover inventory or anchor")
    if classes == 3 and set(chart.values()) != set(PHASES):
        raise ValueError("witness requires three nonempty classes")
    if classes == 1 and not set(chart.values()) <= {0, -1}:
        raise ValueError("projection witness has invalid membership")
    members = {g for g, color in chart.items() if color == 0}
    summary = []
    for options, phase, cut in zip(tapes_by_panel, witness["phases"], witness["cuts"], strict=True):
        tape = dict(options)[phase]
        if cut is not None and not min_side <= cut <= len(tape) - min_side:
            raise ValueError("cut is not an allowed interior boundary")
        row = {"phase": phase, "cut": cut, "triplets": len(tape)}
        if classes == 1:
            bands = [band(segment, members) for segment in split_at(tape, cut)]
            if any(high - low > 1 for low, high, _ in bands):
                raise ValueError("witness failed a direct prefix band")
            row["bands_low_high_final"] = bands
        else:
            events = class_events(tape, chart)
            checks = [literal_segment(segment) for segment in split_at(events, cut)]
            if not all(legal for legal, _ in checks):
                raise ValueError("witness failed the literal three-class recurrence")
            row["links_per_segment"] = [links for _, links in checks]
            row["imperfect_triplets"] = sum(event != (1, 1, 1) for event in events)
            row["cross_cut_state_change_required"] = not literal_segment(events)[0]
        summary.append(row)
    return summary


def physical_tapes(choices, trim=TRIM):
    """Reconstruct triplets from W203's orientation reader and original indices."""
    bodies, physical = physical_eyes()
    grouped = []
    for panel, options in zip(physical, choices, strict=True):
        choices_for_panel = []
        for phase in options:
            remaining = panel[1 + trim + phase:]
            tape = []
            for cells in itertools.batched(remaining, 3):
                if len(cells) != 3:
                    break
                expected = 1 + trim + phase + 3 * len(tape)
                if [row["raw_index"] for row in cells] != list(range(expected, expected + 3)):
                    raise ValueError("non-contiguous triplet in physical replay")
                tape.append([row["value"] for row in cells])
            choices_for_panel.append((phase, tape))
        grouped.append(tuple(choices_for_panel))
    return bodies, grouped, physical


def cut_origin(physical, phase, cut, trim=TRIM):
    if cut is None:
        return None
    index = 1 + trim + phase + 3 * cut
    return {"last_before": physical[index - 1], "first_after": physical[index]}


def digest_formula(formula):
    digest = hashlib.sha256()
    for clause in formula.clauses:
        digest.update((" ".join(map(str, clause)) + " 0\n").encode())
    return digest.hexdigest()


def solve(solver, seconds, assumptions=()):
    deadline = process_time() + seconds
    assumptions = list(assumptions)
    while process_time() < deadline:
        solver.conf_budget(8192)
        solver.prop_budget(500_000)
        result = solver.solve_limited(assumptions=assumptions)
        if result is not None:
            return result
    return None


def store_proof(solver, name):
    """Stream ASCII RUP from PySAT without loading its proof into a Python list."""
    path = GENERATED / f"{name}.rup.gz"
    pysolvers.flushpr(solver.prfp)
    solver.prfile.seek(0)
    with path.open("wb") as file, gzip.GzipFile(fileobj=file, mode="wb",
                                                filename="", compresslevel=3, mtime=0) as stream:
        shutil.copyfileobj(solver.prfile, stream, length=1024 * 1024)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return path, {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
                  "sha256": digest}


def certify(name, formula, independent_tapes, physical, solve_cap, replay_cap,
            min_side=1, trim=TRIM, builder=assemble):
    started = process_time()
    formula_sha = digest_formula(formula)
    row = {"name": name, "variables": formula.size, "clauses": len(formula.clauses),
           "formula_sha256": formula_sha, "solve_cap": solve_cap, "replay_cap": replay_cap,
           "classes": formula.classes, "min_side": min_side, "trim": trim,
           "phase_choices": [[p.phase for p in options] for options in formula.panels]}
    with Glucose42(bootstrap_with=formula.clauses, with_proof=True) as solver:
        cpu, wall = process_time(), perf_counter()
        verdict = solve(solver, solve_cap)
        row.update(solve_cpu=process_time() - cpu, solve_wall=perf_counter() - wall,
                   stats=solver.accum_stats())
        if verdict is True:
            witness = formula.witness(solver.get_model())
            bands = replay_witness(independent_tapes, witness, formula.classes, formula.glyphs,
                                   formula.anchor, min_side)
            for panel, trace in zip(physical, bands, strict=True):
                trace["physical_cut"] = cut_origin(panel, trace["phase"], trace["cut"], trim)
            row.update(status="SAT", witness=witness, physical_replay=bands)
        elif verdict is False:
            path, receipt = store_proof(solver, name)
            row["certificate"] = receipt
        else:
            row["status"] = "UNKNOWN"
    if verdict is False:
        replay_formula = builder(independent_tapes, formula.glyphs, formula.classes,
                                 formula.anchor, min_side)
        if digest_formula(replay_formula) != formula_sha or replay_formula.size != formula.size:
            raise ValueError("physical replay did not reproduce proof formula")
        proof = check_rup(replay_formula.clauses, replay_formula.size, path, replay_cap)
        row.update(status=proof["status"], rup=proof)
    row["total_cpu"] = process_time() - started
    return row
