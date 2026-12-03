"""Frozen W151 primary generation, scoring, sealing, and evaluation stages."""

import argparse
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json
from itertools import zip_longest
from pathlib import Path
import random
from time import perf_counter

from source import (BOOK, ROOT, Registration, Site, SourcePair, calibration, heldout,
                    registration_tables)
from experiment import (ARMS, PERIODS, REFERENCES, Donor, PacketNull, PairCounter, donor_closure,
                        make_packets, maximum, prediction)
from audit import (check_null, check_w129, literal_closure, literal_counts, literal_fold,
                   literal_groups, literal_rank, verify_library)
from phase import ATLAS, at_least, atlas_rows, mask_runs
from replay import physical_mask_audit
from subprocess import check_output


OUT = ROOT / "results/work/W151"
BULK = ROOT / "generated/work_W151"
NOTE = ROOT / "notes/work/WORK_W151.md"
PRIOR = OUT / "source_prior.json"
RANDOM_PREFIX = "W151|primary|"
KEYS = 40
CLOCK_ARM = {"clock17_copies": 17, "clock34_copies": 34}
PREAMBLE = "## Test as fixed before running"
BODY = "## What was run"


def utc():
    return check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    with path.open("x", encoding="utf-8") as file:
        json.dump(obj, file, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        file.write("\n")


def write_row(file, obj):
    print(json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True), file=file)


def rows(path):
    with path.open(encoding="utf-8") as file:
        yield from map(json.loads, file)


def registration_from_dict(data):
    return Registration(data["length"], Site(**data["anchor"]), data["body"],
                        data["raw_offset"], data["receiving_start"])


def load_donor(data):
    source = data["source"]
    return Donor(registration_from_dict(data["registration"]),
                 SourcePair(tuple(source["words"]), source["runo"], tuple(source["starts"])),
                 tuple(data["glyphs"]))


def policy_digest():
    return sha256(NOTE.read_text().split(PREAMBLE, 1)[1].split(BODY, 1)[0].encode()).hexdigest()


def freeze_source():
    start = utc()
    total, literal = calibration()
    path = PRIOR
    write(path, {"start_utc": start, "end_utc": utc(), "runos": [1, 15],
                 "protocol_sha256": policy_digest(),
                 "pairs": sum(total.values()), "eligible_no_double": sum(literal.values()),
                 "joint_counts": [[length, d, n, literal.get((length, d), 0)]
                                  for (length, d), n in sorted(total.items())]})
    print(f"Frozen {sum(total.values())} source pairs in {len(total)} length/separation cells", flush=True)


def context():
    frozen = json.loads(PRIOR.read_text())
    assert frozen["protocol_sha256"] == policy_digest()
    lookup = {(size, d): n for size, d, n, _ in frozen["joint_counts"]}
    sources, counts = heldout()
    runs = mask_runs(atlas_rows())
    physical_mask_audit(runs)
    proposals, conditions = registration_tables(runs, lookup, sources)
    return lookup, sources, counts, runs, proposals, conditions


