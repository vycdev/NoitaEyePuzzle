"""Audit sealed W298 results by direct bounds, proof replay and literal emissions."""

from collections import Counter, deque
from itertools import pairwise, product
from time import perf_counter
import argparse

from fixtures import (
    ANCHOR, CHOICES, E2, GENERATED, LABELS, MENU, PHASES, RESULTS, TRIM, W1,
    check_bodies, digest, dump, init, paired_negative, planted_packet, prior, read, split, utc,
)
from models import branch_menu, branch_name, projection
from proof_audit import root_unit_conflict
from split_reset import formula_hash


def frames(bodies, choices=CHOICES, trim=TRIM):
    return [tuple((phase, [body[i:i + 3] for i in range(trim + phase, len(body) - 2, 3)])
                  for phase in options)
            for body, options in zip(bodies, choices, strict=True)]


def bands(counts):
    position = low = high = 0
    for value in counts:
        position += 1 - value
        low, high = min(low, position), max(high, position)
    return low, high


def states(counts):
    for entry in (0, 1):
        state = entry
        for count in counts:
            state += 1 - count
            if state not in (0, 1):
                break
        else:
            return True
    return False


def cut_options(counts):
    cuts = [None] if states(counts) else []
    cuts.extend(i for i in range(1, len(counts)) if states(counts[:i]) and states(counts[i:]))
    return cuts


def segments(items, cut):
    if cut is None:
        return (items,)
    if not 1 <= cut < len(items):
        raise ValueError("non-interior physical cut")
    return items[:cut], items[cut:]


def physical_rules(formula, method, branch):
    if method == "baseline":
        return split.independent_branch_clauses(formula.panels[W1], branch)
    return [(tape.gate,) for i, phase in zip((W1, E2), branch, strict=True)
            for tape in formula.panels[i] if tape.phase == phase and tape.gate is not None]


def chart_for(witness, labels, anchor, classes):
    chart = dict(witness["chart"])
    if len(witness["chart"]) != len(labels) or set(chart) != set(labels) or chart[anchor] != 0:
        raise ValueError("witness did not cover all labels and anchor exactly")
    if classes == 3 and set(chart.values()) != set(PHASES):
        raise ValueError("full witness lacks three nonempty classes")
    if classes == 1 and not set(chart.values()) <= {0, -1}:
        raise ValueError("invalid binary witness")
    return chart


def scope(witness, tape, method, branch):
    phases, cuts = witness["phases"], witness["cuts"]
    if method == "two_phase":
        if (phases[W1], phases[E2]) != branch:
            raise ValueError("two-phase witness out of branch")
    elif method == "baseline":
        cut = cuts[W1]
        size = len(dict(tape[W1])[phases[W1]])
        half = "none" if cut is None else ("early" if 2 * cut <= size else "late")
        if phases[W1] != branch.phase or half != branch.kind:
            raise ValueError("carry witness out of cut-half branch")


def binary(witness, tapes, method=None, branch=None, labels=LABELS, anchor=ANCHOR):
    scope(witness, tapes, method, branch)
    chart = chart_for(witness, labels, anchor, classes=1)
    cuts, admitted = 0, []
    for panel, phase, cut in zip(tapes, witness["phases"], witness["cuts"], strict=True):
        counts = [sum(chart[g] == 0 for g in triple) for triple in dict(panel)[phase]]
        for run in segments(counts, cut):
            lo, hi = bands(run)
            if hi - lo > 1 or not states(run):
                raise ValueError("projected witness failed the independent entering-state check")
        options = cut_options(counts)
        if cut not in options:
            raise ValueError("projected cut falls out of the replay menu")
        cuts += cut is not None
        admitted.append(options)
    return {"selected_cuts": cuts, "legal_cuts": admitted}


def emitted_segment(triples, chart):
    profiles = [tuple(sum(chart[g] == c for g in triple) for c in PHASES) for triple in triples]
    last_missing = None
    nonneutral = neutral = 0
    for profile in profiles:
        if profile == (1, 1, 1):
            neutral += 1
            continue
        if sorted(profile) != [0, 1, 2]:
            raise ValueError("illegal three-class triplet")
        incoming, outgoing = profile.index(2), profile.index(0)
        if last_missing is not None and incoming != last_missing:
            raise ValueError("nonneutral triplets disagree across continuous carry")
        last_missing = outgoing
        nonneutral += 1

    for entry in PHASES:
        path = [entry]
        for profile in profiles:
            before = path[-1]
            next_state = [int(c == before) + 1 - profile[c] for c in PHASES]
            if sorted(next_state) != [0, 0, 1]:
                break
            path.append(next_state.index(1))
        else:
            break
    else:
        raise ValueError("no one-hot entering state")

    for triple, (before, after) in zip(triples, pairwise(path), strict=True):
        counts = [1 + (c == before) - (c == after) for c in PHASES]
        pools = [deque(g for g in triple if chart[g] == c) for c in PHASES]
        colors = [chart[g] for g in triple]
        if counts != list(map(len, pools)):
            raise ValueError("one-hot state edge did not emit the registered class counts")
        output = [pools[c].popleft() for c in colors]
        if output != list(triple) or any(pools):
            raise ValueError("ordered label re-emission disagreed")
    return {"entry": path[0], "exit": path[-1], "emitted": 3 * len(triples),
            "neutral": neutral, "nonneutral": nonneutral}


