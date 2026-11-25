"""Route the frozen v6 proposal and baseline to this step's own files."""

from pathlib import Path
from time import process_time

from ft1578_runtime import ROOT, Child, environment, task_info, verify
from jl1751_run import REPORT, WORK, pin, read, sync_write
from jp1746_heldout import V6_RULE


class BaselineCap(Exception):
    pass


class Meter:
    def __init__(self, charged=0):
        self.start = process_time()
        self.children = []
        self.limit = float("inf")
        self.charged = charged

    def total(self):
        return self.charged + process_time() - self.start + sum(child["cpu_seconds"] for child in self.children)

    def remaining(self):
        return self.limit - self.total()


def bind(meter, hard_end):
    import c57_1734_run as runtime
    import c57_1734_study as study
    import l57_1729_run as ladder

    work = ROOT / WORK / "v6"
    for folder in ("runs", "tmp"):
        (work / folder).mkdir(parents=True, exist_ok=True)
    environment(work / "tmp")
    ladder.WORK, ladder.OUT, ladder.TMP, ladder.RUNS = work, ROOT / REPORT, work / "tmp", work / "runs"
    ladder.hard_end = lambda: hard_end
    runtime.WORK, runtime.TMP = work, work / "tmp"

    class MeteredChild(Child):
        def __init__(self, entry, args, log, cap):
            if meter.remaining() < 2:
                raise BaselineCap("Shared plant CPU budget")
            super().__init__("jl1751_v6_worker.py", args, log, cap)

        def poll(self, stop=None):
            if self.result is None and stop is None:
                _rss, consumed, threads = task_info(self.proc.pid)
                if threads > 1:
                    stop = "threads"
                elif consumed is not None and consumed >= meter.remaining() - .5:
                    stop = "time"
            pending = self.result is None
            result = super().poll(stop)
            if result and pending:
                meter.children.append(result.copy())
            return result

    runtime.Child = MeteredChild
    caps = runtime.bind()
    rule = read(V6_RULE)
    for spec in (*rule["code"], rule["memory"], rule["order_library"]):
        verify(spec)
    assert caps == rule["caps"] and rule["variant"] == "reset-suffix-interleave"
    return study, rule, caps


def compare(label, pair, meter, hard_end, cpu_ceiling):
    from hl1712_run import witness

    meter.limit = cpu_ceiling
    study, rule, caps = bind(meter, hard_end)
    tag = f"opened-57-{label}"
    start_cost = meter.total()
    before = len(meter.children)
    selected = None
    try:
        base = study.select(tag, pair, caps, hard_end)
        selected = study.revisions(tag, pair, base, rule, hard_end)
    except (BaselineCap, TimeoutError):
        selected = None
    if selected is None:
        return dict(status="PROPOSAL_CAP", proposal=None, route=None,
                    proposal_cpu_seconds=round(meter.total() - start_cost, 3),
                    search_cpu_seconds=0, worker_calls=len(meter.children) - before), None

    proposal_cost = meter.total() - start_cost
    path = ROOT / verify(selected["proposal"])["path"]
    before_search = meter.total()
    try:
        decision, _ = study.solve(tag, pair, selected, caps, hard_end)
        route, key = witness(decision)
        status = "LEGAL_KEY" if key else decision.get("repair", decision["primary"])["status"]
    except (BaselineCap, TimeoutError):
        # The engine may already have committed its raw decision when repair
        # could not launch. A timeout provides no recovery credit.
        route, key, status = None, None, "CPU_OR_AWAKE_CAP"

    if key:
        witness_path = WORK / "v6" / f"{label}.witness.json"
        sync_write(witness_path, key)
    return dict(status=status, route=route, proposal=pin(path) | dict(path=str(path.relative_to(ROOT))),
                proposal_cpu_seconds=round(proposal_cost, 3),
                search_cpu_seconds=round(meter.total() - before_search, 3),
                worker_calls=len(meter.children) - before,
                peak_sampled_threads=max((r["peak_sampled_threads"] for r in meter.children[before:]), default=0),
                peak_child_rss_bytes=max((r["peak_rss_bytes"] for r in meter.children[before:]), default=0)), key
