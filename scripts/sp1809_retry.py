"""Retry an unfinished support projection with staged native cardinality."""

from collections import Counter
from functools import partial
import sys
from unittest.mock import patch

import sp1809_panel as panel
from sp1809_closeout import has_menu_result
from sp1809_run import OUT, ROOT, WORK, awake, checkpoint, pin, read, setup, stage, verify, write
import sp1809_support as support
from wd1806_data import DEVELOPMENT, LIMIT
from rp1598_clauses import close_units

ENTRY = ROOT / "scripts/sp1809_retry.py"
RETRY_CAP = 350
PROJECTION_CAP = 150
CLAUSE_DEPTHS = (2, 4, 6, 10, 18, 32, 64, 128)


class NativeSupportSAT(support.SupportSAT):
    """Load the same Boolean constraints in growing batches, without new clues."""

    def __init__(self, case, paths, width, *, exact_width=False):
        factory = partial(support.Solver, "gluecard4")
        with patch.object(support, "Solver", lambda **kw: factory(bootstrap_with=kw["bootstrap_with"])):
            super().__init__(case, support.Paths([], paths.arcs, [], paths.counts), width, exact_width=exact_width)
        pressure = Counter()
        for clause in paths.clauses:
            for lit in clause:
                pressure[lit] += 1.0 / len(clause) ** 2
        phases = []
        for x in self.used:
            bits = self.row(x)
            hot = set(sorted(bits, key=lambda lit: (pressure[lit] - pressure[-lit], -lit), reverse=True)[:width])
            phases.extend(lit if x and lit in hot else -lit for lit in bits)
        self.sat.set_phases(phases)

        cursor = 0
        for bound in (*CLAUSE_DEPTHS, None):
            while cursor < len(paths.clauses) and (bound is None or len(paths.clauses[cursor]) <= bound):
                self.sat.add_clause(paths.clauses[cursor])
                cursor += 1
            if bound == 4:
                for window in paths.short:
                    self.route(window, paths.arcs)
            if bound is None:
                break
            self.sat.conf_budget(4000)
            result = self.sat.solve_limited()
            print(f"native width={width} exact={exact_width} depth={bound} clauses={cursor} result={result}",
                  flush=True)
            if result is False:
                self.sat.add_clause([])
                break
        self.sat.conf_budget(-1)

    def cardinality(self, literals, bound, gate=None):
        if gate is None:
            # Native cardinality has no encoding variables. Reserve original
            # ids via the clauses that reference them, just as in the parent.
            if len(literals) > bound:
                self.sat.add_atmost(literals, bound)
        else:
            super().cardinality(literals, bound, gate)