def full(witness, tapes, method=None, branch=None, labels=LABELS, anchor=ANCHOR):
    scope(witness, tapes, method, branch)
    chart = chart_for(witness, labels, anchor, classes=3)
    records = []
    for panel, phase, cut in zip(tapes, witness["phases"], witness["cuts"], strict=True):
        triplets = dict(panel)[phase]
        records.append([emitted_segment(run, chart) for run in segments(triplets, cut)])
    return {"emitted": sum(record["emitted"] for panel in records for record in panel),
            "neutral": sum(record["neutral"] for panel in records for record in panel),
            "nonneutral": sum(record["nonneutral"] for panel in records for record in panel)}


def direct_negative(tape):
    """Prove an impossible E1 window by all local binary charts and all cuts."""
    for width in (6, 12):
        for first in range(len(tape) - width + 1):
            window = tape[first:first + width]
            labels = sorted({g for triple in window for g in triple})
            if len(labels) > 4:
                continue
            checked = 0
            for bits in product((0, 1), repeat=len(labels)):
                membership = dict(zip(labels, bits, strict=True))
                counts = [sum(membership[g] for g in triple) for triple in window]
                options = cut_options(counts)
                if options:
                    break
                checked += 1
            else:
                return {"triplets": [first, first + width], "local_labels": labels,
                        "local_charts": checked, "cut_attempts": checked * width}
    return None


def replay_proof(clauses, top, row, allowance=6):
    if row["formula_sha256"] != formula_hash(clauses):
        raise ValueError("projection formula failed independent reconstruction")
    proof = row["proof"]
    path = GENERATED / "proofs" / proof["file"]
    if digest(path) != proof["sha256"] or path.stat().st_size != proof["bytes"]:
        raise ValueError("sealed proof bytes changed")
    try:
        replay = prior.check_rup(clauses, top, path, allowance)
    except ValueError as exc:
        if root_unit_conflict(clauses):
            replay = {"status": "UNSAT", "method": "independent root units"}
        else:
            replay = {"status": "UNKNOWN", "error": str(exc)}
    return replay


def audit_row(packet, method, row):
    started = perf_counter()
    tapes = frames(packet["bodies"])
    if tapes != prior.make_tapes(packet["bodies"], CHOICES):
        raise ValueError("independently sliced tapes differ")
    model = projection(tapes, method)
    menu = branch_menu(method)
    replayed, found = [], {}
    for branch, response in zip(menu, row["projection"], strict=True):
        name = branch_name(branch)
        if name != response["branch"]:
            raise ValueError("sealed branch order differs")
        found[name] = branch
        item = {"branch": name, "status": response["status"]}
        if item["status"] == "SAT":
            item["check"] = binary(response["witness"], tapes, method, branch)
        if item["status"] == "UNSAT_CANDIDATE":
            clauses = [*model.clauses, *physical_rules(model, method, branch)]
            item["check"] = replay_proof(clauses, model.size, response)
            item["status"] = item["check"]["status"]
        replayed.append(item)

    status, physical, emission = "UNKNOWN", None, None
    if row["full"]:
        picked = row["full"]
        emission = full(picked["witness"], tapes, method, found[picked["branch"]])
        status = "SAT"
    if all(item["status"] == "UNSAT" for item in replayed):
        physical = direct_negative(dict(tapes[0])[0])
        if physical is not None:
            if status == "SAT":
                raise ValueError("full witness contradicts certified projections")
            status = "UNSAT"
    if row["packet_deadline_exceeded"]:
        status = "UNKNOWN"
    return {"id": row["id"], "status": status, "projections": replayed, "bound": physical,
            "emission": emission, "audit_wall": perf_counter() - started}


def audit():
    init()
    path = GENERATED / "packets.json"
    commitment = read(GENERATED / "commitment.json")
    if commitment["packets_sha256"] != digest(path):
        raise ValueError("input packet changed")
    packets = {p["id"]: p for p in read(path)}
    states_by_method = {}
    for method in MENU:
        raw = GENERATED / f"{method}.json"
        seal = read(GENERATED / f"{method}_seal.json")
        state = read(raw)
        if digest(raw) != seal["sha256"] or {r["id"] for r in state["rows"]} != set(packets):
            raise ValueError("method seal does not cover the full cohort")
        states_by_method[method] = state
    for method, state in states_by_method.items():
        rows = [audit_row(packets[row["id"]], method, row) for row in state["rows"]]
        output = GENERATED / f"{method}_audit.json"
        dump(output, {"rows": rows, "audit_sealed_utc": utc(),
                      "raw_sha256": digest(GENERATED / f"{method}.json")})
        dump(GENERATED / f"{method}_audit_seal.json", {"sha256": digest(output), "rows": len(rows)})
        print(method, Counter(row["status"] for row in rows), flush=True)


