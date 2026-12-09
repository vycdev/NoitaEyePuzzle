"""Repair memberships at native-row boundaries with auditable SAT restrictions."""

import argparse
import gzip
import resource
import subprocess
import tempfile
from time import perf_counter

from prepare import GEN, OUT
from calibrate import as_packet, bases
from guarded import Guarded, compare, engine, independent, model_holds, proof_lines, timed_solve
from onehot import decode, encode, literal_possible
from support import ANCHOR, LABELS, complete_witness, cpu, load, rows, save, sha, sha_formula
from walk import independent_score, input_rows, text_chart, witness_from_chart


def boundary(target, suffix):
    """Return all omitted triplets, nearest the existing suffix first in each row."""
    for key, row in target.items():
        tail = suffix.get(key, ())
        end = len(row) - len(tail)
        assert end >= 0 and row[end:] == tail
        for index in range(end - 1, -1, -1):
            yield key, row[index]


def masks(frame, entries):
    """Release initial glyphs, then the earliest touching row adding a new glyph."""
    released = {g for _, triplet in entries for g in triplet}
    row_glyphs = [{g for _, triplet in row for g in triplet} for row in frame.values()]
    yield frozenset(released)
    for _ in range(2):
        for names in row_glyphs:
            if names & released and names - released:
                released.update(names)
                yield frozenset(released)
                break
        else:
            return


def fixed_memberships(flags, chart, released):
    return [bits[chart[g]] for g, bits in flags.items() if g not in released and g != ANCHOR]


def hints(solver, flags, chart):
    if chart is not None:
        solver.set_phases([v if c == chart[g] else -v
                           for g, bits in flags.items() for c, v in enumerate(bits)])


class Restoration:
    """One exact target formula with individually switchable prefix triplets."""

    def __init__(self, target, labels=LABELS):
        self.target = target
        self.ids = {}
        tagged = {}
        for key, row in target.items():
            items = []
            for raw, word in row:
                index = len(self.ids)
                self.ids[key, raw] = index
                items.append((index, word))
            tagged[key] = tuple(items)
        end = len(self.ids)
        self.formula = Guarded(tagged, 0, end, labels)
        clauses, top = independent(tagged, 0, end, labels)
        compare(self.formula, clauses, top)

    def units(self, frame):
        active = {self.ids[key, raw] for key, row in frame.items() for raw, _ in row}
        return [v if i in active else -v for i, v in self.formula.gates.items()]


