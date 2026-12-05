"""Fresh equal-budget validation of the wider phase and membership menu."""

import argparse
from collections import Counter, defaultdict
import importlib.util
import json
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
from time import perf_counter, process_time

from pysat.solvers import Minisat22

from cohort import GEN, NOTE, RESULTS, TICKETS, generate as generate_matched, lead_with_66
from coupled import decode
import exact_join
import lift
from full_links import assemble_links, witness as link_witness
from lift_benchmark import solve
from mod3_316 import match
from packets316 import ANCHOR, CHOICES, LABELS, digest, dump, nominal, prior, read, utc
from verify316 import check_witness_arm, replay_full, streaming_tapes

spec = importlib.util.spec_from_file_location("w334_widen", Path(__file__).with_name("widen.py"))
widen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(widen)
primary, followup = widen.primary, widen.followup
DIRECTORY = GEN / "prospective"
METHODS = ("baseline", "wide_direct", "wide_coupled")


def generate(natural_seed, pair_seed):
    natural, natural_truth = followup.generate_natural(natural_seed)
    paired, matched_truth = generate_matched(pair_seed)
    packets = sorted([*natural, *paired], key=lambda p: p["id"])
    if len({p["id"] for p in packets}) != len(packets):
        raise ValueError("fresh prospective packet ID collision")
    return packets, {"natural": natural_truth, "matched": matched_truth}


def create():
    DIRECTORY.mkdir(exist_ok=True)
    (DIRECTORY / "evaluator").mkdir(exist_ok=True)
    freeze = DIRECTORY / "freeze.json"
    primary.require_absent(freeze)
    protocol = DIRECTORY / "protocol.md"
    protocol.write_bytes(NOTE.read_bytes())
    pins = {"utc": utc(), "note": digest(protocol), "source": digest(Path(__file__)),
            "widen": digest(Path(widen.__file__)), "native_radius3": digest(widen.NATIVE),
            "full_sources": digest(GEN / "commitment.json"), "followup": digest(Path(followup.__file__)),
            "exact": digest(Path(exact_join.__file__)), "diagnostic": digest(RESULTS / "widen.json")}
    dump(DIRECTORY / "predraw.json", pins)
    packets, truth = generate(secrets.token_hex(32), secrets.token_hex(32))
    dump(DIRECTORY / "packets.json", packets)
    dump(DIRECTORY / "evaluator/answers.json", truth)
    dump(freeze, {**pins, "packets": digest(DIRECTORY / "packets.json"),
                  "answers": digest(DIRECTORY / "evaluator/answers.json"), "seal_utc": utc()})
    print(f"sealed {len(packets)} opaque equal-budget prospective packets", flush=True)


def inputs():
    meta = read(DIRECTORY / "freeze.json")
    for path, key in ((DIRECTORY / "protocol.md", "note"), (Path(__file__), "source"),
                      (Path(widen.__file__), "widen"), (widen.NATIVE, "native_radius3"),
                      (GEN / "commitment.json", "full_sources"), (Path(followup.__file__), "followup"),
                      (Path(exact_join.__file__), "exact"), (RESULTS / "widen.json", "diagnostic"),
                      (DIRECTORY / "packets.json", "packets")):
        primary.check_digest(path, meta[key])
    primary.inputs()
    return read(DIRECTORY / "packets.json"), meta


def buckets(survivors, pair):
    result = {key: [] for key in widen.BUCKETS}
    for flips, masks in survivors:
        fixed = bool(masks[1] & (1 << pair[0]) and masks[2] & (1 << pair[1]))
        released = masks[1].bit_count() * masks[2].bit_count() > int(fixed)
        width = "radius2" if len(flips) <= 2 else "radius3"
        if fixed:
            result[f"{width}_fixed"].append((flips, masks))
        if released:
            result[f"{width}_released"].append((flips, masks))
    return {key: candidates[:3] for key, candidates in result.items() if candidates}


def framed_options(tapes, masks, pair, released):
    framed = widen.phase_menu(tapes, masks)
    if released:
        return framed
    return [tuple((phase, tape) for phase, tape in options if i not in (1, 2) or phase == pair[i - 1])
            for i, options in enumerate(framed)]


def ban_nominated(formula, pair, released):
    if not released:
        return []
    nominated = [[p for p in formula.panels[i] if p.phase == phase] for i, phase in zip((1, 2), pair, strict=True)]
    if not all(nominated):
        return []
    return [tuple(-p.gate for options in nominated for p in options if p.gate is not None)]


