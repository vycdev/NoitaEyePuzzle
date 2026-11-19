"""Answer-free synthetic W4 search with optional exact text-window repair."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch

from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula, NativeCounts, ProjectedModel, peak_rss
from cl1466_engine import load_case
import cs1464_engine as frozen_search
from lr1434_score import Model
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import FALSE, TRUE, awake
from sc1409_sat import FixedValues, SEED
import w4l1473_engine as ladder
from w4c1471_grade import replay, w4_physical
from w4l1473_moves import RUNGS, move_type
from w4r1482_paths import add_prefix_paths

WINDOW_SIZES = (16, 32, 64)
WINDOW_STRIDE = 8
WINDOW_SECONDS = 18
WINDOWS_PER_OPEN_RECORD = len(WINDOW_SIZES)


def windows(model, text, width, stride=WINDOW_STRIDE):
    """Rank exact-width hidden runs by mean of the frozen S5 terms."""
    ranked = []
    for message, (line, hidden) in enumerate(zip(text, model.hidden, strict=True)):
        if len(hidden) < width:
            continue
        terms = model.terms(line, 5)
        # An interior crib splits the eligible runs, including on the toys.
        for i in range(len(hidden) - width + 1):
            start, end = hidden[i], hidden[i + width - 1] + 1
            if end - start != width:
                continue
            run_start = i == 0 or hidden[i - 1] != start - 1
            run_end = i + width == len(hidden) or hidden[i + width] != end
            if not (run_start or run_end or i % stride == 0):
                continue
            ranked.append((sum(terms[start:end]) / width, message, start, end))
    return sorted(ranked)


def changes_outside(case, reference, new_text, window):
    message, start, end = window
    return [
        (j, i) for j, (crib, before, after) in enumerate(zip(case.crib, reference, new_text, strict=True))
        for i, (known, old, new) in enumerate(zip(crib, before, after, strict=True))
        if known is None and old != new and (j != message or not start <= i < end)
    ]


class WindowPool:
    """Materialize an assumption's exact emission only when replay needs it."""

    def __init__(self, *args):
        self.deferred_letters = defaultdict(dict)
        super().__init__(*args)

    def emit(self, edge):
        fresh = edge not in self.letters
        choices = super().emit(edge)
        if fresh and edge in self.deferred_letters:
            with self.formula.section("w4r_window_assumptions"):
                for letter, guard in self.deferred_letters.pop(edge).items():
                    self.formula.add(-guard, choices.get(letter, FALSE))
        return choices

    def assume_complement(self, text, window):
        message, start, end = window
        assumptions = set()
        with self.formula.section("w4r_window_assumptions"):
            for j, (crib, path, line) in enumerate(zip(self.case.crib, self.paths, text, strict=True)):
                for i, (known, edge, letter) in enumerate(zip(crib, path[1:], line, strict=True)):
                    if known is not None or (j == message and start <= i < end):
                        continue
                    if edge in self.letters:
                        lit = self.letters[edge].get(letter, FALSE)
                    else:
                        row = self.deferred_letters[edge]
                        if letter not in row:
                            row[letter] = self.formula.fresh()
                        lit = row[letter]
                    assumptions.add(lit)
        return sorted(assumptions - {TRUE})

    def guide(self, key):
        phases = [lit if key["q"][old] == glyph else -lit
                  for old, choices in enumerate(self.names.forward)
                  for glyph, lit in choices.items() if lit > 1]
        for row, move in zip(key["T"], self.moves, strict=True):
            pulls = [(site + 1) % self.n for site in row]
            phases.extend(lit if pulls[new] == old else -lit for old, choices in enumerate(move.forward)
                          for new, lit in choices.items() if lit > 1)
        for path, line in zip(self.paths, key["plaintext"], strict=True):
            for edge, letter in zip(path[1:], line, strict=True):
                phases.extend(lit if chosen == letter else -lit
                              for chosen, lit in self.letters.get(edge, {}).items() if lit > 1)
        self.formula.solver.set_phases(phases)


def build(case, root, rung, solver, add_paths=True, repair=False, prepare="B"):
    constructor, args, _, _, _ = ladder.ladder_layout(rung, "adaptive", case, root)

    class RepairPool(WindowPool, constructor):
        pass

    formula = MeteredFormula(solver)
    factory = RepairPool if repair else constructor
    if rung == "A":
        with patch.object(ladder.sc1409_sat, "key_variables", ladder.narrow_key_variables):
            pool = factory(formula, case, root, *args)
    else:
        pool = factory(formula, case, root, *args)
    pool.prepare(prepare)
    if add_paths:
        add_prefix_paths(pool, root)
    solver.set_phases(formula.phases)
    return pool


