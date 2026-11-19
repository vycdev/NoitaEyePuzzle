"""Pin, build and run the R2 branch-bound practice trial."""
import argparse
from array import array
from itertools import islice
from pathlib import Path

import pt1436_watch as watch
from lb1394_common import ROOT, FLOOR, load, pin, verify_pin
from pt1436_gate import need, physical

WORK = ROOT / "generated/rb1447"
OUT = ROOT / "results/r2bound_1447_20261119"
PREVIOUS = ROOT / "generated/pt1436"
BASE = ROOT / "generated/nc1393"
HISTORY = ROOT / "results/pass716to38_1436_20261118"
CASES = ("EN_a", "EN_c", "en1", "fi0")
NULL = "gate_null"
LIMITS = dict(EN_a=1200, EN_c=2400, en1=2400, fi0=1200, gate_null=1200)
REPLAY_RECORDS = 150

watch.WORK, watch.OUT, watch.HARD = WORK, OUT, 12600
checkpoint, children = watch.checkpoint, watch.children


def runtime(case, tag, cap, limit=0, original=None):
    original = original or PREVIOUS / "inputs" / f"S1_{case}.txt"
    lines = original.read_text().splitlines()
    header = lines[0].split()
    header[3] = str(cap)
    lines[0] = " ".join(header)
    tail = lines[-1].split()
    tail[:2] = [tail[0], str(limit)]
    lines[-1] = " ".join(tail)
    path = WORK / "inputs" / f"{tag}.txt"
    path.write_text("\n".join(lines) + "\n")
    return path


def output(tag, suffix=""):
    return WORK / "runs" / f"{tag}.json{suffix}"


def call(tag, source, cap, binary=None, flags=()):
    return tag, [binary or WORK / "fast", source, output(tag), *flags], cap + 18


def checked(receipts):
    for tag, receipt in receipts.items():
        need(receipt.get("returncode") == 0 and not receipt.get("watchdog"),
             f"{tag} solver child did not finish: {receipt}")


def prefix(path):
    with path.open("rb") as stream:
        lines = list(islice(stream, REPLAY_RECORDS))
    need(len(lines) == REPLAY_RECORDS, f"Truncated replay: {path}")
    return b"".join(lines)


def replay(tag, binary):
    from hashlib import sha256

    cap = 120
    packet = runtime("EN_c", tag, cap, REPLAY_RECORDS)
    child = children([call(tag, packet, cap, binary=binary)])
    checked(child)
    actual = prefix(output(tag, ".expansions.jsonl"))
    expected = prefix(PREVIOUS / "runs/S1_EN_c.json.expansions.jsonl")
    native = load(output(tag))
    same = actual == expected and native["expanded"] == REPLAY_RECORDS
    return dict(pass_=same, records=REPLAY_RECORDS, bytes=len(expected),
                expected_sha256=sha256(expected).hexdigest(), actual_sha256=sha256(actual).hexdigest(),
                width=native["frontier_cap"], packet=pin(packet), child=child[tag])


def old4(text, crib, table):
    score, count = 0.0, 0
    for body, known in zip(text, crib, strict=True):
        code = 0
        for i, letter in enumerate(body):
            code = (code % 27**3) * 27 + letter
            if known[i] < 0:
                score += table[sum(27**k for k in range(1, min(i + 1, 4))) + code]
                count += 1
    return score / max(1, count)


def table(language):
    values = array("d")
    with (PREVIOUS / "assets" / f"lm_{language}.bin").open("rb") as stream:
        values.fromfile(stream, sum(27**n for n in range(1, 5)))
    return values


def stage0():
    checkpoint("STAGE0_START")
    plan_file = HISTORY / "PROTOCOL.json"
    plan = load(plan_file)
    pins = [verify_pin(spec) for spec in (*plan["assets"].values(), plan["engine_freeze"],
            plan["selector"]["r2"], plan["selector"]["guard"])]
    engine = verify_pin(plan["assets"]["refill"], BASE / "fast")
    pins.extend(pin(ROOT / "scripts" / name) for name in
                ("nc1393_fast.h", "mc1383_eval.h", "lb1394_common.py",
                 "pt1436_gate.py", "pt1436_practice.py", "pt1436_watch.py"))

    build_file = ROOT / "results/nodecost2_1393_20261117/BUILD_fast.json"
    build = load(build_file)
    pins += [verify_pin(build["source"]), *map(verify_pin, build["headers"]),
             pin(plan_file), pin(build_file)]
    cases = {}
    tables = {lang: table(lang) for lang in ("en", "fi")}
    for case in (*CASES, NULL):
        specs = plan["cases"][case]
        pins.extend(verify_pin(specs[key]) for key in ("source", "input", "tracker", "witness") if specs[key])
        packet = load(ROOT / specs["source"]["path"])
        info = {"budget_seconds": LIMITS[case], "language": packet["language"]}
        if case != NULL:
            witness = load(ROOT / specs["witness"]["path"])
            physical(witness, packet)
            info["planted_old4"] = old4(witness["plaintext"], packet["crib"], tables[packet["language"]])
        cases[case] = info
    for tag in ("S2_EN_c", "S2_en1"):
        pins.append(pin(PREVIOUS / f"inputs/{tag}.txt"))
    pins.append(pin(PREVIOUS / "runs/S1_EN_c.json.expansions.jsonl"))
    result = replay("replay_original", BASE / "fast")
    checkpoint("STAGE0", **result, verified=pins, matching_engine=engine, cases=cases,
               nominal_width=plan["stage1"]["width"], score_floor=FLOOR)
    need(result["pass_"], "First 150 branch records changed")


