"""Audit the W359 framing and bisect the unrestricted three-class cutoff menu."""

import argparse
from collections import defaultdict
from time import perf_counter

from audit374 import OLD_GEN, eye_inputs, load_witness, reproduce
from certify import GEN, RESULTS, Meter, cpu, metadata, query
from framing import read, save
from onehot import PHASE_ORDER, replay, restrict_paths, tapes

FLOOR = 25
CEILING = 78
RECEIPT = RESULTS / "eye_search.json"


def signature(rows):
    return tuple((key, tuple(start for start, _ in row)) for key, row in rows.items())


def make_menu(primary, physical):
    ledger = {c: {p: tapes(primary, p, c) for p in PHASE_ORDER} for c in range(FLOOR, CEILING + 1)}
    checked = {c: {p: tapes(physical, p, c, independent=True) for p in PHASE_ORDER}
               for c in range(FLOOR, CEILING + 1)}
    assert ledger == checked
    identities = {c: tuple(signature(checked[c][p]) for p in PHASE_ORDER) for c in checked}
    starts = {pos for rows in checked[FLOOR].values() for row in rows.values() for pos, _ in row
              if FLOOR <= pos <= CEILING}
    eligible = sorted({FLOOR, CEILING} | starts)
    distinct = defaultdict(list)
    for c in eligible:
        distinct[identities[c]].append(c)
    menu = [cutoffs[0] for cutoffs in distinct.values()]
    classes = {
        str(c): [i for i in checked if identities[i] == identities[c]]
        for c in menu
    }
    assert all(identities[c] in distinct for c in identities)
    for p in PHASE_ORDER:
        for i in range(FLOOR, CEILING):
            for key, row in checked[i + 1][p].items():
                assert checked[i][p][key][-len(row):] == row
    return ledger, checked, menu, classes, len(eligible)


def evidence(checked, records, c, p):
    wanted = checked[c][p]
    for row in reversed(records):
        if row["phase"] != p or row["status"] == "UNKNOWN":
            continue
        d = row["cutoff"]
        if wanted == checked[d][p] or (row["status"] == "SAT" and d <= c) or (
            row["status"] == "UNSAT" and d >= c
        ):
            smaller, larger = ((wanted, checked[d][p]) if row["status"] == "SAT"
                               else (checked[d][p], wanted))
            assert all(row and larger[key][-len(row):] == row for key, row in smaller.items())
            return row
    return None


def state(checked, records, c):
    covered = {p: evidence(checked, records, c, p) for p in PHASE_ORDER}
    if any(row and row["status"] == "SAT" for row in covered.values()):
        return "SAT", covered
    if all(row and row["status"] == "UNSAT" for row in covered.values()):
        return "UNSAT", covered
    return "UNKNOWN", covered


def summaries(checked, records, menu):
    return {c: state(checked, records, c)[0] for c in menu}


def source_archive():
    history = read(RESULTS / "historical.json")
    records = [
        {"phase": row["phase"], "cutoff": FLOOR, "status": "UNSAT", "historical": True,
         "formula_sha256": row["formula_sha256"], "proof": row["proof"]}
        for row in history["raw25"]
    ]
    for row in history["late"]:
        if row["complement"] == "SAT":
            stem = f"alignment_late_free_{row['phase']}_{row['cutoff']}"
            path = OLD_GEN / f"{stem}_complement.json"
            assert metadata(path)["sha256"] == row["witness_sha256"]
            records.append({"phase": row["phase"], "cutoff": row["cutoff"],
                            "status": "SAT", "historical": True, "witness": metadata(path)})
    return records


def historical(meter):
    with meter.charge("audit"):
        primary, physical, hashes = eye_inputs()
        result = reproduce(primary, physical, meter)
        result["input_sha256"] = hashes
        result["panels"] = len(physical)
        result["physical_trigrams"] = sum(len(row) for panel in physical for row in panel)
        result["physical_rows"] = sum(map(len, physical))
        save(RESULTS / "historical.json", result)
    print("historical", len(result["raw25"]), "raw-25 proofs,", len(result["late"]),
          "late branch audits", flush=True)