class PhaseSearch:
    def __init__(self, packet, other, phase, cap):
        self.started = cpu()
        self.wall = perf_counter()
        self.deadline = self.started + min(72, cap - 3)
        self.packet = packet
        self.phase = phase
        self.frame = rows(packet, phase, 62)
        self.physical = rows(other, phase, 62)
        assert self.frame == self.physical
        self.trace = []

    def attempt(self, solver, flags, chart, released, seconds, stage, row_units=(),
                formula=None):
        allowance = min(seconds, self.deadline - cpu())
        if allowance < 0.035:
            return None
        membership = [] if released is None else fixed_memberships(flags, chart, released)
        hints(solver, flags, chart)
        start = cpu()
        answer = timed_solve(solver, [*row_units, *membership], allowance)
        actual = cpu() - start
        row = {"stage": stage, "cpu_seconds": actual,
               "released": None if released is None else sorted(released),
               "fixed_memberships": [] if released is None else [
                   (g, chart[g]) for g in flags if g != ANCHOR and g not in released
               ],
               "status": {True: "SAT", False: "UNSAT", None: "UNKNOWN"}[answer]}
        if formula is not None:
            row["row_guards"] = list(row_units)
        self.trace.append(row)
        return answer

    def seed(self, archives, retry):
        same_phase = [a for a in archives if a["phase"] == self.phase]
        if same_phase:
            archive = same_phase[min(retry, len(same_phase) - 1)]
            chart = {int(g): c for g, c in archive["witness"]["chart"].items()}
            cutoff = archive["cutoff"]
            frame = rows(self.packet, self.phase, cutoff)
            assert literal_possible(frame, chart)
            return frame, chart, {"kind": "W415", "phase": self.phase, "cutoff": cutoff,
                                  "sha256": archive["sha256"]}
        hint = None
        if archives:
            archive = archives[min(retry, len(archives) - 1)]
            hint = {int(g): c for g, c in archive["witness"]["chart"].items()}
        for cutoff in (78, 84):
            frame = rows(self.packet, self.phase, cutoff)
            primary, top, flags, states = encode(frame)
            with engine(primary, proof=False) as solver:
                if self.attempt(solver, flags, hint, None, 2, f"seed_raw_{cutoff}") is True:
                    model = solver.get_model()
                    model_holds(primary, (), model)
                    witness = decode(model, flags, states)
                    complete_witness(frame, witness)
                    return frame, witness["chart"], {
                        "kind": "discovered", "phase": self.phase, "cutoff": cutoff,
                    }
        return {}, hint, {"kind": "hint only" if hint else "none"}

    def local(self, solver, flags, chart, suffix, name):
        added = tuple(boundary(self.frame, suffix))
        for index, released in enumerate(masks(self.frame, [entry for _, entry in added])):
            outcome = self.attempt(solver, flags, chart, released, 0.75, f"{name}_{index}")
            if outcome is True:
                return True
        return False

    def repair_bad_rows(self, solver, flags, chart, cost):
        assert independent_score(self.physical, chart) == cost
        bad = {key: row for key, row in self.physical.items()
               if not literal_possible({key: row}, chart)}
        assert bad
        for index, released in enumerate(masks(self.frame, [entry for row in bad.values() for entry in row])):
            allowance = min(0.75, self.deadline - cpu() - 12)
            if self.attempt(solver, flags, chart, released, allowance, f"target_bad_rows_{index}") is True:
                return True
        return False

    def restore(self, initial, chart):
        restoration = Restoration(self.frame)
        frame = initial.copy()
        changed = []
        blocked = set()
        stop = min(self.deadline, cpu() + 18)
        formula = restoration.formula
        with engine(formula.clauses, proof=False) as solver:
            for key, entry in boundary(self.frame, initial):
                if cpu() >= stop:
                    break
                if key in blocked:
                    continue
                proposed = {**frame, key: (entry, *frame.get(key, ()))}
                # Guard identifiers are independent of dictionary order, but keeping
                # native row order makes the release rule deterministic.
                proposed = {k: proposed[k] for k in self.frame if k in proposed}
                active = restoration.units(proposed)
                phase_stop = min(stop, cpu() + 1.2)
                stage = f"restore_{key}_{entry[0]}"
                options = (*masks(proposed, [entry]), None)
                for index, released in enumerate(options):
                    left = phase_stop - cpu()
                    allowance = left if released is None else min(0.20, left)
                    answer = self.attempt(solver, formula.flags, chart, released, allowance,
                                          f"{stage}_{index}", active, formula)
                    if answer is not True:
                        continue
                    model = solver.get_model()
                    fixed = [] if released is None else fixed_memberships(formula.flags, chart, released)
                    model_holds(formula.clauses, [*active, *fixed], model)
                    witness = formula.witness(model, proposed)
                    complete_witness(proposed, witness)
                    updated = witness["chart"]
                    changed.append({"row": key, "raw": entry[0],
                                    "membership_changes": sum(chart[g] != updated[g] for g in chart)})
                    chart, frame = updated, proposed
                    break
                else:
                    blocked.add(key)
        return frame, chart, changed

    def search(self, name, archives, retry, target):
        seed_frame, chart, source = self.seed(archives, retry)
        initial = chart
        added = tuple(boundary(self.frame, seed_frame))
        primary, rebuilt, top, flags, states, lemmas = bases(self.physical)
        summary = {
            "packet": name, "phase": self.phase, "retry": retry, "source": source,
            "triplets": sum(map(len, self.frame.values())), "rows": len(self.frame),
            "initial_boundary": [{"row": key, "raw": raw, "glyphs": triplet}
                                 for key, (raw, triplet) in added],
            "seed_chart": initial, "formula_sha256": sha_formula(rebuilt),
            "lemmas": len(lemmas), "status": "UNKNOWN",
        }
        with engine(primary + lemmas) as solver:
            answer = None
            if seed_frame and self.local(solver, flags, chart, seed_frame, "target_initial"):
                answer = True
            if answer is not True and seed_frame:
                restored, chart, changes = self.restore(seed_frame, chart)
                summary["restored"] = changes
                if changes and self.local(solver, flags, chart, restored, "target_restored"):
                    answer = True
            if answer is not True and retry and chart is not None:
                chart, walked = self.walk_hint(name, retry, chart)
                summary["walk"] = walked
                # A zero-cost chart is still tested against the complete target.
                if walked and walked.get("cost") == 0:
                    answer = self.attempt(solver, flags, chart, frozenset(), 1, "target_walk_pin")
                    if answer is False:
                        raise AssertionError("zero native cost failed exact target membership check")
                elif walked and walked.get("cost") in (1, 2):
                    eligible = retry > 1 or name not in ("hist_00", "euler_00") or (
                        name == "euler_00" and self.phase == 2
                    )
                    if eligible and self.repair_bad_rows(solver, flags, chart, walked["cost"]):
                        answer = True
            if answer is not True:
                summary["last_hint"] = chart
                summary["membership_assumptions_at_last_target"] = []
                save(target, self.finish(summary))
                answer = self.attempt(solver, flags, chart, None,
                                      self.deadline - cpu() - 0.8, "target_unrestricted")
            summary["solver_stats"] = solver.accum_stats()
            if answer is True:
                model = solver.get_model()
                model_holds(rebuilt, (), model)
                witness = decode(model, flags, states)
                # The controller independently rechecks this before counting a hit.
                summary.update(status="SAT_CANDIDATE", model=model, witness=witness,
                               original_physical_cnf_checked=True)
            elif answer is False:
                path = target.with_suffix(".rup.gz")
                with gzip.open(path, "wt", compresslevel=1) as stream:
                    for clause in lemmas:
                        stream.write(" ".join(map(str, (*clause, 0))) + "\n")
                    for line in proof_lines(solver):
                        stream.write(line + "\n")
                summary.update(status="UNSAT_CANDIDATE", proof=path.name, proof_sha256=sha(path))
        save(target, self.finish(summary))

    def finish(self, summary):
        return {**summary, "trace": self.trace, "cpu_seconds": cpu() - self.started,
                "wall_seconds": perf_counter() - self.wall}

    def walk_hint(self, ticket, retry, chart):
        cap = min(10, self.deadline - cpu() - 12)
        if cap < 0.5:
            return chart, None
        arm, index = ticket.split("_")
        seed = 435000 + 1000 * retry + 100 * ("hist", "euler", "positive").index(arm)
        seed += 3 * int(index) + self.phase
        try:
            run = subprocess.run([GEN / "chart_walk", str(seed), str(cap)],
                                 input=input_rows(self.frame) + text_chart([chart[g] for g in LABELS]),
                                 text=True, capture_output=True, check=True, timeout=100)
        except subprocess.TimeoutExpired:
            return chart, {"reason": "native proposal wall cap", "seed": seed,
                           "cpu_allowance": cap}
        scores, assignments = run.stdout.splitlines()
        cost, proposals, restarts = map(int, scores.split())
        proposed = dict(zip(LABELS, map(int, assignments.split()), strict=True))
        assert proposed[ANCHOR] == 0
        if cost == 0:
            assert witness_from_chart(self.frame, [proposed[g] for g in LABELS])
        return proposed, {"cost": cost, "proposals": proposals, "restarts": restarts, "seed": seed,
                          "cpu_allowance": cap}


def worker():
    parser = argparse.ArgumentParser()
    parser.add_argument("ticket")
    parser.add_argument("phase", type=int)
    parser.add_argument("retry", type=int)
    parser.add_argument("cap", type=int)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (args.cap, args.cap))
    tempfile.tempdir = str(GEN)
    if (GEN / "pause_before_next_phase").exists():
        parser.exit(75, "checkpoint pause before constructing the next phase\n")
    pin = load(OUT / "preflight.json")
    paths = {key: GEN / filename for key, filename in {
        "packet": "masked_packets.json", "physical": "physical_packets.json", "later_seeds": "later_seeds.json"
    }.items()}
    assert all(sha(path) == pin[f"{key}_sha256"] for key, path in paths.items())
    packet = as_packet(load(paths["packet"])[args.ticket])
    other = as_packet(load(paths["physical"])[args.ticket])
    archives = load(paths["later_seeds"]).get(args.ticket, [])
    target = GEN / f"{args.ticket}_p{args.phase}_pass{args.retry}.json"
    PhaseSearch(packet, other, args.phase, args.cap).search(
        args.ticket, archives, args.retry, target
    )


if __name__ == "__main__":
    worker()