def generator():
    start, clock = utc(), perf_counter()
    prior, sources, counts, runs, proposals, _ = context()
    t, l, c, refs = verify_library()
    assert dict(t) == prior and c == counts
    assert {key: n for key, n in l.items()} == {
        (size, d): legal for size, d, _, legal in json.loads(PRIOR.read_text())["joint_counts"] if legal}
    assert {(p.words, p.runo, p.starts) for pairs in sources.values() for p in pairs} == refs
    assert PairCounter(runs).cells == literal_groups()
    keys = 0
    with ((BULK / "primary_packets.jsonl").open("x") as packets,
          (BULK / "primary_oracle.jsonl").open("x") as oracle,
          (BULK / "primary_truth.jsonl").open("x") as truth):
        for index in range(KEYS):
            if perf_counter() - clock >= 1200:
                break
            rounded = index >= 20
            prepared, donors, attempts = make_packets(index, rounded, proposals, sources, RANDOM_PREFIX)
            ordering = list(ARMS)
            random.Random(f"{RANDOM_PREFIX}{index}|order").shuffle(ordering)
            for arm in ordering:
                key = sha256(f"{RANDOM_PREFIX}{index}|case|{arm}".encode()).hexdigest()[:20]
                write_row(packets, {"case": key, "packet": prepared[arm]})
                write_row(oracle, {"case": key, "rounded": rounded,
                                   "donors": [asdict(d) for d in donors] if arm != "neither" else []})
                write_row(truth, {"case": key, "key": index, "arm": arm, "rounded": rounded,
                                  "outside_copy_retries": attempts.get(arm, 1)})
            keys += 1
    write(OUT / "generation.json", {
        "start_utc": start, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock,
        "keys": keys, "expected_keys": KEYS, "seed_prefix": RANDOM_PREFIX,
        "prior_sha256": digest(PRIOR), "protocol_sha256": policy_digest(),
        "book_sha256": digest(BOOK), "atlas_sha256": digest(ATLAS), "library_replay": True,
        "heldout_counts": dict(counts),
        "heldout_by_stratum": [[length, upper, len(pairs)] for (length, upper), pairs in sorted(sources.items())],
        "placement_raw_options_and_weight": [
            [role, rounded, len(w.items), w.cumulative[-1]] for (role, rounded), w in proposals.items()],
        "packet_sha256": digest(BULK / "primary_packets.jsonl"),
        "oracle_sha256": digest(BULK / "primary_oracle.jsonl"),
        "truth_sha256": digest(BULK / "primary_truth.jsonl"),
    })
    print(f"Generated and registered {keys} paired keys", flush=True)


def score_case(packet, donors, rounded, key, counter, prior, conditions, null_file, references=REFERENCES):
    ids = donor_closure(donors)
    observed = counter.count(packet, ids)
    assert ids == dict(literal_closure(donors))
    assert observed == literal_counts(packet, counter.cells, ids)
    a = check_w129(packet, counter.runs, observed)
    fold = {}
    for model, families in (("plain", {}), ("oracle", ids)):
        fold[model] = prediction(packet, counter.cells, families)
        b = literal_fold(packet, counter.cells, families)
        assert b["winner"] == fold[model]["winner"]
        assert max(abs(x - y) for x, y in zip(b["losses"], fold[model]["losses"])) < 1e-12
    assert a["winner"] == fold["plain"]["winner"]
    assert max(abs(x - y) for x, y in zip(a["losses"], fold["plain"]["losses"])) < 1e-12
    null = PacketNull(packet, counter.cells, donors, conditions, rounded)
    rng = random.Random(f"{RANDOM_PREFIX}{key}|null")
    tails = {"plain": 1, "oracle": 1}
    targets = {variant: maximum(by_region["all"]) for variant, by_region in observed.items()}
    for index in range(references):
        drawn, drawn_donors = null.draw(rng)
        families = donor_closure(drawn_donors)
        counts = counter.count(drawn, families)
        replay = index < 8
        if replay:
            assert families == dict(literal_closure(drawn_donors))
            assert counts == literal_counts(drawn, counter.cells, families)
            check_null(packet, drawn, counter.cells, donors, drawn_donors, rounded, prior)
            write_row(null_file, {"case": key, "index": index, "packet": drawn,
                                  "receivers": [asdict(d.registration) for d in drawn_donors]})
        for v in tails:
            current = maximum(counts[v]["all"])
            tail = current is not None and targets[v] is not None and at_least(current, targets[v])
            if replay:
                assert tail == literal_rank(counts[v]["all"], observed[v]["all"])
            tails[v] += tail
    declarations = {v: fold[v]["winner"] if tails[v] <= 10 and targets[v] is not None else None
                    for v in tails}
    return {"case": key, "reference_count": references, "observed_counts": observed,
            "fold": fold, "tail_numerators": tails, "declarations": declarations,
            "mobility": null.mobility(), "independent_null_replays": 8}


