"""Split the remaining two-reader L1249 check by clockwise reader distance."""
from collections import Counter
from pathlib import Path

from cl1479_focus import SELF as FOCUS
from cl1479_model import L1249
import cl1479_run as runner

SOURCE = Path(__file__).resolve()
CAP = 60


def run():
    baseline = runner.OUT/"STAGE2.json"
    controls = runner.OUT/"STAGE2_FOCUS_CONTROLS.json"
    assert runner.read(controls)["version"] == runner.pin(FOCUS)
    remaining = [r for r in runner.read(baseline)["cases"] if r["cohort"] == "S3"
                 and r["arms"][L1249]["minimum"] is None and r["arms"][L1249]["lower"] == 2]
    assert len(remaining) == 1
    label = remaining[0]["id"]
    payload = runner.read(runner.WORK/"jobs"/f"size_{label}_{L1249}_2_0.input.json")
    glyphs, n = payload["copies"][0], payload["n"]
    # A return gap matching the reader spacing can be satisfied solely by
    # advance, making it an economical choice to try early.
    counts = Counter(t-s for t,g in enumerate(glyphs) for s in range(t) if glyphs[s] == g)
    plan = sorted(range(1,n),key=lambda d:(-counts[d]-counts[n-d], min(d,n-d), d))
    jobs = [(f"shard_{d}",dict(glyphs=glyphs,n=n,profile="focus",distance=d,
                             synthetic=False)) for d in plan]
    runner.SCRIPT = FOCUS
    runner.clock("stage2_shards_before", options=len(plan), child_cap=CAP)
    verdict = "TIMEOUT"
    tried = {}
    stream = runner.batch(jobs,job_cap=CAP,workers=1)
    try:
        for name,result in stream:
            distance = int(name.rsplit("_",1)[1])
            tried[distance] = result
            if result["verdict"] == "SAT":
                verdict = "SAT"
            elif len(tried) == len(plan) and all(
                    x["verdict"] == "SUBSET_UNSAT" for x in tried.values()):
                verdict = "UNSAT"
            runner.write(runner.OUT/"STAGE2_SHARDS.json",dict(case=label,branch_order=plan,
                         tried=tried,verdict=verdict,version=runner.pin(SOURCE),
                         solver=runner.pin(FOCUS),baseline=runner.pin(baseline),
                         controls=runner.pin(controls)))
            if verdict in ("SAT","UNSAT"):
                break
    finally:
        stream.close()
    runner.clock("stage2_shards_after", checked=len(tried), verdict=verdict)


if __name__ == "__main__":
    run()
