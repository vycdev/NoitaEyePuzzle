"""Keep the frozen first-key search and extend successful sheets by space schedule."""

from math import ceil
from pathlib import Path
import resource
from time import process_time

import jx2032_v1 as frozen
from ft1578_runtime import awake, read, write
from jx2032_model import physical_scan
from pysat.solvers import Solver


def schedule_clause(formula, scan):
    traces, _ = scan
    # If this witness has a space at the node, negate the space literal.
    return [-lit if traces[b][t] == 0 else lit
            for (b, t, _), lit in zip(formula.nodes, formula.spaces, strict=True)]


def continuation(packet, job, progress, start):
    from collections import Counter

    histogram = Counter()
    witnesses = []
    proposals = slices = 0
    baseline = read(job["baseline"])
    with Solver(name=frozen.BACKEND) as solver:
        formula = frozen.Formula(solver, packet, job["widths"])

        def block(witness):
            scan = physical_scan(packet["ciphertext"], witness["deck"], witness["row"],
                                 packet["word_cap"])
            assert scan is not None
            clause = schedule_clause(formula, scan)
            formula.add(clause)
            return tuple(clause)

        for clause in read(job["learned"]):
            formula.add(clause)
        blocked = {block(baseline["witness"])}

        def snapshot(status):
            return dict(status=status, cpu_s=process_time()-start, proposals=proposals, slices=slices,
                        witnesses=witnesses, clause_histogram=dict(histogram),
                        clause_median=frozen.histogram_median(histogram),
                        clause_max=max(histogram, default=None), sat=solver.accum_stats())

        report_at = start
        while (remaining := job["cap"]-(process_time()-start)) > 0 and awake() < job["deadline"]:
            solver.conf_budget(min(frozen.CONFLICT_SLICE, max(1, int(100*remaining))))
            found = solver.solve_limited()
            if found is False:
                return snapshot("unsat")
            if found:
                push, reset, phases = formula.values(solver.get_model())
                proposals += 1
                # Require the actual schedule to agree with the chart before accepting a replay.
                # The frozen first-key search permits an earlier side exit before this check.
                clauses = sorted(set(formula.links(push, reset, phases)))
                if clauses:
                    for clause in clauses:
                        formula.add(clause)
                        histogram[len(clause)] += 1
                else:
                    witness = frozen.checked_proposal(packet, push, reset)
                    assert witness is not None
                    clause = block(witness)
                    assert clause not in blocked
                    blocked.add(clause)
                    witnesses.append(witness)
                    progress(snapshot("progress"))
            else:
                slices += 1
            if process_time() >= report_at:
                progress(snapshot("progress"))
                report_at = process_time()+5
        return snapshot("cap")


def worker(job):
    maximum = ceil(job["cap"])
    resource.setrlimit(resource.RLIMIT_CPU, (maximum, maximum))
    start = process_time()
    output = Path(job["output"])
    packet = read(job["packet"])

    def progress(data):
        write(output, data)

    if "baseline" in job:
        progress(continuation(packet, job, progress, start))
        return
    if job.get("capture"):
        added = []

        class RecordingFormula(frozen.Formula):
            def __init__(self, *args):
                self.recording = False
                super().__init__(*args)
                self.recording = True

            def add(self, clause):
                if self.recording:
                    added.append(clause)
                super().add(clause)

        frozen.Formula = RecordingFormula
    result = frozen.search(packet, job["widths"], job["cap"], job["deadline"], progress, start)
    progress(result)
    if result["status"] == "key" and job.get("capture"):
        write(output.with_name("lazy_clauses.json"), added)
