"""Seal the capped pilot receipts, finish its remaining control and report ranks."""
from pathlib import Path
from time import process_time
import sys

import ew1864_reader as reader
import ew1864_run as trial
from ew1864_resume import configured
from ew1864_runtime import OUT, WORK, begin, checkpoint, remaining
from ft1578_runtime import awake, pin, read, write
from se1731_panel import checked, confirm_pushed
from sw1777_integrity import good_worker
from sw1791_panel import publish


def finish_pilot():
    state = read(OUT / "STAGE2_RESUME_PROTOCOL.json")
    assert confirm_pushed(OUT / "STAGE2_RESUME_PROTOCOL.json")
    assert not (OUT / "STAGE2_DECISIONS.json").exists()
    files = read(OUT / "STAGE2_INPUTS.json")["deck_packets"]
    original = read(OUT / "PROTOCOL.json")
    for spec in original["code"] + original["assets"]:
        checked(spec)
    begin("STAGE2_COMPLETE")
    runner, runtime = configured()
    rows = {}
    cases = {}
    root_bounds = state["earlier_prep_cpu_upper_bounds"]

    def earlier_case(tag):
        if tag not in cases:
            starts = read(WORK / "solve" / f"{tag}.starts.json")
            assert len(starts) == len(runner.STARTS)
            for saved in starts.values():
                checked(saved["proposal"])
                checked(saved["soft"])
            combined = sum(row["timing"]["cpu_seconds"] for row in starts.values())
            cases[tag] = dict(starts=starts, paid=combined+root_bounds[tag], root_cpu=root_bounds[tag])
        return cases[tag]

    def status_row(raw):
        return dict(lower_bound=raw.get("lower_bound"), erasures=raw.get("erasures"),
                    changes=(raw.get("proof") or {}).get("changes"),
                    minimum_proved=raw.get("minimum_proved"),
                    alternative=raw.get("alternative_status"), reader_events=raw.get("events"))

    # The old collector stopped on a near-ceiling wait4 assertion and lost
    # both launch timings. Preserve partial candidate witnesses but award
    # neither an exact-read success nor any further CPU allowance.
    for tag in trial.PILOT:
        case = earlier_case(tag)
        output = WORK / "solve" / f"{tag}.read.json"
        raw = read(output)
        assert raw and not raw["minimum_proved"]
        log = sorted((WORK / "logs").glob(f"{tag}.[0-9]*.log"))[-1]
        allowance = trial.BUDGET - case["paid"]
        rows[tag] = dict(status="MINIMUM_UNRESOLVED" if raw["key"] else "READ_CAP",
                         accepted=False, output=pin(output), starts=len(case["starts"]),
                         proposal_cpu=case["paid"]-case["root_cpu"], root_cpu=case["root_cpu"],
                         exact_cpu=allowance, exact_cpu_is_charge=True, prep_cpu_is_upper_bound=True,
                         interrupted_exact_cpu_upper=state["earlier_exact_cpu_upper_bounds"][tag],
                         recorded_retry_cpu_before_last_scope=raw["cpu_seconds"], log=pin(log),
                         **status_row(raw))
    checkpoint("STAGE2_COLLECTOR_STOP", status="PLANT_BUDGETS_CLOSED", cases=rows,
               cause="After the resumed reader reached its allowance, the frozen collector's final wait4 "
                     "charge exceeded the remaining conservative budget and tripped its assertion before "
                     "logging either exact timing. Charge both plant allowances in full, preserve partial "
                     "snapshots, and award neither acceptance nor another plant launch.",
               decision="Complete the unlaunched wrong-book exact control and then seal all raw decisions. "
                        "The original case and acceptance rules stay in effect.",
               controller=pin(Path(__file__).resolve()))
    publish("Preserve capped W4 pilot attempts and finish its remaining control",
            [OUT / "STAGE2_COLLECTOR_STOP.json", Path(__file__).resolve()])

    shuffled = f"{trial.PILOT[0]}-shuffle"
    shuffled_packet = checked(files[shuffled]["packet"])
    started = process_time()
    cores = reader.constraints(read(shuffled_packet))
    assert not reader.hitting_sets(cores, reader.MAX_ERRORS)
    rows[shuffled] = dict(status="PROVED_KEYLESS", accepted=False, output=None, starts=0,
                          conflict_cores=len(cores), proposal_cpu=0., root_cpu=0.,
                          exact_cpu=process_time()-started,
                          proof="No hitting set of non-frame changes within three")

    tag = f"{trial.PILOT[1]}-wrong-book"
    case = earlier_case(tag)
    packet = checked(files[tag]["packet"])
    output = WORK / "solve" / f"{tag}.read.json"
    assert not output.exists(), "The wrong-book exact worker already started"
    hints = output.with_suffix(".hints.json")
    selected = sorted(case["starts"].values(), key=lambda row: (-row["hits"], row["loss"], row["index"]))
    keys = [read(checked(row["proposal"])) for row in selected]
    write(hints, [{k: row[k] for k in ("q", "T")} for row in keys])
    left = trial.BUDGET - case["paid"]
    wall = awake() + min(2 * left, remaining() - trial.RESERVE)
    job = runtime.worker(tag, "tolerant", left-12, (packet, output, hints, left-15, wall),
                         cpu_ceiling=left-11)
    timing = runtime.wait(job)
    good_worker(timing)
    raw = read(output) or {}
    charged = timing["cpu_seconds"]
    assert case["paid"] + charged <= trial.BUDGET
    accepted = raw.get("status") == "LEGAL_KEY" and raw["minimum_proved"]
    if raw.get("key"):
        assert reader.certify(read(packet), raw["key"]) == raw["proof"]
    status = ("LEGAL_KEY" if accepted else raw.get("status") if timing["status"] == "FINISHED"
              else timing["status"])
    rows[tag] = dict(status=status, accepted=accepted, output=pin(output) if raw else None,
                     starts=len(case["starts"]), proposal_cpu=case["paid"]-case["root_cpu"],
                     root_cpu=case["root_cpu"], exact_cpu=charged, log=timing["log"],
                     prep_cpu_is_upper_bound=True, **status_row(raw))
    checkpoint("STAGE2_DECISIONS", status="SEALED_BEFORE_GRADING", cases=rows)

    grades = {}
    for plant in trial.PILOT:
        path, _ = trial.paths(plant)
        raw = read(checked(rows[plant]["output"]))
        if raw.get("key"):
            assert reader.certify(read(path), raw["key"]) == raw["proof"]
        grades[plant] = trial.grade(plant, rows[plant], plant)
    final = dict(status="PILOT_STOP", recovered=0, plants=len(trial.PILOT),
                 null_accepted=int(accepted), nulls=2, grades=grades, budget_cpu=trial.BUDGET)
    checkpoint("STAGE2", **final)
    checkpoint("STAGE3_GATE", status="GATED", pilot_passes=0, required=2, launches=0)

    diagnostic = {}
    clean_tags = []
    for plant in trial.PILOT:
        _, escrow = trial.paths(plant)
        answer = read(escrow)
        diag = plant + "-clean-rank"
        clean_tags.append(diag)
        write(trial.paths(diag)[0], answer["clean"])
        diagnostic[plant] = dict(corrupt=trial.ranks(cases[plant], answer["planted"]["T"], runner.choose))
    clean_cases = trial.fit(clean_tags, runner, runtime, clean=clean_tags)
    for plant, diag in zip(trial.PILOT, clean_tags, strict=True):
        wanted = read(trial.paths(plant)[1])["planted"]["T"]
        row = diagnostic[plant]
        row["clean"] = trial.ranks(clean_cases[diag], wanted, runner.choose)
        if rows[plant]["status"] == "MINIMUM_UNRESOLVED":
            row["diagnosis"] = ("The reader produced a two-erasure witness but the one-erasure "
                                "scope remained unresolved when the coupled controller stopped")
        elif row["corrupt"]["missing"]:
            row["diagnosis"] = ("Some planted rows were absent from all corrupt menus and "
                                "the capped exact search found no witness")
        else:
            row["diagnosis"] = "The capped exact search found no witness despite covering all planted rows across the menus"
    checkpoint("STAGE2_RANKS", status="COMPLETE", ranks=diagnostic)


if __name__ == "__main__":
    finish_pilot()