def warm_fit(tapes, masks, members, pair, released, deadline):
    started = process_time()
    framed = framed_options(tapes, masks, pair, released)
    compact = exact_join.build(framed, members)
    compact_deadline = started + max(0, deadline - started) / 2
    model, compact_cpu, compact_status = solve([*compact.clauses, *ban_nominated(compact, pair, released)],
                                               [], compact_deadline)
    if model is not None:
        hint = decode(compact, model)
        formula = assemble_links(framed)
        assumptions = formula.assumptions(dict(hint["chart"]), hint["phases"])
        model, _, selected = solve([*formula.clauses, *ban_nominated(formula, pair, released)], assumptions,
                                   min(deadline, process_time() + 0.25))
        if model is not None:
            witness = link_witness(formula, model, framed)
            if lift.reference(witness) != members or (tuple(witness["phases"][1:3]) == pair) == released:
                raise ValueError("exact complementary handoff escaped its phase or membership")
            checked = replay_full(tapes, witness)
            if process_time() <= deadline:
                return {"status": selected, "cpu": process_time() - started, "witness": witness,
                        "compact_status": compact_status, "compact_cpu": compact_cpu, "replay": checked}
    fallback = widen.fixed_fit(tapes, masks, members, pair, released, deadline)
    return {**fallback, "compact_status": compact_status, "compact_cpu": compact_cpu,
            "cpu": process_time() - started}


def radius_census(tapes, ranked):
    started = lift.cpu_now()
    origins = [lift.reference(center) for _, _, center in ranked]
    if not origins:
        return [], 0.0
    rows = widen.native(tapes, origins, len(LABELS), ANCHOR)
    indexed = widen.incidence(tapes)
    for output, origin in zip(rows, origins, strict=True):
        if output != widen.direct(indexed, origin, len(LABELS), ANCHOR):
            raise ValueError("widened end-to-end radius failed independent replay")
    return rows, lift.cpu_now() - started


def wide_arm(tapes, ranked, survivors, proposal_cpu, census_cpu, do_coupling):
    started, wall = lift.cpu_now(), perf_counter()
    allowance = min(15, max(0, 30 - proposal_cpu))
    end = started + max(0, allowance - census_cpu)
    rows = []
    selected = None
    if census_cpu > allowance:
        return {"cpu": proposal_cpu + census_cpu, "lift_cpu": census_cpu, "wall": 0,
                "status": "CENSUS_CAP", "centers": rows, "full": selected}
    for j, ((slot, pair, center), candidates) in enumerate(zip(ranked, survivors, strict=True)):
        share = max(0, end - lift.cpu_now()) / (len(ranked) - j)
        if share <= 0:
            break
        center_end = process_time() + share
        menu = buckets(candidates, pair)
        entry = {"slot": slot, "pair": pair, "survivors": len(candidates), "attempts": {}}
        rows.append(entry)
        for b, (key, visits) in enumerate(menu.items()):
            window = max(0, center_end - process_time()) / (len(menu) - b)
            cutoff = process_time() + window
            entry["attempts"][key] = []
            for index, (flips, masks) in enumerate(visits):
                deadline = process_time() + max(0, cutoff - process_time()) / (len(visits) - index)
                members = lift.reference(center) ^ set(flips)
                method = warm_fit if do_coupling else widen.fixed_fit
                fitted = method(tapes, masks, members, pair, key.endswith("released"), deadline)
                entry["attempts"][key].append({"flips": flips, "masks": masks, **fitted})
                if "witness" in fitted and lift.cpu_now() <= end:
                    selected = {"slot": slot, "bucket": key, "flips": flips, "masks": masks,
                                "witness": fitted["witness"], "replay": fitted["replay"]}
                    break
            if selected:
                break
        if selected:
            break
    lift_cpu = census_cpu + (lift.cpu_now() - started)
    return {"cpu": proposal_cpu + lift_cpu, "lift_cpu": lift_cpu, "wall": perf_counter() - wall,
            "status": "WITNESS" if selected else "UNKNOWN", "centers": rows, "full": selected}