def exact():
    from rb1447_build import compile_args
    from rb1447_oracle import audit, packet, sample, toy_table

    checkpoint("STAGE1_EXACT_START")
    need(load(OUT / "STAGE0.json")["pass_"], "Original replay is required")
    built = children([("compile", compile_args(), 120)])
    checked(built)
    off = replay("replay_disabled", WORK / "fast")
    need(off["pass_"], "The modified build changed the 150-record OFF trace")
    checkpoint("STAGE1_REPLAY", **off, built=built["compile"], binary=pin(WORK / "fast"),
               source=pin(WORK / "fast.cpp"))

    calls = []
    for case in CASES:
        tag = f"probe_{case}"
        source = runtime(case, tag, 120)
        calls.append(call(tag, source, 120, flags=("--r2-probe",)))
    done = children(calls)
    checked(done)
    checks = {}
    for case in CASES:
        tag = f"probe_{case}"
        need(load(output(tag))["status"] == "PROBED", f"{case} probe did not complete")
        data = [line.split() for line in output(tag, ".rb.tsv").open()]
        path = [row for row in data if row[0] == "P"]
        samples = [row for row in data if row[0] == "S"]
        score = load(OUT / "STAGE0.json")["cases"][case]["planted_old4"]
        need(len(samples) == 250 and all(float(r[3]) >= float(r[4]) and
             abs(float(r[4]) - score) < 1e-10 for r in data), f"{case} probe undercut the witness")
        need(min(float(r[3]) for r in path) >= FLOOR and int(path[-1][2]) == 642,
             f"{case} plant was pruned before the full plaintext")
        checks[case] = dict(path_states=len(path), random_states=len(samples), score=score,
                            minimum_bound=min(float(r[3]) for r in data),
                            root_bound=float(path[0][3]), child=done[tag],
                            trace=pin(output(tag, ".rb.tsv")))
    checkpoint("PLANT_PROBES", cases=checks, random_states=sum(r["random_states"]
               for r in checks.values()), planted_paths_preserved=len(checks))

    toy_scores = WORK / "inputs" / "toy_old4.bin"
    values = toy_table(toy_scores)
    toys = [sample(i, values, old4) for i in range(24)]
    calls = []
    for i, spec in enumerate(toys):
        tag = f"toy_{i:02d}"
        source = WORK / "inputs" / f"{tag}.txt"
        packet(source, spec, toy_scores, PREVIOUS / "assets/S_en.bin")
        calls.extend((call(f"{tag}_off", source, 20, flags=("--r2-shadow", "--r2-toy")),
                      call(f"{tag}_prune", source, 20, flags=("--r2-prune",))))
    done = children(calls)
    checked(done)
    results = []
    for i, spec in enumerate(toys):
        tag = f"toy_{i:02d}"
        off_tag, prune_tag = f"{tag}_off", f"{tag}_prune"
        for arm in (off_tag, prune_tag):
            need(load(output(arm))["status"] == "ALL", f"{arm} did not exhaust the toy")
        result = audit(output(off_tag, ".rb.tsv"), output(off_tag, ".rb-domains.tsv"),
                       output(off_tag, ".texts.jsonl"), output(prune_tag, ".texts.jsonl"), spec)
        results.append(dict(result, index=i, children=[done[off_tag], done[prune_tag]]))
    checkpoint("TOYS", cases=results, toy_table=pin(toy_scores),
               unpruned=sum(r["off"] for r in results),
               clearing_floor=sum(r["prune"] for r in results),
               states=sum(r["states"] for r in results),
               compatible_pairs=sum(r["supported_completions"] for r in results),
               minimum_slack=min(r["minimum_slack"] for r in results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "exact"))
    args = parser.parse_args()
    watch.setup()
    globals()[args.stage]()


if __name__ == "__main__":
    main()