def scorer():
    start, wall = utc(), perf_counter()
    prior, _, _, runs, _, conditions = context()
    counter = PairCounter(runs)
    packets = rows(BULK / "primary_packets.jsonl")
    oracles = rows(BULK / "primary_oracle.jsonl")
    scored = 0
    with ((BULK / "primary_predictions.jsonl").open("x") as predictions,
          (BULK / "primary_nulls.jsonl").open("x") as first_nulls):
        for record, registration in zip_longest(packets, oracles):
            assert record is not None and registration is not None
            if scored % len(ARMS) == 0 and perf_counter() - wall >= 1200:
                break
            key = record["case"]
            assert key == registration["case"]
            packet = tuple(tuple(body) for body in record["packet"])
            donors = tuple(load_donor(d) for d in registration["donors"])
            prediction = score_case(packet, donors, registration["rounded"], key,
                                    counter, prior, conditions, first_nulls)
            write_row(predictions, prediction)
            scored += 1
            if scored % 16 == 0:
                print(f"Primary scoring and independent replay {scored}/{KEYS * len(ARMS)}", flush=True)
    scripts = [Path(__file__), Path(__file__).with_name("source.py"), Path(__file__).with_name("experiment.py"),
               Path(__file__).with_name("audit.py")]
    imports = [ROOT / "scripts/work/W129" / f"{stem}.py" for stem in
               ("phase", "cross_region", "observable17", "replay", "run", "stress", "nonzero17", "no_double")]
    write(OUT / "prediction_seal.json", {
        "start_utc": start, "end_utc": utc(), "elapsed_seconds": perf_counter() - wall,
        "scored": scored, "expected": KEYS * len(ARMS), "reference_draws_each": REFERENCES,
        "protocol_sha256": policy_digest(), "script_sha256": {str(p.relative_to(ROOT)): digest(p) for p in scripts + imports},
        "predictions_sha256": digest(BULK / "primary_predictions.jsonl"),
        "null_replay_sha256": digest(BULK / "primary_nulls.jsonl"),
    })
    print(f"Sealed {scored} predictions", flush=True)


def aggregate(scored):
    result = {}
    for arm in ARMS:
        goal = CLOCK_ARM.get(arm)
        result[arm] = {}
        for variant in ("plain", "oracle"):
            result[arm][variant] = {}
            for band in ("all", "unrounded", "rounded"):
                items = [row for row in scored if row["arm"] == arm and
                         (band == "all" or row["rounded"] == (band == "rounded"))]
                counts = Counter(r["declarations"][variant] for r in items)
                folds = Counter(r["fold"][variant]["winner"] for r in items)
                result[arm][variant][band] = {
                    "n": len(items), "declarations_17_34_abstain": [counts[17], counts[34], counts[None]],
                    "unthresholded_fold_17_34": [folds[17], folds[34]],
                    "correct": counts[goal], "flags": counts[17] + counts[34],
                }
    qualified = {}
    for variant in ("plain", "oracle"):
        qualified[variant] = all(
            summary["n"] == KEYS and (summary["correct"] >= 30 if arm in CLOCK_ARM else summary["flags"] <= 3)
            for arm in ARMS if (summary := result[arm][variant]["all"])
        )
    return result, qualified


def evaluate():
    start = utc()
    generation = json.loads((OUT / "generation.json").read_text())
    seal = json.loads((OUT / "prediction_seal.json").read_text())
    assert digest(BULK / "primary_predictions.jsonl") == seal["predictions_sha256"]
    assert digest(BULK / "primary_truth.jsonl") == generation["truth_sha256"]
    evaluation = {r["case"]: r for r in rows(BULK / "primary_truth.jsonl")}
    joined = [dict(row, **{k: v for k, v in evaluation[row["case"]].items() if k != "case"})
              for row in rows(BULK / "primary_predictions.jsonl")]
    assert len(joined) == seal["scored"]
    result, qualified = aggregate(joined)
    write(OUT / "primary.json", {"start_utc": start, "end_utc": utc(), "eligible": qualified,
                                 "summary": result, "rows": joined})
    print(json.dumps({"eligible": qualified, "summary": {
        arm: {v: y["all"] for v, y in stats.items()} for arm, stats in result.items()}}, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "generate", "score", "evaluate"))
    name = parser.parse_args().stage
    {"freeze": freeze_source, "generate": generator, "score": scorer, "evaluate": evaluate}[name]()


if __name__ == "__main__":
    main()