def search(packet, reverse):
    start = lift.cpu_now()
    tapes = prior.make_tapes(packet["bodies"], CHOICES)
    proposals, ranked = lift.propose(packet, tapes, start)
    proposal_cpu = lift.cpu_now() - start
    response = {"id": packet["id"], "proposals": proposals, "proposal_cpu": proposal_cpu}
    if not reverse:
        response["baseline"] = lift.run_arm(packet, tapes, proposals, ranked, proposal_cpu, "baseline")
    censused, elapsed = radius_census(tapes, ranked)
    response.update(census_cpu=elapsed, census=censused)
    for method in (METHODS[2:0:-1] if reverse else METHODS[1:]):
        response[method] = wide_arm(tapes, ranked, censused, proposal_cpu, elapsed, method == "wide_coupled")
    if reverse:
        response["baseline"] = lift.run_arm(packet, tapes, proposals, ranked, proposal_cpu, "baseline")
    response["baseline"].pop("rows")
    return response


def run():
    packets, meta = inputs()
    target = DIRECTORY / "outputs.json"
    seal = DIRECTORY / "outcome_seal.json"
    primary.require_absent(seal)
    rows = read(target) if target.exists() else []
    if [r["id"] for r in rows] != [p["id"] for p in packets[:len(rows)]]:
        raise ValueError("prospective checkpoint does not match packet order")
    start = perf_counter()
    for i, packet in enumerate(packets[len(rows):], start=len(rows)):
        command = [sys.executable, "-B", __file__, "packet"]
        if i % 2:
            command.append("--reverse")
        job = subprocess.run(command, input=json.dumps(packet), capture_output=True, text=True, check=True)
        row = json.loads(job.stdout)
        rows.append(row)
        dump(target, rows)
        statuses = " / ".join(f"{method} {'full' if row[method]['full'] else 'UNKNOWN'} {row[method]['cpu']:.3f}s"
                              for method in METHODS)
        print(f"prospective {i + 1}/{len(packets)} {packet['id']} {statuses}", flush=True)
    dump(seal, {"utc": utc(), "sha256": digest(target), "freeze": meta, "wall": perf_counter() - start})


def sealed():
    packets, meta = inputs()
    seal = read(DIRECTORY / "outcome_seal.json")
    path = DIRECTORY / "outputs.json"
    primary.check_digest(path, seal["sha256"])
    rows = read(path)
    if seal["freeze"] != meta or [r["id"] for r in rows] != [p["id"] for p in packets]:
        raise ValueError("prospective outcomes have a different packet order or freeze")
    return packets, rows, seal


def audit():
    packets, rows, seal = sealed()
    target = DIRECTORY / "audit.json"
    audit_seal = DIRECTORY / "audit_seal.json"
    primary.require_absent(audit_seal)
    start, wall = process_time(), perf_counter()
    validated = {}
    for i, (packet, row) in enumerate(zip(packets, rows, strict=True), start=1):
        tapes = streaming_tapes(packet["bodies"])
        baseline = check_witness_arm("unsplit", tapes, dict(row["baseline"], rows=row["proposals"]))
        ranked = widen.choose({"proposals": row["proposals"]})
        ranked = [r for r in ranked if r[3]]
        direct, _ = radius_census(tapes, [(slot, pair, center) for slot, pair, center, _ in ranked])
        if json.dumps(direct) != json.dumps(row["census"]):
            raise ValueError("prospective widened census did not independently reproduce")
        centers = {slot: (pair, lift.reference(center), buckets(records, pair))
                   for (slot, pair, center, _), records in zip(ranked, direct, strict=True)}
        evidence = {"baseline": baseline}
        for method in METHODS[1:]:
            outcome = row[method]
            for record in outcome["centers"]:
                pair, origin, menu = centers[record["slot"]]
                for key, attempts in record["attempts"].items():
                    for attempt, (flips, masks) in zip(attempts, menu[key], strict=False):
                        if list(flips) != attempt["flips"] or list(masks) != attempt["masks"]:
                            raise ValueError("equal-budget widened attempt left its predeclared ordered menu")
                        if "witness" in attempt:
                            selected = attempt["witness"]
                            if lift.reference(selected) != origin ^ set(flips) or (
                                    tuple(selected["phases"][1:3]) == pair) == key.endswith("released"):
                                raise ValueError("wide arm escaped its nominated diagnostic bucket")
                            if attempt["replay"] != replay_full(tapes, selected):
                                raise ValueError("independent frame did not reproduce a wide-arm witness")
            picked = outcome["full"]
            if picked and outcome["cpu"] <= 30:
                evidence[method] = {"grade": "WITNESS", "bucket": picked["bucket"],
                                    "replay": replay_full(tapes, picked["witness"])}
            else:
                evidence[method] = {"grade": "UNKNOWN"}
        validated[packet["id"]] = evidence
        print(f"prospective audit {i}/{len(packets)} {packet['id']}", flush=True)
    dump(target, {"utc": utc(), "root": seal, "rows": validated, "cpu": process_time() - start,
                  "wall": perf_counter() - wall})
    dump(audit_seal, {"utc": utc(), "sha256": digest(target)})


