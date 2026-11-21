"""Bind the sealed cohort, tie files, and job program into the published protocol."""
from pathlib import Path

from bg1565_pins import PINS
from bg1565_prepare import COHORT, PLAN, PREFREEZE, PROTOCOL
from bg1565_runtime import OUT, ROOT, SOLVER, copy_pin, local_pin, setup, stage, write
from sc1409_replay_io import read


def publish():
    stage("STAGE2_START", status="RUNNING")
    assert not PLAN.exists() and not PROTOCOL.exists()
    cohort = read(COHORT)
    freeze = read(PREFREEZE)
    assert cohort["prefreeze"] == local_pin(PREFREEZE)
    wrapper = Path("scripts/bg1565_worker.py")
    engine = copy_pin(local_pin(ROOT / wrapper), ROOT / wrapper, SOLVER / wrapper)
    program = [local_pin(path) for path in sorted((ROOT / "scripts").glob("bg1565_*.py"))]
    write(PROTOCOL, dict(prefreeze=local_pin(PREFREEZE), pins=local_pin(PINS), cohort=local_pin(COHORT),
                         arm=freeze["arm"], rule=freeze["rule"], checks=freeze["checks"], engine=engine,
                         batches=cohort["batches"], timing_thresholds_awake=freeze["timing_thresholds_awake"],
                         program=program))
    tie_rows = []
    for label, spec in cohort["cells"].items():
        if spec["ties"]:
            tie_rows.append(f"| {label.upper()} | `{spec['ties']['sha256']}` |")
    tables = "\n".join(tie_rows)
    eligibility = read(OUT / "STAGE1.json")["status"]
    PLAN.write_text(f"""# BLINDGATE360 frozen synthetic protocol

Use four distinct public prose roots drawn once each, two English and two Finnish. Each uses the 1554 L1249 generator with the nine Eye-geometry lengths, shared openings, 18 copy windows, floor readers, and 29 cards. Supply 360 letters as prefixes of lengths 34, 36, 42, 35, 48, 43, 41, 41, and 40. The plant keys must pass both formulas before launch. The cohort and evaluator secrets were committed by hash before recovery. Supplied-key eligibility is **{eligibility}**. [Pre-draw freeze](PREFREEZE.json) · [Cohort](COHORT.json) · [Sources](SOURCE_RESERVATION.json)

For the tied arm and each shuffle, detect windows and derive ties independently using ciphertext only, the frozen background geometry, the deterministic 1558 minimum-repair list capped at 5,000 entries, and the 1554 four-cell trim. The untied arm appends zero copy clauses. Within each root, both arms receive the same packet and prefix domains. The four shared controls shuffle the suffix in each body separately, preserve its multiset, the nominal prefix and background cells, and avoid adjacent equal cards. Use their tied formulas for both verdicts.

| Cell | Tie file SHA-256 |
|---|---|
{tables}

Run EN0, EN1, FI0, and FI1 in that order. Launch each root's tied arm then its untied arm as a concurrent pair. Wait for both arms before advancing. Give each root run 7,200 awake seconds. Run the four shuffles afterward in two consecutive pairs in the same order at 4,200 awake seconds each. Use the single frozen 1549 E+P construction order, CaDiCaL seed 1409, the pinned scoring tables and C1 selector, and the 1544 collection window of up to 400 distinct legal texts, with the 0.8-second snapshot reserve and no post-certificate tail. Use one thread per child, a 4 GiB watchdog and at least 6 GiB free at every launch. [Pins](PINS.json) · [Machine-readable protocol](PROTOCOL.json)

**BLIND360-PASS** requires at least three of four tied C1 picks with 1,007 or more of the 1,027 letters correct, zero wrong picks, and four silent or UNSAT shuffles. **UNTIED360-PASS** has the same rule on the four untied roots and the same tied shuffles. Replay the supplied and selected legal keys independently against all nine messages, including their prefix and the chosen arm's constraints. Exact matching ciphertext for both keys certifies each residual. A selected root below 1,007 or any shuffle pick counts as wrong. A silent shuffle returns an eligible solver snapshot, has C1 abstain, and has no admitted text at or above the four-gram floor of −2.46. A cap with no snapshot fails. A capped root with no certificate also fails.

Report the first admitted certificate's awake and process CPU seconds, and whether it came under 1,200, 3,600, or 7,200 awake seconds. Capture CPU time as the engine first writes the legal certificate. A root miss with no certificate is a wall. A miss with legal texts is a muddle. Report TIES-HELP or TIES-HURT for a one-arm hit, and EVEN when the two outcomes agree. Use the sign of the hit-count difference for the overall label. These diagnostics carry no grading weight.

Checkpoint after every cell and at least every minute while active. On restart, keep completed cells and charge incomplete attempts against their own budget before restarting their search. Keep their snapshots in the attempt records. Apply C1 to the completed attempt's admitted pool and include charged prior time in its first-certificate timing. CPU is left unknown if an abandoned attempt could not be reaped. Seal all 12 completion receipts, pools and decisions before the evaluator opens any answer. The opened rehearsal uses 1558 EN0 at 600 seconds per arm, followed by a 60-second opened shuffle used to exercise restart after pair completion. Run the job with `LONGJOB_WORKERS=2` and `~/eyeloop/venv/bin/python -B scripts/bg1565_job.py --resume`.
""")
    stage("STAGE2", status="FROZEN", plan=local_pin(PLAN), protocol=local_pin(PROTOCOL),
          tie_files=len(tie_rows), eligibility=eligibility)


if __name__ == "__main__":
    setup()
    publish()
