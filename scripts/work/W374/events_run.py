"""Qualify the independent event encoding and apply it only at the frontier."""

import argparse
from time import perf_counter

from audit374 import eye_inputs
from certify import GEN, RESULTS, Meter, cpu, query
from events import encode_events, events_base, replay_event_model
from framing import digest, read, save
from onehot import ANCHOR, PHASE_ORDER, tapes
from qualify import finite, tiny_scopes
from search374 import RECEIPT, evidence, finish, make_menu, persist

FORMULATION = {
    "encoder": encode_events,
    "rebuild": events_base,
    "decoder": replay_event_model,
}
OUTPUT = RESULTS / "events_search.json"
QUALIFICATION = RESULTS / "events_qualification.json"
EARLY = RESULTS / "events_early.json"
EARLY_CPU = RESULTS / "events_early_cpu.json"


def qualify(meter):
    starting = cpu()
    with meter.charge("audit"):
        counts = tiny_scopes(**FORMULATION)
        original = read(RESULTS / "tiny.json")
        assert all(counts[k] == original[k] for k in ("scope_checks", "fixed_chart_checks"))
        a, b, d, f = ANCHOR, 0, 1, 2
        hands = ((a, b, a), (a, b, d), (d, f, d), (f, b, a))
        finite(((sum(hands[:3], ()),),), (a, b, d, f), (0,), (0,), counts, **FORMULATION)
        finite(((sum(hands[:2], ()), sum(hands[2:], ())),), (a, b, d, f), (0,), (0,), counts, **FORMULATION)
        finite(((sum((*hands, (a, f, a)), ()),),), (a, b, d, f), (0,), (0,), counts, **FORMULATION)
        controls = read(RESULTS / "controls.json")["packets"][:3]
    rows = []
    for case in controls:
        seed, phase = case["seed"], case["phase"]
        path = GEN / f"controls_{seed}.json"
        assert case["control"]["sha256"] == digest(path)
        fixture = read(path)["plant"]
        result = query(tapes(fixture, phase, 25), tapes(fixture, phase, 25, independent=True),
                       f"events_plant_{seed}", 35, meter, **FORMULATION)
        rows.append({"seed": seed, "phase": phase, **result})
        print("event qualification", seed, phase, result["status"], flush=True)
    total = cpu() - starting
    output = {"tiny": counts, "plants": rows, "passed": all(r["status"] == "SAT" for r in rows),
              "cpu_seconds": total}
    save(QUALIFICATION, output)



def early():
    start = cpu()
    meter = Meter(EARLY_CPU)
    audited = read(RESULTS / "incremental_audit.json")["candidates"]
    assert len(audited) == 2
    if all(r["status"] == "UNSAT" for r in audited):
        slate = [(62, 0)]
    else:
        direct = read(RECEIPT)
        assert any(r["cutoff"] == 64 and r["phase"] == 2 and r["status"] == "SAT" for r in direct["records"])
        assert direct["menu"][direct["menu"].index(64) - 1] == 63
        slate = [(63, p) for p in PHASE_ORDER]
    qualify(meter)
    if not read(QUALIFICATION)["passed"]:
        return
    with meter.charge("audit"):
        main, physical, _ = eye_inputs()
    attempts = []
    for c, p in slate:
        left = 360 - (cpu() - start)
        if left < 6:
            break
        s = min(85, left * 0.6)
        a = min(70, left - s - 2)
        row = query(tapes(main, p, c), tapes(physical, p, c, independent=True),
                    f"eye_events_raw{c:02d}_phase{p}_early", s, meter,
                    proof_limit=a, retain=True, **FORMULATION)
        attempts.append({"encoding": "events", "cutoff": c, "phase": p, **row})
        save(EARLY, {"attempts": attempts, "total_cpu_seconds": cpu() - start})
        print("early event eye", c, p, row["status"], round(row["cpu_seconds"], 3), flush=True)
        if row["status"] == "SAT":
            break


def search(meter):
    start = cpu()
    wall = perf_counter()
    qualification = read(QUALIFICATION)
    assert qualification["passed"]
    if EARLY_CPU.exists():
        extra = read(EARLY_CPU)
        for category in ("search", "audit"):
            meter.add_external("early_events", extra[category], category)
    direct = read(RECEIPT)
    trimmed = RESULTS / "trim_search.json"
    base = read(trimmed) if trimmed.exists() else direct
    with meter.charge("audit"):
        main, physical, _ = eye_inputs()
        ledger, checked, menu, equivalents, eligible = make_menu(main, physical)
        assert base["menu"] == menu and base["equivalent_integer_cutoffs"] == equivalents
    records = list(base["records"])
    for stage in ("resume", "tail"):
        resumed = RESULTS / f"{stage}_audit.json"
        if resumed.exists():
            meter.add_external_audit(f"incremental_{stage}", read(RESULTS / f"{stage}_cpu.json")["audit"])
            records.extend(row for row in read(resumed)["candidates"] if row["status"] == "UNSAT")
    attempts = list(read(EARLY)["attempts"]) if EARLY.exists() else []
    records.extend(attempts)
    early_query_cpu = sum(row["cpu_seconds"] for row in attempts)
    if base["exact"]:
        p = base["first_sat_source"]["phase"]
        fixed = [(base["first_checked_sat"], p), (base["last_checked_unsat"], p)]
    else:
        fixed = []
    output, chosen = persist(records, checked, menu, equivalents, eligible, wall, OUTPUT)
    while True:
        allowance = min(600 - qualification["cpu_seconds"] - early_query_cpu - (cpu() - start),
                        meter.left("audit") - 25)
        if allowance < 8 or meter.left("search") < 2:
            break
        if base["exact"]:
            if not fixed:
                break
            c, p = fixed.pop(0)
            if any(row["phase"] == p and checked[c][p] == checked[row["cutoff"]][p] for row in attempts):
                continue
        else:
            lo, hi = menu.index(output["last_checked_unsat"]), menu.index(output["first_checked_sat"])
            if hi - lo == 1:
                break
            middle = (lo + hi) // 2

            def tried(cutoff, phase):
                return any(row["phase"] == phase and checked[row["cutoff"]][phase] == checked[cutoff][phase]
                           for row in attempts)

            choices = [(menu[i], p) for i in sorted(range(lo + 1, hi), key=lambda i: (abs(i - middle), i))
                       for p in PHASE_ORDER if not tried(menu[i], p) and evidence(checked, records, menu[i], p) is None]
            if not choices:
                break
            c, p = choices[0]
        s = min(85, allowance * 0.62)
        a = min(70, allowance - s - 2)
        row = query(ledger[c][p], checked[c][p], f"eye_events_raw{c:02d}_phase{p}",
                    s, meter, proof_limit=a, retain=True, **FORMULATION)
        result = {"encoding": "events", "cutoff": c, "phase": p, **row}
        records.append(result)
        attempts.append(result)
        output, chosen = persist(records, checked, menu, equivalents, eligible, wall, OUTPUT)
        print("event eye", c, p, row["status"], round(row["cpu_seconds"], 3), flush=True)
    finish(output, chosen, checked, meter, OUTPUT, "earliest_events")
    final = read(OUTPUT)
    final["event_queries"] = len(attempts)
    final["event_stage_cpu"] = cpu() - start + qualification["cpu_seconds"] + early_query_cpu
    final["primary_bracket"] = [direct["last_checked_unsat"], direct["first_checked_sat"]]
    save(OUTPUT, final)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "early", "eye"))
    stage = parser.parse_args().stage
    if stage == "early":
        early()
    elif stage == "qualify":
        qualify(Meter())
    else:
        search(Meter())