def checked_certificate(case, key, text, rung):
    w4_physical(case.packet(), key, text, case.names, case.moves)
    assert all(move_type(row) in RUNGS[rung] for row in key["T"])


class Search:
    def __init__(self, pool, solver, case, rung, output, started, invoked, limit, repair):
        self.pool, self.solver, self.formula = pool, solver, pool.formula
        self.case, self.rung, self.output = case, rung, output
        self.started, self.invoked, self.limit = started, invoked, limit
        self.repair = repair
        self.model = Model(case) if repair else None
        self.fixed = FixedValues(solver)
        self.native = NativeCounts(self.fixed)
        self.values = ProjectedModel(self.fixed)
        self.initial = self.formula.counts()
        self.families = self.formula.family_counts()
        self.consistent, implied = solver.propagate()
        assert not implied
        self.build_time = awake() - started
        self.last = started
        self.certificates = []
        self.models = self.rejected = self.duplicates = 0
        self.first_raw = None
        self.first_legal = None
        self.attempts = []
        self.repair_accepts = 0
        self.status = "CAPPED"
        self.reference = None
        self.reference_score = float("-inf")

    def snapshot(self):
        self.last = awake()
        write(self.output, dict(
            status=self.status, initial_cnf=self.initial, current_cnf=self.formula.counts(),
            topology=dict(self.pool.topology), initial_families=self.families,
            families=self.formula.family_counts(), native_clauses=self.native.counts(),
            elapsed=self.last-self.started, solver_startup_seconds=self.started-self.invoked,
            build_and_root_seconds=self.build_time, sat=self.solver.accum_stats(),
            complete_sat_models=self.models, first_raw_from_launch=self.first_raw,
            first_legal_from_launch=self.first_legal, rejected_partial_models=self.rejected,
            duplicate_text_models=self.duplicates, certificates=self.certificates,
            repair_attempts=self.attempts, repair_accepts=self.repair_accepts, peak_rss_bytes=peak_rss(),
        ))

    def next_certificate(self, deadline, assumptions=(), window=None):
        """Run the frozen lazy suffix procedure with optional transient assumptions."""
        reference = self.reference["plaintext"] if window is not None else None
        while awake() < deadline - 0.25:
            self.solver.conf_budget(240)
            self.solver.dec_budget(max(12_000, 2 * self.formula.variables))
            result = self.solver.solve_limited(assumptions=list(assumptions))
            if result is False:
                return "EXHAUSTED", None, None
            if result is True:
                self.models += 1
                if self.first_raw is None:
                    self.first_raw = awake() - self.invoked
                key, pushes = self.pool.candidate(self.values)
                text, failures = self.pool.trace(key, pushes, self.values)
                if failures:
                    self.rejected += 1
                    for path, index, partial, glyph in failures:
                        self.pool.extend(path, index + 1)
                        self.pool.explain(key, pushes, path, index, partial, glyph)
                elif window is not None and (outside := changes_outside(self.case, reference, text, window)):
                    # Reveal the first unsupported emission in each affected message.
                    earliest = {}
                    for j, i in outside:
                        earliest.setdefault(j, i)
                    for j, i in earliest.items():
                        path = self.pool.paths[j]
                        assert path[i + 1] not in self.pool.letters
                        self.pool.extend(path, i + 1)
                elif self.pool.text_key(text) in self.pool.blocked:
                    self.duplicates += 1
                    self.pool.refine_duplicate(text, key, pushes, self.values)
                else:
                    checked_certificate(self.case, key, text, self.rung)
                    if self.first_legal is None:
                        self.first_legal = awake() - self.invoked
                    key["plaintext"] = text
                    return "CERTIFICATE", key, text
            if awake() - self.last >= 4:
                self.snapshot()
        return "CAPPED", None, None

    def remember(self, key, text, origin):
        score = self.model.score(text) if self.model else None
        self.certificates.append(dict(witness=key, seconds=awake() - self.started,
                                      peak_rss_bytes=peak_rss(), text_sha256=text_hash(text),
                                      origin=origin, S5=score))
        self.pool.block_text(text)
        if score is not None and score > self.reference_score:
            self.reference, self.reference_score = key, score
        self.snapshot()

    def attempt(self, window, outer_deadline):
        started = awake()
        key = self.reference
        prior = self.reference_score
        window_score, message, start, end = window
        bounds = (message, start, end)
        self.pool.guide(key)
        assumptions = self.pool.assume_complement(key["plaintext"], bounds)
        found = rejected = 0
        accepted = None
        deadline = min(outer_deadline, started + WINDOW_SECONDS)
        while awake() < deadline - 0.25:
            mode, proposal, text = self.next_certificate(deadline, assumptions, bounds)
            if proposal is None:
                break
            found += 1
            score = self.model.score(text)
            if score > prior:
                self.repair_accepts += 1
                self.remember(proposal, text, "window")
                accepted = dict(S5=score, text_sha256=text_hash(text))
                mode = "IMPROVED"
                break
            rejected += 1
            self.pool.block_text(text)
        else:
            mode = "CAPPED"
        self.attempts.append(dict(
            message=message + 1, first=start + 1, last=end, window_S5=window_score,
            seconds=awake()-started, status=mode, unique_assumptions=len(assumptions),
            candidates=found, rejected_score=rejected, accepted=accepted, incumbent_S5=prior,
            incumbent_sha256=text_hash(key["plaintext"]),
        ))
        self.snapshot()
        return mode

    def run(self, deadline, seed_record):
        self.snapshot()
        if not self.consistent:
            self.status = "UNSAT"
        elif seed_record is not None:
            replay(self.case, seed_record, w4_physical)
            key = seed_record["witness"]
            checked_certificate(self.case, key, key["plaintext"], self.rung)
            self.remember(key, key["plaintext"], "archive_seed")
        attempted = set()
        insoluble = set()
        turn = 0
        while self.status == "CAPPED" and awake() < deadline - 0.4 and len(self.certificates) < self.limit:
            if self.reference and (seed_record is not None or turn < WINDOWS_PER_OPEN_RECORD):
                width = WINDOW_SIZES[turn % len(WINDOW_SIZES)]
                digest = text_hash(self.reference["plaintext"])
                ranked = [window for window in windows(self.model, self.reference["plaintext"], width)
                          if (digest, window[1:]) not in insoluble]
                if ranked:
                    choice = next((window for window in ranked if (digest, window[1:]) not in attempted),
                                  ranked[0])
                    tag = (digest, choice[1:])
                    attempted.add(tag)
                    outcome = self.attempt(choice, deadline)
                    if outcome == "EXHAUSTED":
                        insoluble.add(tag)
                    if outcome == "IMPROVED":
                        turn = 0
                        continue
                turn += 1
                if seed_record is not None:
                    if not any((digest, window[1:]) not in insoluble
                               for size in WINDOW_SIZES
                               for window in windows(self.model, self.reference["plaintext"], size)):
                        self.status = "WINDOWS_EXHAUSTED"
                    continue
                if turn < WINDOWS_PER_OPEN_RECORD:
                    continue
            status, key, text = self.next_certificate(deadline)
            if key is None:
                self.status = status if self.certificates or status == "CAPPED" else "UNSAT"
                break
            self.remember(key, text, "open")
            turn = 0
        if len(self.certificates) >= self.limit:
            self.status = "TEXT_LIMIT"
        self.snapshot()


