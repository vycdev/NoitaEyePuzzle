"""Matched physical controls that isolate the shared-reset restriction."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
from random import Random
import secrets
import subprocess
import sys
import tempfile
from time import perf_counter, process_time
from unittest.mock import patch

import audit334
from audit334 import binary_options, legal_relaxation
from cohort import GEN, NOTE, RESULTS, TICKETS, lead_with_66, valid_packet
from coupled import build, decode, scope
import lift
from packets316 import ANCHOR, CHOICES, LABELS, TRIM, digest, dump, nominal, prior, read, utc
from run316 import PROPOSER_CAP, prove
from split_reset import formula_hash
from verify316 import replay_full, streaming_tapes

DIRECTORY = GEN / "cut_control"
PROOFS = DIRECTORY / "proofs"
METHOD = "coupled"


def require_absent(path):
    if path.exists():
        raise FileExistsError(path)


def check(path, expected):
    if digest(path) != expected:
        raise ValueError(f"digest changed: {path.name}")


def generate(seed):
    rng = Random(int(seed, 16))
    generator = prior.w049()
    choices = (0, 1, 2)
    packets, truth = [], []
    for i in range(TICKETS):
        phase_mode = "zero" if i < 12 else "independent"
        source_seed = rng.getrandbits(128)
        matching_seed = rng.getrandbits(128)
        names = {role: f"{rng.getrandbits(64):016x}" for role in ("positive", "negative")}
        known = {"index": i, "phase_mode": phase_mode, "source_seed": source_seed,
                 "matching_seed": matching_seed, "ids": names}
        truth.append(known)
        source, witness = nominal(source_seed, phase_mode, "continuous")
        lead_with_66(source)
        chart = dict(witness["chart"])
        groups = [[g for g in LABELS if chart[g] == c] for c in choices]
        matched = Random(matching_seed)
        count = (len(source[0]) - TRIM) // 3
        stop = TRIM + 3 * count
        first = matched.randrange(1, count - 4)
        members = sorted(g for g in LABELS if chart[g] == 0)
        for attempt in range(1, 129):
            a, b = matched.sample([g for g in groups[0] if g not in (ANCHOR, 66)], 2)
            x, y = [matched.choice([g for g in groups[c] if g != 66]) for c in (2, 1)]
            neutral = [c for _ in range(count) for c in matched.sample(choices, 3)]
            body = source[0][:TRIM] + generator.draw_labels(neutral, groups, matched) + source[0][stop:]
            j = TRIM + 3 * first
            body[j:j + 12] = [a, x, a, b, y, b, x, a, x, y, b, y]
            positive = [body, *source[1:]]
            faulty = body.copy()
            swaps = [(j + 6, j + 9), (j + 8, j + 11)]
            for left, right in swaps:
                faulty[left], faulty[right] = faulty[right], faulty[left]
            negative = [faulty, *source[1:]]
            if valid_packet(positive) and valid_packet(negative):
                witness["cuts"][0] = first + 1
                known.update(first=first, glyphs=[a, b, x, y], swaps=swaps, witness=witness, attempts=attempt)
                candidate = {"chart": [[g, 0 if g in members or g in (x, y) else -1] for g in LABELS],
                             "phases": witness["phases"]}
                for role, bodies in (("positive", positive), ("negative", negative)):
                    packets.append({"id": names[role], "bodies": bodies, "members": members,
                                    "candidate": candidate})
                break
        else:
            known["missing"] = True
    rng.shuffle(packets)
    if len({g for row in truth for g in row["ids"].values()}) != 2 * TICKETS:
        raise ValueError("a diagnostic ID was repeated")
    return packets, {"seed": seed, "sets": truth}


def create():
    require_absent(DIRECTORY / "freeze.json")
    PROOFS.mkdir(parents=True, exist_ok=True)
    (DIRECTORY / "evaluator").mkdir(exist_ok=True)
    path = DIRECTORY / "protocol.md"
    path.write_bytes(NOTE.read_bytes())
    registered = {"utc": utc(), "note": digest(path), "source": digest(Path(__file__)),
                  "primary": digest(GEN / "commitment.json")}
    dump(DIRECTORY / "predraw.json", registered)
    packets, truth = generate(secrets.token_hex(32))
    dump(DIRECTORY / "packets.json", packets)
    dump(DIRECTORY / "evaluator/answers.json", truth)
    dump(DIRECTORY / "freeze.json", {**registered, "sealed_utc": utc(), "packets": digest(DIRECTORY / "packets.json"),
                                     "answers": digest(DIRECTORY / "evaluator/answers.json")})
    print(f"sealed {len(packets)} opaque cut-control packets", flush=True)


def inputs():
    meta = read(DIRECTORY / "freeze.json")
    for path, key in ((DIRECTORY / "packets.json", "packets"), (DIRECTORY / "protocol.md", "note"),
                      (Path(__file__), "source"), (GEN / "commitment.json", "primary")):
        check(path, meta[key])
    primary = read(GEN / "commitment.json")
    check(lift.RADIUS, primary["radius_sha256"])
    for name in ("cohort.py", "coupled.py", "lift.py", "audit334.py"):
        artifact = f"scripts/work/W334/{name}"
        check(Path(__file__).parents[3] / artifact, primary["sources"][artifact])
    return read(DIRECTORY / "packets.json")


def search(packet):
    start = process_time()
    tapes = prior.make_tapes(packet["bodies"], CHOICES)
    candidate = packet["candidate"]
    pair = candidate["phases"][1:3]
    framed = scope(tapes, pair)
    formula = build(framed, set(packet["members"]))
    path = PROOFS / f"fixed_{packet['id']}.gz"
    query, model = prove(formula.clauses, start + 1.6, path)
    if query.get("proof"):
        query["formula_sha256"] = formula_hash(formula.clauses)
        query["checked"] = lift.proof_check(formula, query, start + 2)
    if model is not None:
        query["model"] = decode(formula, model)
    query["cpu_total"] = process_time() - start
    ranked = [(0, tuple(pair), candidate)]
    # The proposal stage is supplied on this diagnostic. Charging the full
    # historical proposal allowance gives the same 15-second lift ceiling.
    raw = lift.run_arm(packet, tapes, [], ranked, PROPOSER_CAP, METHOD)
    return {"id": packet["id"], "fixed": query, "radius": raw}


def runner():
    target = DIRECTORY / "outputs.json"
    seal = DIRECTORY / "outputs_seal.json"
    require_absent(seal)
    packets = inputs()
    rows = read(target) if target.exists() else []
    if [r["id"] for r in rows] != [p["id"] for p in packets[:len(rows)]]:
        raise ValueError("cut-control checkpoint packet order changed")
    start = perf_counter()
    for i, packet in enumerate(packets[len(rows):], start=len(rows) + 1):
        job = subprocess.run([sys.executable, "-B", __file__, "packet"], input=json.dumps(packet),
                             text=True, capture_output=True, check=True)
        row = json.loads(job.stdout)
        rows.append(row)
        dump(target, rows)
        print(f"cut {i}/{len(packets)} {packet['id']} {row['fixed']['status']} radius {bool(row['radius']['full'])}",
              flush=True)
    dump(seal, {"utc": utc(), "sha256": digest(target), "wall": perf_counter() - start})


def sealed():
    packets = inputs()
    target = DIRECTORY / "outputs.json"
    seal = read(DIRECTORY / "outputs_seal.json")
    check(target, seal["sha256"])
    rows = read(target)
    if [r["id"] for r in rows] != [p["id"] for p in packets]:
        raise ValueError("cut-control seal omitted registered packets")
    return packets, rows, seal


def audit():
    packets, rows, seal = sealed()
    start, wall = process_time(), perf_counter()
    details = {}
    for packet, row in zip(packets, rows, strict=True):
        tapes = streaming_tapes(packet["bodies"])
        framed = scope(tapes, packet["candidate"]["phases"][1:3])
        members = set(packet["members"])
        binary_chart = {g: 0 if g in members else 1 for g in LABELS}
        if not all(any(binary_options(tape, binary_chart, (0,)) for _, tape in panel) for panel in framed):
            raise ValueError("matched diagnostic did not pass its supplied class-0 projection")
        fixed = row["fixed"]
        status = "UNKNOWN"
        if fixed.get("checked", {}).get("status") == "UNSAT":
            result = lift.proof_check(build(framed, members), fixed, lift.cpu_now() + 60)
            if result["status"] != "UNSAT" or fixed["cpu_total"] > 2:
                raise ValueError("an in-budget cut-control proof did not independently verify")
            status = "REJECT_MEMBERSHIP"
        elif "model" in fixed:
            if lift.reference(fixed["model"]) != members or not legal_relaxation(framed, fixed["model"]):
                raise ValueError("returned fixed-membership model disagreed with literal binary replay")
            if fixed["cpu_total"] <= 2:
                status = "PROJECTION"
        # The supplied center does not have the history of a native proposal.
        # Replay the same ranked-radius logic and its witness independent of a
        # native score and of the hidden truth role.
        pair = tuple(packet["candidate"]["phases"][1:3])
        radius = row["radius"]
        selected = radius["full"]
        if selected:
            if tuple(selected["witness"]["phases"][1:3]) != pair or radius["cpu"] > 30:
                raise ValueError("cut-control full lift escaped its fixed phases or deadline")
            if len(lift.reference(selected["witness"]) ^ lift.reference(packet["candidate"])) > 2:
                raise ValueError("cut-control full lift escaped the declared membership radius")
            witness_replay = replay_full(tapes, selected["witness"])
        else:
            witness_replay = None
        # The supplied center has already received the physical witness check.
        # Reuse the primary radius and certificate audit for the remaining checks.
        ranked = [(0, pair, packet["candidate"])]
        controlled = {METHOD: radius, "proposals": []}
        with patch.object(audit334, "choose_candidates", return_value=ranked), \
             patch.object(audit334, "check_witness_arm", return_value={"grade": "WITNESS" if selected else "UNKNOWN"}):
            evidence = audit334.audit_packet(packet, controlled, (METHOD,))
        details[packet["id"]] = {"fixed_status": status, "radius": witness_replay,
                                 "certificate_counts": evidence["filter"]}
    target = DIRECTORY / "audit.json"
    require_absent(DIRECTORY / "audit_seal.json")
    dump(target, {"utc": utc(), "source_seal": seal, "rows": details, "cpu": process_time() - start,
                  "wall": perf_counter() - wall})
    dump(DIRECTORY / "audit_seal.json", {"utc": utc(), "sha256": digest(target)})
    print(f"audited {len(details)} schematic cut-control packets", flush=True)


def checked_pair(positive, negative, known):
    if positive[1:] != negative[1:]:
        raise ValueError("cut-control swaps changed another panel")
    stop = len(positive[0]) - (len(positive[0]) - TRIM) % 3
    before, after = positive[0], negative[0]
    replay = before.copy()
    for a, b in known["swaps"]:
        if not (TRIM <= a < stop and TRIM <= b < stop and (a - b) % 3 == 0):
            raise ValueError("cut-control exchange changed the physical phase")
        replay[a], replay[b] = replay[b], replay[a]
    if replay != after or any(Counter(before[TRIM + c:stop:3]) != Counter(after[TRIM + c:stop:3]) for c in (0, 1, 2)):
        raise ValueError("cut-control swaps did not reproduce a histogram-matched negative")
    a, b, x, y = known["glyphs"]
    chart = dict(known["witness"]["chart"])
    ntapes = streaming_tapes(negative)
    tape = dict(ntapes[0])[0]
    first = known["first"]
    core = tape[first:first + 4]
    assignments = []
    for first_color, second_color in product((1, 2), repeat=2):
        local_chart = {a: 0, b: 0, x: first_color, y: second_color}
        cuts = [binary_options(core, local_chart, (color,)) for color in (0, 1, 2)]
        common = set.intersection(*(set(d) for d in cuts))
        if common or (first_color != second_color and not all(cuts)):
            raise ValueError("complementary control lost its local shared-cut contradiction")
        assignments.append({"colors": [first_color, second_color], "cuts": cuts})
    separate = [[binary_options(dict(panel)[phase], chart, (c,)) for c in (0, 1, 2)]
                for panel, phase in zip(ntapes, known["witness"]["phases"], strict=True)]
    if not all(all(domains) for domains in separate):
        raise ValueError("a separate complementary carry did not fit the full-size negative")
    return {"e1_cut_domains": separate[0], "local_assignments": assignments,
            "plant": replay_full(streaming_tapes(positive), known["witness"])}


def reveal():
    target = RESULTS / "cut_control.json"
    require_absent(target)
    packets, rows, seal = sealed()
    audit_path = DIRECTORY / "audit.json"
    audit_seal = read(DIRECTORY / "audit_seal.json")
    check(audit_path, audit_seal["sha256"])
    evaluated = read(audit_path)
    if evaluated["source_seal"] != seal:
        raise ValueError("the cut-control audit preceded the wrong raw seal")
    meta = read(DIRECTORY / "freeze.json")
    truth_path = DIRECTORY / "evaluator/answers.json"
    check(truth_path, meta["answers"])
    truth = read(truth_path)
    regenerated, answer = generate(truth["seed"])
    if regenerated != packets or json.dumps(answer, sort_keys=True) != json.dumps(truth, sort_keys=True):
        raise ValueError("cut-control tickets did not regenerate exactly")
    lookup = {p["id"]: p for p in packets}
    raw = {r["id"]: r for r in rows}
    grades = evaluated["rows"]
    counts = Counter()
    for known in truth["sets"]:
        if known.get("missing"):
            counts["missing"] += 1
            continue
        p, n = [known["ids"][role] for role in ("positive", "negative")]
        known["checked_match"] = checked_pair(lookup[p]["bodies"], lookup[n]["bodies"], known)
        counts["pairs"] += 1
        counts["fixed_rejections"] += grades[n]["fixed_status"] == "REJECT_MEMBERSHIP"
        counts["positive_projections"] += grades[p]["fixed_status"] == "PROJECTION"
        counts["wrong"] += (grades[n]["fixed_status"] == "PROJECTION") + (grades[p]["fixed_status"] == "REJECT_MEMBERSHIP")
        counts["positive_witnesses"] += grades[p]["radius"] is not None
        counts["negative_radius_witnesses"] += grades[n]["radius"] is not None
        members = set(lookup[p]["members"])
        center = lift.reference(lookup[p]["candidate"])
        flips = sorted(center ^ members)
        if len(flips) != 2:
            raise ValueError("the diagnostic did not leave the true positive exactly two flips away")
        branch, = raw[p]["radius"]["lifts"]
        if branch.get("census") == "CHECKED":
            counts["plant_memberships_audited"] += 1
            counts["center_memberships_pruned"] += [] not in [f for f, _ in branch["survivors"]]
            counts["wrong"] += flips not in [f for f, _ in branch["survivors"]] or flips in branch["removed"]
    passed = counts["fixed_rejections"] >= 22 and counts["positive_witnesses"] >= 18 and not counts["wrong"]
    dump(target, {"utc": utc(), "truth": truth, "counts": counts, "passed": passed, "freeze": meta,
                  "raw_seal": seal, "audit_seal": audit_seal, "audit": evaluated,
                  "scoped_proofs": {r["id"]: {k: v for k, v in r["fixed"].items() if k != "model"} for r in rows},
                  "witnesses": {r["id"]: r["radius"]["full"] for r in rows if r["radius"]["full"]}})
    print(counts, "pass", passed, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("create", "run", "packet", "audit", "reveal"))
    args = parser.parse_args()
    tempfile.tempdir = str(GEN)
    with patch.object(lift, "PROOFS", PROOFS):
        if args.stage == "packet":
            print(json.dumps(search(json.load(sys.stdin))))
        else:
            {"create": create, "run": runner, "audit": audit, "reveal": reveal}[args.stage]()


if __name__ == "__main__":
    main()
