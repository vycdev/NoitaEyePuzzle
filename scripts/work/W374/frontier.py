"""Audit the reported cutoff using direct cell geometry and MiniSat unit propagation."""

import csv
from collections import Counter

from audit374 import OLD_GEN, load_witness
from certify import GEN, RESULTS, ROOT, Meter, cpu, sha_formula
from decision import independent_cnf, projection
from events import encode_events, events_base
from framing import DERIVED, NAMES, RESULTS as OLD_RESULTS, digest, read, save
from onehot import ANCHOR, LABELS, PHASE_ORDER, clause_set, encode, independent_base, tapes
from incremental_rup import verify


def cells():
    ledger = read(DERIVED / "messages.json")["messages"]
    csv_rows = {name: [] for name in NAMES}
    with (DERIVED / "trigrams.csv").open(newline="") as handle:
        for record in csv.DictReader(handle):
            csv_rows[record["message"]].append(record)
    packet = []
    for name in NAMES:
        eye_rows = ledger[name]["rows"]
        boundaries = []
        used = set()
        csv_input = iter(csv_rows[name])
        position = 0
        for y in range(0, len(eye_rows), 2):
            a, b = eye_rows[y:y + 2]
            word = []
            for x in range(0, max(len(a), len(b)), 3):
                triangles = []
                if x + 1 < len(a) and x < len(b):
                    triangles.append(("up", ((y, x), (y, x + 1), (y + 1, x))))
                if x + 2 < len(a) and x + 2 < len(b):
                    triangles.append(("down", ((y + 1, x + 2), (y + 1, x + 1), (y, x + 2))))
                for orientation, triangle in triangles:
                    assert not used.intersection(triangle)
                    used.update(triangle)
                    digit = "".join(str(eye_rows[row][col]) for row, col in triangle)
                    value = int(digit, 5)
                    record = next(csv_input)
                    assert (record["digits_base5"], int(record["value"]), record["type"]) == (
                        digit, value, orientation)
                    assert (int(record["row_pair"]), int(record["index"])) == (y // 2, position)
                    assert value == ledger[name]["values"][position]
                    position += 1
                    word.append(value)
            boundaries.append(tuple(word))
        assert next(csv_input, None) is None
        assert position == len(ledger[name]["values"]) and len(used) == sum(map(len, eye_rows))
        packet.append(tuple(boundaries))
    return tuple(packet)


def direct(packet, phase, cutoff):
    result = {}
    for p, panel in enumerate(packet):
        cursor = 0
        for r, word in enumerate(panel):
            row = []
            for raw in range(max(cursor, cutoff), cursor + len(word) - 2):
                j = raw - cursor
                if j % 3 == phase:
                    row.append((raw, (word[j], word[j + 1], word[j + 2])))
            if row:
                result[f"{p}:{r}"] = tuple(row)
            cursor += len(word)
    return result


def prefix_witness(rows, witness):
    chart, paths = witness["chart"], witness["states"]
    assert set(chart) == set(LABELS) and chart[ANCHOR] == 0 and set(chart.values()) == {0, 1, 2}
    assert set(rows) == set(paths)
    counts = Counter()
    for key, row in rows.items():
        path = paths[key]
        assert len(path) == len(row) + 1
        assert set(path) <= {0, 1, 2}
        initial = [int(c == path[0]) for c in range(3)]
        totals = Counter()
        for length, ((_, word), expected) in enumerate(zip(row, path[1:], strict=True), start=1):
            totals.update(chart[g] for g in word)
            after = [initial[c] - (totals[c] - length) for c in range(3)]
            assert after == [int(c == expected) for c in range(3)]
            counts["prefixes"] += 1
    return dict(counts)



def binary_lower(packet, cutoff):
    kept = []
    for phase in sorted(PHASE_ORDER):
        stem = f"alignment_late_free_{phase}_52"
        prior = read(OLD_RESULTS / f"{stem}.json")
        binary = load_witness(OLD_GEN / f"{stem}_projection.json", prior["projection"]["witness_sha256"])
        members = set(binary["members"])
        assert ANCHOR in members
        original = direct(packet, phase, 52)
        current = direct(packet, phase, cutoff)
        total = 0
        for key, row in current.items():
            assert original[key][-len(row):] == row
            path = binary["states"][key][-(len(row) + 1):]
            assert len(path) == len(row) + 1 and set(path) <= {0, 1}
            balance = 0
            for (_, triple), state in zip(row, path[1:], strict=True):
                balance += sum(g in members for g in triple) - 1
                assert path[0] - balance == state
                total += 1
        kept.append({"phase": phase, "triplets": total, "members": len(members)})
    return kept


def build_proof_base(packet, record, needed):
    phase, cutoff = record["phase"], record["cutoff"]
    rows = direct(packet, phase, cutoff)
    assert rows == tapes(packet, phase, cutoff, independent=True)
    lo_rows = direct(packet, phase, needed)
    assert all(lo_rows[key][-len(row):] == row for key, row in rows.items())
    historical = record.get("historical", False)
    if historical:
        original, n, *_ = projection(rows)
        other, m = independent_cnf(rows)
        packed = OLD_GEN / f"eye_free_{phase}.rup.gz"
        wanted = record["proof"]["sha256"]
    else:
        encoder, independent = ((encode_events, events_base) if record.get("encoding") == "events"
                                else (encode, independent_base))
        original, n, *_ = encoder(rows)
        other, m = independent(rows)
        packed = ROOT / record["proof"]["path"]
        assert packed.parent == GEN
        wanted = record["proof"]["sha256"]
    assert n == m and clause_set(original) == clause_set(other)
    assert sha_formula(original) == record["formula_sha256"] and digest(packed) == wanted
    previous = record["proof"] if historical else record["replay"]
    details = {"phase": phase, "source_cutoff": cutoff, "covered_cutoff": needed,
               "formula_sha256": record["formula_sha256"], "proof_sha256": wanted}
    return packed, other, m, previous["additions"], details


def main():
    report = read(RESULTS / "eye_search.json")
    for name in ("trim_search.json", "events_search.json"):
        path = RESULTS / name
        if path.exists():
            other = read(path)
            if (other["last_checked_unsat"] >= report["last_checked_unsat"]
                    and other["first_checked_sat"] <= report["first_checked_sat"]
                    and len(other["records"]) >= len(report["records"])):
                report = other
    target = RESULTS / "frontier.json"
    assert not target.exists()
    meter = Meter()
    start = cpu()
    with meter.charge("audit"):
        packet = cells()
        known = read(RESULTS / "historical.json")
        assert sum(len(row) for panel in packet for row in panel) == known["physical_trigrams"]
        assert all(digest(DERIVED / name) == sha for name, sha in known["input_sha256"].items())
        groups = {}
        geometry = {phase: {} for phase in PHASE_ORDER}
        integer_cutoffs = range(25, 79)
        for cutoff in integer_cutoffs:
            for phase in PHASE_ORDER:
                rows = direct(packet, phase, cutoff)
                assert rows == tapes(packet, phase, cutoff, independent=True)
                geometry[phase][cutoff] = rows
            vector = tuple(tuple(geometry[phase][cutoff].items()) for phase in PHASE_ORDER)
            groups.setdefault(vector, []).append(cutoff)
        assert sorted(groups.values()) == sorted(report["equivalent_integer_cutoffs"].values())
        phase_bounds = {}
        for phase in PHASE_ORDER:
            positive = [r["cutoff"] for r in report["records"] if r["phase"] == phase and r["status"] == "SAT"]
            negative = [r["cutoff"] for r in report["records"] if r["phase"] == phase and r["status"] == "UNSAT"]
            frames = geometry[phase]
            for upper in positive:
                for lower in negative:
                    assert lower < upper and frames[lower] != frames[upper]
            latest_negative = max((i for i in integer_cutoffs if any(i <= c or frames[i] == frames[c]
                                                                    for c in negative)), default=None)
            earliest_positive = min((i for i in integer_cutoffs if any(i >= c or frames[i] == frames[c]
                                                                      for c in positive)), default=None)
            phase_bounds[phase] = {"latest_negative": latest_negative, "earliest_positive": earliest_positive}
        hi = report["first_checked_sat"]
        source = report["first_sat_source"]
        upper_row = next(row for row in report["records"] if (row["phase"], row["cutoff"]) == (
            source["phase"], source["cutoff"]) and row["status"] == "SAT")
        witness = load_witness(ROOT / upper_row["witness"]["path"], source["witness_sha256"])
        original = direct(packet, source["phase"], source["cutoff"])
        current = direct(packet, source["phase"], hi)
        assert all(original[key][-len(row):] == row for key, row in current.items())
        witness["states"] = {key: witness["states"][key][-(len(row) + 1):] for key, row in current.items()}
        prefixes = prefix_witness(current, witness)
        compact = RESULTS / "upper_witness.json"
        save(compact, {"phase": source["phase"], "cutoff": hi, **witness})
        lo = report["last_checked_unsat"]
        result = {"cutoff_bounds": [lo, hi], "physical_trigrams": known["physical_trigrams"],
                  "integer_cutoffs": 54, "phase_bounds": phase_bounds, "bounds_verified": False, "upper": prefixes,
                  "compact_witness_sha256": digest(compact), "lower": [],
                  "binary_lower": binary_lower(packet, lo) if lo >= 52 else []}
        formulas = []
        for p, source in report["last_unsat_sources"].items():
            row = next(r for r in report["records"] if r["phase"] == int(p) and r["cutoff"] == source["cutoff"]
                       and r["status"] == "UNSAT" and r["formula_sha256"] == source["formula_sha256"])
            formulas.append(build_proof_base(packet, row, lo))
        result["lower_bases_verified"] = len(formulas)
        save(target, result)
    for path, clauses, top, witnessed, details in sorted(formulas, key=lambda group: group[0].stat().st_size):
        with meter.charge("audit"):
            allowance = min(60, 180 - (cpu() - start), meter.left("audit") - 1.5)
            if allowance < 0.1:
                result["lower"].append({**details, "status": "UNKNOWN", "reason": "audit allowance"})
                continue
            checked = verify(clauses, top, path, allowance)
            if checked["status"] == "UNSAT":
                assert checked["additions"] == witnessed
            result["lower"].append({**details, **checked})
            save(target, result)
            print("frontier", details["phase"], lo, checked["status"], flush=True)
    result["bounds_verified"] = len(result["lower"]) == 3 and all(
        row["status"] == "UNSAT" for row in result["lower"])
    result["cpu_seconds"] = cpu() - start
    save(target, result)


if __name__ == "__main__":
    main()
