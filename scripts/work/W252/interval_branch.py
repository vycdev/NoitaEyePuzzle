"""One-reset membership feasibility with E1 fixed to phase zero."""

from collections import Counter
from dataclasses import dataclass
import itertools
from pathlib import Path
import sys
import tempfile
from time import process_time

from pysat.solvers import Glucose42

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W252"
GENERATED = ROOT / "generated/work_W252"
sys.path.insert(0, str(ROOT / "scripts/work/W236"))

import model as prior
from interval import scan

NAMES = prior.NAMES
ANCHOR = 64
LABELS = tuple(range(83))
PHASES = (0, 1, 2)
BRANCH = [(0,), *([PHASES] * 8)]


def short_supports(triples, variables, sign):
    """Enumerate all inclusion-minimal signed supports of the window bound."""
    counts = Counter(variables[g] for triple in triples for g in triple)
    width = len(triples)
    threshold = width + 2 if sign == 1 else 2 * width + 2
    atoms = sorted(counts, key=lambda v: (-counts[v], v))
    for size in range(1, min(threshold, len(atoms)) + 1):
        for support in itertools.combinations(atoms, size):
            mass = sum(counts[v] for v in support)
            if mass >= threshold > mass - counts[support[-1]]:
                yield tuple(sorted(sign * v for v in support))


@dataclass
class Tape:
    phase: int
    triples: tuple
    gate: int | None
    boundaries: tuple

    @property
    def guard(self):
        return () if self.gate is None else (-self.gate,)


@dataclass
class Encoding:
    clauses: list
    top: int
    variables: dict
    panels: list
    kind: str

    def phase_assumptions(self, phases):
        return [tape.gate for options, phase in zip(self.panels, phases, strict=True)
                for tape in options if tape.phase == phase and tape.gate is not None]

    def chart_assumptions(self, members):
        return [value if glyph in members else -value for glyph, value in self.variables.items()]


def support_clauses(tape, first, end, support, kind):
    guard = tape.guard + tuple(sorted(-lit for lit in support))
    if kind == "carry":
        return (guard + tape.boundaries[first:end - 1],)
    upper = guard + (tape.boundaries[end - 2],)
    if first:
        return (upper, guard + (-tape.boundaries[first - 1],))
    return (upper,)


def build(tapes, labels=LABELS, anchor=ANCHOR, kind="interval"):
    if kind == "carry":
        formula = prior.assemble(tapes, labels, anchor=anchor)
        variables = {g: bits[0] for g, bits in formula.glyphs.items()}
        top = formula.size
        clauses = list(formula.clauses)
        panels = [[Tape(t.phase, t.tape, t.gate, t.cuts) for t in options]
                  for options in formula.panels]
    else:
        variables = dict(zip(labels, range(1, len(labels) + 1), strict=True))
        top = len(variables)
        clauses = [(variables[anchor],)]

        def allocate(size):
            nonlocal top
            start = top + 1
            top += size
            return tuple(range(start, top + 1))

        panels = []
        for options in tapes:
            gates = allocate(len(options)) if len(options) > 1 else (None,)
            if len(gates) > 1:
                clauses.extend(prior.exact_signed(gates, 1))
            panel = []
            for (phase, triples), gate in zip(options, gates, strict=True):
                boundaries = allocate(max(len(triples) - 1, 0))
                clauses.extend((-a, b) for a, b in itertools.pairwise(boundaries))
                panel.append(Tape(phase, triples, gate, boundaries))
            panels.append(panel)

    for options in panels:
        for tape in options:
            for i, triple in enumerate(tape.triples):
                clauses.append(tape.guard + tuple(sorted({-variables[g] for g in triple})))
                for width in (2, 3):
                    end = i + width
                    if end <= len(tape.triples):
                        for sign in (-1, 1):
                            for support in short_supports(tape.triples[i:end], variables, sign):
                                clauses.extend(support_clauses(tape, i, end, support, kind))
    return Encoding(list(dict.fromkeys(clauses)), top, variables, panels, kind)


