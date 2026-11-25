"""Run the bounded oracle and record the resulting development stage gates."""

from random import Random
import sys

from b83_1757_common import (
    MISSES, OUT, READ_CPU, RESERVE, ROOT, SCRIPT, WORK, awake, begin, checkpoint, grade,
    left, packet_case, path, pin, publish, read, run_worker, setup,
)
from ft1578_runtime import interruptible
from se1731_panel import confirm_pushed


def attempt(label, tag, free, *, full_cpu=False, case=None):
    case = packet_case(tag) if case is None else case
    raw_file = WORK / "runs" / f"{label}.json"
    end = awake() + left() - RESERVE
    # The oracle lets the worker close its snapshot before the kernel timer.
    # A matched development shuffle gets the full kernel allowance.
    internal_horizon = READ_CPU + (7 if full_cpu else 0)
    args = ["hybrid", *(path(case[k]) for k in ("packet", "root", "proposal")),
            raw_file, internal_horizon, end, *free]
    timing = run_worker(label, args, READ_CPU)
    raw = read(raw_file) or {}
    status = raw.get("status", timing["status"]) if timing["status"] == "FINISHED" else timing["status"]
    result = dict(case=tag, label=label, status=status, free=list(free), timing=timing, arms=raw.get("arms", []),
                  promoted_original_rank=raw.get("promoted_original_rank"),
                  output=pin(raw_file) if raw_file.is_file() else None)
    if status == "LEGAL_KEY":
        witness = raw_file.with_suffix(".witness.json")
        from ft1578_runtime import write

        write(witness, raw["key"])
        result["witness"] = pin(witness)
        rated = grade(case, witness)
        result["grade"] = {field: value for field, value in rated.items() if field != "residuals"}
    if timing["status"] == "ERROR":
        print((ROOT / timing["log"]["path"]).read_text(), flush=True)
    return result


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    confirm_pushed(OUT / "STAGE0.json")
    en1, fi1 = (packet_case(tag) for tag in MISSES[:2])
    assert en1["absent"] == [9, 16] and fi1["absent"] == [5]
    # Draw from letters whose actual move was used and whose true row was in
    # the saved menu. This answer-dependent draw belongs only to the oracle control.
    from ds1484_packets import legal_row

    guess, truth, packet = [read(path(en1[k])) for k in ("proposal", "truth", "packet")]
    used = {x for body in truth["plaintext"] for x in body[:-1]}
    eligible = [x for x in sorted(used) if x not in {0, *en1["absent"]}
                and truth["T"][x] in guess["rankings"][x]
                and legal_row(truth["T"][x], x, packet["sites"], packet["n"])]
    extra = Random(1757).sample(eligible, 2)
    plans = [("en1-exact", "en1", (9, 16)), ("fi1-exact", "fi1", (5,)),
             ("fi1-plus12", "fi1", (5, 12)), ("en1-cost", "en1", tuple(sorted((9, 16, *extra))))]
    begin(1, plans=plans, reader_cpu_seconds=READ_CPU,
          code=[pin(path) for path in sorted(SCRIPT.glob("b83_1757_*"))],
          qualification="At least 1,007 correct characters and exact physical replay of all nine messages. "
          "EN1 with the exact absent set and FI1 with the exact absent set must qualify.",
          cost_seed=1757, eligible=eligible)
    outcomes = {}
    for label, tag, free in plans:
        decision = OUT / f"ORACLE_{label}.json"
        if decision.exists():
            outcomes[label] = read(decision)
        else:
            result = attempt(label, tag, free)
            outcomes[label] = checkpoint(decision.stem, **result)
        if outcomes[label]["status"] == "ERROR":
            raise RuntimeError(f"{label} reader error")
    passed = all(outcomes[label].get("grade", {}).get("qualifies", False) for label in ("en1-exact", "fi1-exact"))
    checkpoint("STAGE1", status="PASS" if passed else "DID_NOT_PASS",
               decisions={label: pin(OUT / f"ORACLE_{label}.json") for label in outcomes},
               exact_oracle_pass=passed,
               correct={label: row.get("grade", {}).get("correct") for label, row in outcomes.items()},
               cpu_seconds={label: row["timing"]["cpu_seconds"] for label, row in outcomes.items()},
               witness_status={label: row["status"] for label, row in outcomes.items()})
    files = [OUT / "STAGE1_START.json", OUT / "STAGE1.json", *sorted(OUT.glob("ORACLE_*.json"))]
    publish("Measure the 720-letter free-move oracle ceiling", files)


if __name__ == "__main__":
    setup()
    interruptible()
    {"oracle": stage1}[sys.argv[1]]()