def run_control(case, root, output, deadline, limit, started, invoked, rung, seed):
    """Reuse the pinned control verbatim apart from seed and first-model timing."""
    first_raw = output.with_suffix(".first_raw.json")

    class MeasuredCadical(Cadical300):
        def solve_limited(self, *args, **kwargs):
            result = super().solve_limited(*args, **kwargs)
            if result is True and not first_raw.exists():
                write(first_raw, dict(first_raw_from_launch=awake()-invoked))
            return result

    with patch.object(frozen_search, "SEED", seed), patch.object(frozen_search, "Cadical300", MeasuredCadical):
        ladder.solve(case, root, output, deadline, limit, started, invoked, rung)


def main():
    started = awake()
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=("P", "PR", "control", "profile"))
    parser.add_argument("packet", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("deadline", type=float)
    parser.add_argument("limit", type=int)
    parser.add_argument("invoked", type=float)
    parser.add_argument("rung", choices=("A", "C"))
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--seed-certificate", type=Path)
    args = parser.parse_args()
    case, root = load_case(args.packet), read(args.root)
    if args.arm == "control":
        run_control(case, root, args.output, args.deadline, args.limit, started, args.invoked, args.rung, args.seed)
        return
    with Cadical300() as solver:
        solver.configure({"seed": args.seed})
        repair = args.arm == "PR"
        pool = build(case, root, args.rung, solver, repair=repair)
        search = Search(pool, solver, case, args.rung, args.output, started, args.invoked, args.limit, repair)
        if args.arm == "profile":
            search.status = "PROFILE" if search.consistent else "UNSAT"
            search.snapshot()
        else:
            search.run(args.deadline, read(args.seed_certificate) if args.seed_certificate else None)


if __name__ == "__main__":
    main()