def minimal_facts(triples, first, end, sign, members, variables):
    counts = Counter(g for triple in triples[first:end] for g in triple
                     if (g in members) == (sign == 1))
    threshold = end - first + 2 if sign == 1 else 2 * (end - first) + 2
    result = []
    for glyph in sorted(counts, key=lambda g: (-counts[g], g)):
        result.append(sign * variables[glyph])
        threshold -= counts[glyph]
        if threshold <= 0:
            return tuple(sorted(result))
    raise ValueError("detected window has insufficient signed support")


def pair_reasons(tape, windows, members, variables):
    supported = [(*window, minimal_facts(tape.triples, *window, members, variables))
                 for window in windows]
    pairs = [(left, right) for left, right in itertools.combinations(supported, 2)
             if left[1] - 1 <= right[0]]
    pairs.sort(key=lambda pair: (len(set(pair[0][3]) | set(pair[1][3])), pair))
    return pairs[:3]


def derive_clauses(tape, pair, kind):
    left, right = pair
    result = [rule for first, end, _, support in pair
              for rule in support_clauses(tape, first, end, support, kind)]
    joint_support = set(left[3]) | set(right[3])
    result.append(tape.guard + tuple(sorted(-lit for lit in joint_support)))
    return result


def independent_clauses(tape, pair, variables, kind):
    """Recount physical occurrences and enumerate the permitted boundary indices."""
    interior_sets = []
    support_sets = []
    implications = []
    prefix = [] if tape.gate is None else [-tape.gate]
    for first, stop, sign, support in pair:
        if not (0 <= first < stop <= len(tape.triples) and stop - first >= 2
                and sign in (-1, 1)):
            raise ValueError("invalid physical interval endpoints")
        signed_cells = [sign * variables[g] for triple in tape.triples[first:stop] for g in triple]
        known = set(support)
        if len(known) != len(support) or not known <= set(signed_cells):
            raise ValueError("signed facts missing from the physical interval")
        fixed = sum(cell in known for cell in signed_cells)
        width = stop - first
        least, most = (fixed, 3 * width) if sign == 1 else (0, 3 * width - fixed)
        if not (least > width + 1 or most < width - 1):
            raise ValueError("support does not force an interior cut")
        boundaries = set(range(first + 1, stop))
        interior_sets.append(boundaries)
        support_sets.append(known)
        antecedent = prefix + sorted(-value for value in known)
        if kind == "carry":
            allowed = [tape.boundaries[boundary - 1] for boundary in sorted(boundaries)]
            implications.append(tuple(antecedent + allowed))
        else:
            implications.append(tuple(antecedent + [tape.boundaries[max(boundaries) - 1]]))
            if min(boundaries) > 1:
                implications.append(tuple(antecedent + [-tape.boundaries[min(boundaries) - 2]]))
    if len(interior_sets) != 2 or set.intersection(*interior_sets):
        raise ValueError("learned cut conflict has a common permitted boundary")
    combined = set.union(*support_sets)
    if any(-lit in combined for lit in combined):
        raise ValueError("learned signed support is self-contradictory")
    implications.append(tuple(prefix + sorted(-value for value in combined)))
    return implications


def literal_cut_options(triples, chart, classes):
    """Enumerate initial missing states and all cuts using physical triplet counts."""
    if classes == 1:
        counts = [sum(chart[g] == 0 for g in triple) for triple in triples]

        def legal(first, end):
            for entry in (0, 1):
                state = entry
                for count in counts[first:end]:
                    state += 1 - count
                    if not 0 <= state <= 1:
                        break
                else:
                    return True
            return False
    else:
        counts = [tuple(sum(chart[g] == c for g in triple) for c in PHASES) for triple in triples]

        def legal(first, end):
            for entry in PHASES:
                state = [int(c == entry) for c in PHASES]
                for profile in counts[first:end]:
                    state = [before + 1 - count for before, count in zip(state, profile, strict=True)]
                    if min(state) < 0 or max(state) > 1:
                        break
                else:
                    return True
            return False
    options = [None] if legal(0, len(triples)) else []
    options.extend(cut for cut in range(1, len(triples))
                   if legal(0, cut) and legal(cut, len(triples)))
    return options