def persist(records, checked, menu, equivalents, eligible, wall, output=RECEIPT):
    states = summaries(checked, records, menu)
    lo = max(c for c, status in states.items() if status == "UNSAT")
    hi = min(c for c, status in states.items() if status == "SAT")
    assert lo < hi and all(states[c] == "UNKNOWN" for c in menu if lo < c < hi)
    result = {"menu": menu, "eligible_before_deduplication": eligible, "equivalent_integer_cutoffs": equivalents,
              "last_checked_unsat": lo, "first_checked_sat": hi, "earliest_integer_if_exact": None,
              "exact": False, "records": records, "status_by_cutoff": states,
              "wall_seconds_this_invocation": perf_counter() - wall}
    lower_status, lower_sources = state(checked, records, lo)
    upper_status, upper_sources = state(checked, records, hi)
    assert lower_status == "UNSAT" and upper_status == "SAT"
    result["last_unsat_sources"] = {p: {"cutoff": row["cutoff"], "historical": row.get("historical", False),
                                      "formula_sha256": row["formula_sha256"]}
                                    for p, row in lower_sources.items()}
    at_upper = next(row for row in upper_sources.values() if row and row["status"] == "SAT")
    result["first_sat_source"] = {"phase": at_upper["phase"], "cutoff": at_upper["cutoff"],
                                  "witness_sha256": at_upper["witness"]["sha256"]}
    save(output, result)
    return result, at_upper


def finish(result, source, checked, meter, output=RECEIPT, witness_name="earliest_replayed"):
    lo, hi, menu = result["last_checked_unsat"], result["first_checked_sat"], result["menu"]
    if menu.index(hi) - menu.index(lo) != 1:
        return
    with meter.charge("audit"):
        p, old = source["phase"], source["cutoff"]
        artifact = source["witness"]
        path = GEN.parent.parent / artifact["path"]
        witness = load_witness(path, artifact["sha256"])
        chart = witness["chart"]
        original = checked[old][p]
        replay(original, chart, witness["states"])
        replayed = restrict_paths(original, checked[hi][p], witness["states"])
        profiles = replay(checked[hi][p], chart, replayed)
        witness_path = GEN / f"{witness_name}.witness.json"
        save(witness_path, {"chart": chart, "states": replayed})
        result.update(exact=True, earliest_integer_if_exact=min(result["equivalent_integer_cutoffs"][str(hi)]),
                      exact_triplets=sum(profiles.values()), exact_rows=len(replayed), exact_profiles=profiles,
                      exact_witness=metadata(witness_path))
        save(output, result)


def search(meter):
    start = cpu()
    wall = perf_counter()
    if not read(RESULTS / "controls.json")["passed"]:
        raise ValueError("the fresh unrestricted plant qualification has not passed")
    with meter.charge("audit"):
        primary, physical, hashes = eye_inputs()
        assert read(RESULTS / "historical.json")["input_sha256"] == hashes
        ledger, checked, menu, equivalents, eligible = make_menu(primary, physical)
    records = read(RECEIPT)["records"] if RECEIPT.exists() else source_archive()
    while meter.left("search") >= 2 and meter.left("audit") >= 2:
        result, upper = persist(records, checked, menu, equivalents, eligible, wall)
        lo, hi = menu.index(result["last_checked_unsat"]), menu.index(result["first_checked_sat"])
        if hi - lo == 1:
            finish(result, upper, checked, meter)
            break
        midpoint = (lo + hi) // 2

        def queried(c, p):
            return any(row["phase"] == p and checked[c][p] == checked[row["cutoff"]][p]
                       for row in records)

        choice = None
        for index in sorted(range(lo + 1, hi), key=lambda i: (abs(i - midpoint), i)):
            c = menu[index]
            phases = [p for p in PHASE_ORDER if not queried(c, p) and evidence(checked, records, c, p) is None]
            if phases:
                choice = c, phases[0]
                break
        if choice is None:
            break
        c, p = choice
        decision = query(ledger[c][p], checked[c][p], f"eye_raw{c:02d}_phase{p}", 105, meter)
        records.append({"phase": p, "cutoff": c, **decision})
        print("eye", c, p, decision["status"], round(decision.get("cpu_seconds", 0), 3),
              "bracket", menu[lo], menu[hi], flush=True)
    else:
        persist(records, checked, menu, equivalents, eligible, wall)
    print("Eye primary CPU seconds", round(cpu() - start, 3), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("historical", "eye"))
    stage = parser.parse_args().stage
    meter = Meter()
    if stage == "historical":
        retention = read(RESULTS / "retained_shuffles.json")
        assert len(retention["records"]) == 2
        meter.add_external_audit("retained_shuffles", retention["audit_cpu"])
        historical(meter)
    else:
        search(meter)