def reveal():
    init()
    states_by_method = {}
    for method in MENU:
        path = GENERATED / f"{method}_audit.json"
        audit_seal = read(GENERATED / f"{method}_audit_seal.json")
        if digest(path) != audit_seal["sha256"]:
            raise ValueError("method audit changed after seal")
        raw_path = GENERATED / f"{method}.json"
        audit_result = read(path)
        if audit_result["raw_sha256"] != digest(raw_path):
            raise ValueError("method raw grades do not match method audit")
        states_by_method[method] = (read(raw_path), audit_result)
    commitment = read(GENERATED / "commitment.json")
    path = GENERATED / "evaluator" / "answers.json"
    if digest(path) != commitment["answers_sha256"]:
        raise ValueError("evaluator answers changed")
    answer = read(path)
    packets = {row["id"]: row["bodies"] for row in read(GENERATED / "packets.json")}

    raw = {method: {r["id"]: r for r in value[0]["rows"]} for method, value in states_by_method.items()}
    audits = {method: {r["id"]: r for r in value[1]["rows"]} for method, value in states_by_method.items()}
    counts = {method: Counter() for method in MENU}
    transitions = Counter()
    rows = []
    for ticket in answer["tickets"]:
        bodies, witness = planted_packet(ticket["seed"], ticket["phase_mode"], ticket["plant_type"])
        negative, corruption = paired_negative(bodies, ticket["negative_seed"], ticket["corruption"]["kind"])
        if (bodies != packets[ticket["plant"]] or negative != packets[ticket["negative"]]
                or dump_witness(witness) != ticket["witness"] or corruption != ticket["corruption"]):
            raise ValueError("evaluator seed replay differed from the sealed generator")
        check_bodies(bodies, prior.w049().LENGTHS)
        tapes = frames(bodies)
        planted = full(witness, tapes)
        if ticket["plant_type"] == "reset":
            chart = dict(witness["chart"])
            for options, phase in zip(tapes, witness["phases"], strict=True):
                events = prior.class_events(dict(options)[phase], chart)
                if prior.literal_segment(events)[0]:
                    raise ValueError("planted reset did not require a carry break")
        bound = direct_negative(dict(frames(negative)[0])[0])
        if bound is None:
            raise ValueError("planted negative is missing its direct local certificate")
        item = {"ticket": ticket, "planted_full_replay": planted, "negative_bound": bound, "methods": {}}
        for method in MENU:
            grades = {}
            cpu = 0.0
            for quality, truth in (("plant", "SAT"), ("negative", "UNSAT")):
                identifier = ticket[quality]
                grade = audits[method][identifier]
                searched = raw[method][identifier]
                grades[quality] = compact(searched, grade)
                status = grade["status"]
                counts[method][f"{quality}_{status}"] += 1
                counts[method]["wrong"] += status not in (truth, "UNKNOWN")
                cpu += searched["cpu"]
            counts[method]["pairs_complete"] += grades["plant"]["status"] == "SAT" and grades["negative"]["status"] == "UNSAT"
            item["methods"][method] = {"grades": grades, "search_cpu": cpu}
        for quality in ("plant", "negative"):
            src, dst = (item["methods"][method]["grades"][quality]["status"] for method in MENU)
            transitions[f"{quality}_{src}_to_{dst}"] += 1
        rows.append(item)

    two, one = counts["two_phase"], counts["baseline"]
    pass_rule = (two["plant_SAT"] >= 18 and two["negative_UNSAT"] >= 18 and
                 all(counts[method]["wrong"] == 0 for method in MENU) and
                 two["pairs_complete"] - one["pairs_complete"] >= 6)
    result = {"commitment": commitment, "revealed_utc": utc(), "master": answer["master"],
              "counts": counts, "transitions": transitions, "threshold_pass": pass_rule, "rows": rows,
              "seals": {method: {"solver": read(GENERATED / f"{method}_seal.json"),
                                  "audit": read(GENERATED / f"{method}_audit_seal.json")}
                        for method in MENU}}
    dump(RESULTS / "benchmark.json", result)
    print("counts", counts, "transitions", transitions, "threshold_pass", pass_rule)


def dump_witness(witness):
    return {"chart": [list(pair) for pair in witness["chart"]],
            "phases": list(witness["phases"]), "cuts": list(witness["cuts"])}


def compact(row, grade):
    return {"status": grade["status"], "cpu": row["cpu"], "wall": row["wall"],
            "projection_cpu": row["projection_cpu"], "dimensions": [row["projection_variables"], row["projection_clauses"]],
            "projections": [dict(branch=r["branch"], raw=r["status"], cpu=r["cpu"],
                                 conflicts=r["conflicts"], formula_sha256=r.get("formula_sha256"),
                                 proof=r.get("proof"), audited=a["status"],
                                 check=a.get("check"), witness=r.get("witness"))
                            for r, a in zip(row["projection"], grade["projections"], strict=True)],
            "full": row["full"], "emission": grade["emission"], "bound": grade["bound"],
            "audit_wall": grade["audit_wall"], "lift": row["lift"],
            "packet_deadline_exceeded": row["packet_deadline_exceeded"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "reveal"))
    if parser.parse_args().stage == "audit":
        audit()
    else:
        reveal()
