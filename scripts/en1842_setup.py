"""Replay archived Eye comparison cases and freeze step 1842 before scoring."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from random import Random

import en1840_measure as old

ROOT = old.ROOT
OUT = ROOT / "results/editneigh2_1842_20261126"
REL = OUT.relative_to(ROOT)
TEMP = OUT / "generated"
START_UTC = "2026-11-26T13:50:13+00:00"
STAGE_SECONDS = (1200, 1200, 3000, 1200)
PRIOR = "results/editneigh_1840_20261126"
PRIOR_FREEZE = "3efbea9ce"
PRIOR_RESULT = "428b46c9e"
BUILDER_REVISIONS = {"scripts/el1774_model.py": "5002df50e",
                     "scripts/nj1775_model.py": "e0a7eebed"}
D = "d_extra_u"
D_RULE = ("Use step 1267's 29 original U windows minus the original 18 S3 window IDs, "
          "cross-checked against step 1251's stable IDs. Merge only these extra windows by "
          "message pair and offset. Apply 1840's leave-one-out unique plurality in both "
          "directions and deduplicate agreeing target predictions. Exclude targets "
          "already in C or B. Take all remaining defined mismatches. D is a separate "
          "secondary panel and needs the same fresh bilingual power check. A panel "
          "with fewer than four cases cannot stage four planted misreads.")
FILES = ("scripts/en1842_setup.py", "scripts/en1842_run.py")
SEED_PURPOSES = ("text", "readers", "key", "positions", "edits", "misread/m2", "misread/m4")
DRAWS = 100_000


def write(name, value):
    temporary = TEMP / f"en1842_{name}.tmp"
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    temporary.replace(OUT / name)


def archived(revision, path):
    payload = old.git("show", f"{revision}:{path}")
    assert (ROOT / path).read_bytes() == payload, path
    return old.pin(path)


def clock(event, deadline, **details):
    now = old.awake()
    start = old.read(OUT / "START.json")["awake_anchor"]
    with (OUT / "CLOCK.jsonl").open("ab") as stream:
        stream.write(old.dump(dict(event=event, utc=datetime.now(timezone.utc).isoformat(),
                                   awake_seconds=round(now - start, 6),
                                   deadline_awake=deadline, **details)))
    if now >= deadline:
        raise TimeoutError(f"Awake deadline at {event}")


def stage_start(stage):
    anchor = old.read(OUT / "START.json")["awake_anchor"]
    deadline = min(anchor + 9000, (anchor if stage == 0 else old.awake()) + STAGE_SECONDS[stage])
    clock(f"stage{stage}_start", deadline)
    return deadline


def stage_deadline(stage):
    starts = [json.loads(line) for line in (OUT / "CLOCK.jsonl").read_text().splitlines()]
    return next(row["deadline_awake"] for row in starts if row["event"] == f"stage{stage}_start")


def cases():
    original, audit = old.assemble()
    packet, _, _, _ = old.rebuild()
    index = old.read(old.WINDOWS)
    contract = old.read(old.REPAIRS)["selections"]
    assert contract["U"]["original_windows"] == [
        index["windows"][i] for i in index["selections"]["U"]
    ]
    s3_ids = set(index["selections"]["S3"])
    windows = [w for w in contract["U"]["original_windows"] if w["id"] not in s3_ids]
    assert len(windows) == 11
    extra, census = old.scan(packet, list(old.aligned_runs(windows)))
    blocked = {tuple(row["target"]) for name in (old.C, old.B) for row in original[name]}
    selected = {old.C: original[old.C], old.B: original[old.B],
                D: [row for row in extra if tuple(row["target"]) not in blocked]}
    return selected, audit, original, windows, census


def stage0():
    TEMP.mkdir(parents=True, exist_ok=True)
    if not (OUT / "START.json").exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write("START.json", dict(utc=START_UTC, awake_anchor=old.awake() - elapsed,
                                 anchor_method="CLOCK_UPTIME_RAW backdated from first UTC clock check "
                                               "on the continuously awake Mac",
                                 max_awake_seconds=9000, step=1842, lane=3, workers=1))
        write("D_RULE.json", dict(rule=D_RULE, written_utc=datetime.now(timezone.utc).isoformat()))
    deadline = stage_start(0)
    assert old.read(OUT / "D_RULE.json")["rule"] == D_RULE
    parent = old.read(f"{PRIOR}/PROTOCOL.json")
    previous = old.read(f"{PRIOR}/STAGE0.json")
    prior_pins = [archived(PRIOR_FREEZE, f"{PRIOR}/{name}.json") for name in ("PROTOCOL", "STAGE0")]
    prior_pins += [archived(PRIOR_RESULT, f"{PRIOR}/{name}.json") for name in ("PILOT", "REPLAY")]
    builder_pins = [archived(rev, path) for path, rev in BUILDER_REVISIONS.items()]
    assert all(old.pin(row["path"]) == row for row in parent["code"] + previous["inputs"])
    for path in ("scripts/en1840_measure.py", "scripts/en1840_pilot.py"):
        archived(PRIOR_FREEZE, path)
    old_pilot = old.read(f"{PRIOR}/PILOT.json")
    old_replay = old.read(f"{PRIOR}/REPLAY.json")
    assert len(old_pilot["records"]) == old_replay["practice_decks"] == 20
    assert not old_pilot["eye_hit_counts_opened"] and not old_replay["eye_scores_opened"]
    assert not old_pilot["advance"] and old_replay["gate"] == "SKIPPED_BY_POWER_RULE"

    tip = old.git("rev-parse", "origin/main").decode().strip()
    # Audit post-1840 tracked filenames and narrowly scoped ledger changes.
    changed = old.git("diff", "--name-only", f"{PRIOR_RESULT}..{tip}").decode().splitlines()
    ledger = old.git("diff", "--unified=0", f"{PRIOR_RESULT}..{tip}", "--", "notes/EYE_FACTS.md",
                     "notes/IDEAS.md", "data/research-map.json").decode()
    mentions = [line for line in ledger.splitlines() if line.startswith("+") and
                any(term in line.lower() for term in ("editneigh", "direction-neighbour", "misread"))]
    assert not any(path.startswith(f"{PRIOR}/") for path in changed)
    assert all("1840" in line or "loose" in line or
               "direction changes in the looser comparison" in line for line in mentions)
    assert not any(path.startswith("results/editneigh") for path in changed)

    lane2_pins, lane2 = old.lane2_inputs()
    broad, narrow = old.neighbour_map()
    labels = lane2["GLYPH_NEIGHBOURS"]["labels"]
    assert {row["label"] for row in labels} == old.LABELS
    assert all(tuple(row["digits"]) == old.digits(row["label"]) and
               row["undetectable"] == len(broad[row["label"]]) and
               narrow[row["label"]] <= broad[row["label"]] for row in labels)
    assert sum(map(len, broad.values())) == lane2["GLYPH_NEIGHBOURS"]["total_inside"]
    assert lane2["PROTOCOL"]["scope"].startswith("Synthetic")

    selected, audit, original, windows, census = cases()
    assert old.digest(original) == parent["case_sha256"] == previous["sealed_case_sha256"]
    assert audit["scan"] == previous["scan"]
    assert (audit["scan"]["mismatch_rows"], audit["scan"]["tied_prediction"],
            audit["scan"]["runs"], len(selected[old.C]), len(selected[old.B])) == (17, 2, 12, 15, 36)
    receipt = dict(
        predecessor=dict(freeze=PRIOR_FREEZE, result=PRIOR_RESULT, receipts=prior_pins,
                         code=parent["code"], inputs=previous["inputs"], builder_code=builder_pins),
        ledger=dict(through=tip, changed_paths=changed, relevant_added_lines=len(mentions),
                    finding="The post-1840 ledger folds in the sealed result; no later opening found."),
        lane2=lane2_pins, physical_directions=audit["physical_eyes"],
        body_glyphs=sum(audit["body_lengths"]), body_names=audit["body_names"],
        scan=audit["scan"], c_ties="Two tied directional predictions are excluded before scoring.",
        fork_distinct_pairs=audit["distinct_fork_label_pairs"],
        d_rule=old.pin(REL / "D_RULE.json"), d_windows=windows, d_scan=census,
        counts={name: len(rows) for name, rows in selected.items()},
        outside_no_double_support={name: sum(row["y"] not in old.allowed(row) for row in rows)
                                   for name, rows in selected.items()},
        case_sha256=old.digest(selected), original_case_sha256=old.digest(original),
        graph_sha256=old.digest({x: sorted(ys) for x, ys in narrow.items()}),
        eye_scores_opened=False,
    )
    assert receipt["graph_sha256"] == parent["graph_sha256"]
    write("STAGE0.json", receipt)
    clock("stage0_complete", deadline, counts=receipt["counts"], eye_scores_opened=False)
    print(receipt["counts"], receipt["outside_no_double_support"])


def seed(label):
    return int.from_bytes(sha256(f"EDITNEIGH1842/{label}".encode()).digest()[:8], "big")


def freeze():
    deadline = stage_deadline(1)
    clock("stage1_freeze_check", deadline)
    stage0 = old.read(OUT / "STAGE0.json")
    assert not any(stage0["outside_no_double_support"].values())
    parent = old.read(f"{PRIOR}/PROTOCOL.json")
    old_seeds = {s for row in old.read(f"{PRIOR}/PILOT.json")["records"] for s in row["seed"].values()}
    assert len(old_seeds) == 140
    panels = [old.C] + ([D] if stage0["counts"][D] >= 4 else [])
    tags = [f"{lang}/{index}" for lang in ("en", "fi") for index in range(10)]
    seeds = {}
    for panel in panels:
        seeds[panel] = {tag: {name: seed(f"{panel}/{tag}/{name}") for name in SEED_PURPOSES}
                        for tag in tags}
    new_seeds = [s for group in seeds.values() for deck in group.values() for s in deck.values()]
    assert len(set(new_seeds)) == len(new_seeds) and set(new_seeds).isdisjoint(old_seeds)
    renaming_seed = seed("shared-renaming-draws")
    assert renaming_seed not in old_seeds and renaming_seed not in new_seeds
    write("SEEDS.json", dict(rule="Unsigned first 64 bits of SHA256('EDITNEIGH1842/' + label), "
                                 "big endian.", decks=seeds, renaming=renaming_seed,
                             previous_seed_count=len(old_seeds), overlap_with_step_1840=0))
    protocol = dict(
        step=1842, version=1, workers=1, status="FROZEN_BEFORE_PRACTICE_OR_EYE_SCORES",
        pins=[old.pin(REL / name) for name in ("START.json", "D_RULE.json", "STAGE0.json", "SEEDS.json")]
             + [old.pin(path) for path in FILES],
        case_counts=stage0["counts"], case_sha256=stage0["case_sha256"],
        primary=old.C, control=old.B, secondary=D,
        case_rule={old.C: parent["case_rule"]["c"], old.B: parent["case_rule"]["b"], D: D_RULE},
        graph=parent["graph"], graph_sha256=stage0["graph_sha256"],
        statistic="Count x/y pairs differing by exactly one numeric step in one base-5 digit, "
                  "without wrap. Repeated pairs count with multiplicity.",
        poisson_binomial=parent["null"],
        renaming=dict(draws=DRAWS, seed=renaming_seed,
                      algorithm="Python random.Random(seed).shuffle a new ordered 0..82 list for "
                                "each draw. Use one bijection across every case of a packet. "
                                "Use the same deterministic draw bank across panels and packets.",
                      constraints="Hold case selection, x/y/context equality relations and the "
                                  "excluded label sets fixed. Equivalently rename graph edges "
                                  "while labels and no-doubles exclusions stay in place. Log "
                                  "unsupported predictions as in 1840.",
                      tail="Inclusive Monte Carlo upper tail (1 + number at or above observed) / "
                           "(1 + draws). Empirical mean and exact marginal mean both reported."),
        acceptance=dict(min_hits=3, max_each_tail="1/100", min_m4_flags_each_language=8,
                        max_m0_flags_each_language=1, decks_each_language=10,
                        global_open="Open B only if the primary C passes. C failure stops all Eye "
                                    "scoring. Open D only if C and D both pass."),
        pilot=dict(panels=panels, books=parent["pilot"]["books"], frame=parent["frame"],
                   builder=parent["pilot"]["builder"],
                   placement="Use 1840's placements function to choose the panel's target count "
                             "of distinct nonadjacent synthetic copy cells beyond the opening. "
                             "Read the original copied letter at the same live state as y.",
                   variants=parent["pilot"]["contamination"],
                   pair_structure="Each practice panel matches its Eye target count and uses "
                                  "supplied alignments and counterfactual reads, as in 1840. "
                                  "It does not match the Eye mismatch graph or rerun plurality.",
                   d_plan="For D use only the extra windows in the source builder, with the same "
                          "opening frame and with no overlap against C/B in the Eye set. "
                          "Use the same bank laws and separate predeclared seed labels.",
                   m2="Two-misread power is diagnostic. Channel-infeasible draws count as "
                      "unflagged with no replacement."),
        budget=dict(awake_seconds=9000, stage_seconds=STAGE_SECONDS),
    )
    write("PROTOCOL.json", protocol)
    clock("stage1_frozen_local", deadline, eye_scores_opened=False, practice_scored=False)


def confirm_freeze(revision):
    archived(revision, str(REL / "PROTOCOL.json"))
    protocol = old.read(OUT / "PROTOCOL.json")
    assert all(archived(revision, record["path"]) == record for record in protocol["pins"])
    stage0 = old.read(OUT / "STAGE0.json")
    prior = stage0["predecessor"]
    assert all(old.pin(record["path"]) == record
               for record in prior["code"] + prior["inputs"] + prior["receipts"]
               + prior["builder_code"] + stage0["lane2"])
    old.git("merge-base", "--is-ancestor", revision, "origin/main")
    return protocol


def pushed(revision):
    confirm_freeze(revision)
    clock("stage1_pushed", stage_deadline(1), freeze_revision=revision)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1-start", "freeze", "pushed"))
    parser.add_argument("revision", nargs="?")
    args = parser.parse_args()
    if args.stage == "stage0":
        stage0()
    elif args.stage == "stage1-start":
        stage_start(1)
    elif args.stage == "freeze":
        freeze()
    else:
        pushed(args.revision)