def query(solver, deadline, assumptions=()):
    """Bound CPU between native CDCL quanta."""
    assumptions = list(assumptions)
    while process_time() < deadline:
        solver.conf_budget(2048)
        solver.prop_budget(100_000)
        result = solver.solve_limited(assumptions=assumptions)
        if result is not None:
            return result
    return None


def lazy(encoding, cpu_cap, known=None, phases=None, progress=None):
    """Return a model, checked clause inputs, or an unfinished/closed solver trace."""
    variables = encoding.variables
    formula = set(encoding.clauses)
    records = []
    seen_records = set()
    learned = 0
    charts = 0
    stats = {}
    witness = proof = None
    status = "UNKNOWN"
    assumptions = [] if known is None else encoding.chart_assumptions(known)
    if phases is not None:
        assumptions.extend(encoding.phase_assumptions(phases))
    began = process_time()
    deadline = began + cpu_cap
    next_report = began + 60
    with Glucose42(bootstrap_with=encoding.clauses, with_proof=progress is not None) as solver:
        while process_time() < deadline:
            if progress and process_time() >= next_report:
                progress("projection", process_time() - began, charts, learned)
                next_report += 60
            decision = query(solver, deadline, assumptions)
            if decision is None:
                break
            if decision is False:
                status = "UNSAT_CANDIDATE"
                if progress:
                    _, proof = save_proof(solver, "projection_lazy")
                break
            charts += 1
            positive = set(solver.get_model())
            members = {g for g, variable in variables.items() if variable in positive}
            feasible = []
            failures = []
            for panel_index, options in enumerate(encoding.panels):
                available = []
                for tape in options:
                    if phases is not None and tape.phase != phases[panel_index]:
                        continue
                    cuts, windows = scan(tape.triples, members)
                    if cuts:
                        available.append((tape.phase, cuts[0]))
                    elif len(windows) >= 2:
                        for pair in pair_reasons(tape, windows, members, variables):
                            failures.append((panel_index, tape, pair))
                feasible.append(available)
            if all(feasible):
                phase_vector, cuts = zip(*(options[0] for options in feasible), strict=True)
                witness = {"chart": [(g, 0 if g in members else -1) for g in variables],
                           "phases": phase_vector, "cuts": cuts}
                status = "SAT"
                break
            old = learned
            for panel_index, tape, pair in failures:
                identifier = (panel_index, tape.phase, pair)
                if identifier in seen_records:
                    continue
                count = 0
                for clause in derive_clauses(tape, pair, encoding.kind):
                    if clause not in formula:
                        solver.add_clause(clause)
                        formula.add(clause)
                        count += 1
                seen_records.add(identifier)
                if count:
                    records.append(identifier)
                    learned += count
            if old == learned:
                raise ValueError("no interval clause rejected an infeasible current chart")
        stats = solver.accum_stats()
    return {"status": status, "witness": witness, "charts": charts, "learned_clauses": learned,
            "stats": stats, "proof": proof, "cpu_seconds": process_time() - began}, records


def save_proof(solver, name):
    return prior.store_proof(solver, name)


def prepare_paths():
    for path in (RESULTS, GENERATED):
        path.mkdir(parents=True, exist_ok=True)
    prior.GENERATED = GENERATED
    tempfile.tempdir = str(GENERATED)


def progress(stage, cpu, charts, learned):
    print(f"{stage} CPU {cpu:.2f} charts {charts:,} learned {learned:,}", flush=True)