def projected_menus(packet, destination):
    """Bounded alternative when the identical joint formula cannot be searched."""
    case = support.case_from(packet)
    paths = support.extract(case)
    unit = close_units((), paths.clauses, case.n, case.a, 6)
    row = dict(status="UNSAT" if unit is None else "RUNNING", paths=paths.counts,
               support_clauses=len(paths.clauses), menus={}, exact_six_menus={})
    write(destination, row)
    if unit is None:
        return
    reduced = []
    neighbors = {x: Counter() for x in range(case.a)}
    for clause in paths.clauses:
        if unit.isdisjoint(clause):
            clause = [lit for lit in clause if -lit not in unit]
            labels = {(abs(lit) - 1) // case.n for lit in clause}
            reduced.append((labels, clause))
            for x in labels:
                neighbors[x].update(labels - {x})
    fixed = [[lit] for lit in sorted(unit)]
    frequencies = Counter(x for text in case.crib for x in text[:-1])
    used = sorted(frequencies, key=lambda x: (-frequencies[x], x))
    row.update(used=used, frequencies=frequencies, forced=sorted(unit), bags={})
    for x in used:
        bag = {0, x, *sorted(neighbors[x], key=lambda y: (-neighbors[x][y], y))[:2]}
        row["bags"][str(x)] = sorted(bag)
        local = support.Paths(fixed + [clause for labels, clause in reduced if labels <= bag],
                              paths.arcs, [window for window in paths.short if set(window.letters) <= bag], {})
        with support.SupportSAT(case, local, 6) as sat:
            if not sat.solve():
                write(destination, dict(row, status="UNSAT"))
                return
            row["menus"][str(x)] = sat.menu(x)
        with support.SupportSAT(case, local, 6, exact_width=True) as sat:
            if sat.solve():
                row["exact_six_menus"][str(x)] = sat.menu(x, minimum=6)
        write(destination, row)
    write(destination, dict(row, status="COMPLETE", exact_six_status="LOCAL"))


def worker(tag):
    from w83_1758_runtime import check_limit

    check_limit(LIMIT)
    if tag == "retry-toys":
        import sp1809_checks

        with patch.object(sp1809_checks, "SupportSAT", NativeSupportSAT):
            panel.write(panel.output_path(tag), sp1809_checks.toy_checks())
        return
    prefix, original = tag.split("-", 1)
    source, target = panel.input_path(original), panel.output_path(tag)
    panel.allow_only_packet([source, target, target.with_suffix(".json.tmp")])
    if prefix == "project":
        projected_menus(read(source), target)
    else:
        with patch.object(panel, "SupportSAT", NativeSupportSAT):
            panel.make_menus(read(source), target)


def retry():
    deadline = stage(1)
    original = read(OUT / "STAGE1.json")
    assert original["status"] == "CAPPED"
    selected = [tag for tag, case in original["cases"].items() if not has_menu_result(case)]
    protocol = read(OUT / "SUPPORT_PROTOCOL.json")
    checkpoint("RETRY_PROTOCOL", status="FROZEN_BEFORE_RETRY", selected=selected, cpu_cap=RETRY_CAP,
               method="Glucose with native cardinality; staged clauses at fixed length thresholds; same full formula and ranking",
               depth_thresholds=CLAUSE_DEPTHS, source=pin(ENTRY),
               inputs={tag: protocol["inputs"][tag] for tag in selected})
    with patch.multiple(panel, ENTRY=ENTRY, CPU_CAP=RETRY_CAP):
        toys = panel.run_workers(("retry-toys",), deadline, OUT / "RETRY_TOY_TIMING.json")["retry-toys"]
        assert toys["status"] == "FINISHED"
        counts = read(panel.output_path("retry-toys"))
        assert counts == read(OUT / "SOUNDNESS.json")["toys"]
        timings = panel.run_workers([f"retry-{tag}" for tag in selected], deadline, OUT / "RETRY_TIMINGS.json")
    decisions = {tag: read(panel.output_path(f"retry-{tag}")) or {} for tag in selected}
    checkpoint("RETRY_SEAL", status="SEALED_BEFORE_GRADING", toy_counts=counts,
               decisions={tag: pin(panel.output_path(f"retry-{tag}")) for tag in selected if decisions[tag]})
    refs = read(OUT / "STAGE0.json")["replays"]
    cases = {}
    for tag in selected:
        timing = timings[f"retry-{tag}"]
        answer = read(ROOT / verify(refs[tag]["answer"])["path"]) if tag in DEVELOPMENT else None
        cases[tag] = panel.grade(tag, decisions[tag], timing, answer)
    checkpoint("RETRY", status="FINISHED", cases=cases, toy_count=counts["cases"])


def project():
    deadline = stage(1)
    retry_cases = read(OUT / "RETRY.json")["cases"]
    selected = [tag for tag, row in retry_cases.items() if not has_menu_result(row)]
    checkpoint("PROJECTION_PROTOCOL", status="FROZEN_BEFORE_PROJECTION", selected=selected, cpu_cap=PROJECTION_CAP,
               method="Global unit deductions followed by per-row SAT in a bag of up to three active letters. "
                      "The two neighbors have the most shared clauses. Retain only clauses and exact short paths "
                      "in the bag after unit substitution. These menus relax the joint formula.", source=pin(ENTRY))
    with patch.multiple(panel, ENTRY=ENTRY, CPU_CAP=PROJECTION_CAP):
        timings = panel.run_workers([f"project-{tag}" for tag in selected], deadline, OUT / "PROJECTION_TIMINGS.json")
    decisions = {tag: read(panel.output_path(f"project-{tag}")) or {} for tag in selected}
    checkpoint("PROJECTION_SEAL", status="SEALED_BEFORE_GRADING",
               decisions={tag: pin(panel.output_path(f"project-{tag}")) for tag in selected if decisions[tag]})
    refs = read(OUT / "STAGE0.json")["replays"]
    cases = {}
    for tag in selected:
        answer = read(ROOT / verify(refs[tag]["answer"])["path"]) if tag in DEVELOPMENT else None
        cases[tag] = panel.grade(tag, decisions[tag], timings[f"project-{tag}"], answer)
    checkpoint("PROJECTION", status="FINISHED", cases=cases)


if __name__ == "__main__":
    setup()
    if sys.argv[1] == "worker":
        worker(sys.argv[2])
    else:
        {"retry": retry, "project": project}[sys.argv[1]]()