def reveal():
    packets, rows, seal = sealed()
    target = RESULTS / "prospective.json"
    primary.require_absent(target)
    audit_seal = read(DIRECTORY / "audit_seal.json")
    audit_path = DIRECTORY / "audit.json"
    primary.check_digest(audit_path, audit_seal["sha256"])
    checked = read(audit_path)
    if checked["root"] != seal:
        raise ValueError("the prospective audit did not cover the sealed outcomes")
    path = DIRECTORY / "evaluator/answers.json"
    primary.check_digest(path, seal["freeze"]["answers"])
    truth = read(path)
    regenerated, answer = generate(truth["natural"]["seed"], truth["matched"]["seed"])
    if regenerated != packets or json.dumps(answer, sort_keys=True) != json.dumps(truth, sort_keys=True):
        raise ValueError("prospective packet seed replay failed")
    expected = {}
    matched = Counter()
    bodies = {p["id"]: p["bodies"] for p in packets}
    for row in truth["natural"]["packets"]:
        if row["available"]:
            expected[row["id"]] = "natural"
            replay_full(streaming_tapes(bodies[row["id"]]), row["witness"])
    for row in truth["matched"]["sets"]:
        if row.get("missing"):
            matched[f"missing_{row['missing']}"] += 1
            continue
        p, n = [row["ids"][k] for k in ("positive", "negative")]
        expected[p], expected[n] = "matched", "negative"
        natural, _ = nominal(row["source_seed"], row["phase_mode"], row["type"])
        lead_with_66(natural)
        matched.update(match(natural, bodies[p], bodies[n], row))
        replay_full(streaming_tapes(bodies[p]), row["witness"])
        matched["pairs"] += 1
    counts = {method: Counter() for method in METHODS}
    transitions = defaultdict(Counter)
    retained = {}
    scope_counts = Counter()
    for row in rows:
        name = row["id"]
        which = expected[name]
        eval_ = checked["rows"][name]
        bits = []
        for method in METHODS:
            metrics = counts[method]
            verified = eval_[method]["grade"] == "WITNESS"
            metrics[which] += verified
            metrics["wrong"] += verified and which == "negative"
            metrics["cpu"] += row[method]["cpu"]
            metrics["lift_cpu"] += row[method]["lift_cpu"]
            if verified and "bucket" in eval_[method]:
                scope_counts[f"{method}/{which}/{eval_[method]['bucket']}"] += 1
            bits.append("1" if verified else "0")
        transitions[which]["".join(bits)] += 1
        retained[name] = {"role": which, "audit": eval_, "proposal_cpu": row["proposal_cpu"],
                          "census_cpu": row["census_cpu"], "center_counts": [len(x) for x in row["census"]],
                          **{m: {k: row[m][k] for k in ("cpu", "lift_cpu", "full")} for m in METHODS}}
    passed = {method: counts[method]["natural"] >= 18 and counts[method]["natural"] - counts["baseline"]["natural"] >= 5
              and not any(g["wrong"] for g in counts.values()) for method in METHODS[1:]}
    result = {"utc": utc(), "outcomes": seal, "audit_seal": audit_seal, "truth": truth, "counts": counts,
              "matched": matched, "scopes": scope_counts, "passed": passed, "transitions": transitions,
              "audit_timing": {k: checked[k] for k in ("cpu", "wall")}, "packets": retained}
    dump(target, result)
    print(json.dumps({k: result[k] for k in ("counts", "matched", "scopes", "passed", "transitions")},
                     sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("create", "run", "packet", "audit", "reveal"))
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    tempfile.tempdir = str(GEN)
    if args.stage == "packet":
        print(json.dumps(search(json.load(sys.stdin), args.reverse)))
    else:
        {"create": create, "run": run, "audit": audit, "reveal": reveal}[args.stage]()


if __name__ == "__main__":
    main()
