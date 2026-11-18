"""Write the 3/8 practice verdict, lane-3 proposal when earned, and shared ledger."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import posixpath
import re
import shutil

from lb1394_common import GIB, ROOT, load, pin, verify_pin, write
from pt1436_gate import physical
from pt1436_practice import BASE_WIDTH, CASES, NULL, PLAN, PREFIXES, STAGE1_CAP, STAGE2_CAP, path
from pt1436_watch import OUT, WORK, checkpoint, setup

DATE = "2026-11-18"
NOTE = ROOT / "notes/PASS716TO38_20261118.md"
GATE = "results/freshgate716c_1412_20261118"
OUT_REL = OUT.relative_to(ROOT)
SENTINEL = "<!-- BEGIN_PASS716TO38_1436 -->"
SEALS = ("9b2966c3a", "1be683558", "58db3541a")


def optional(name):
    path = OUT / f"{name}.json"
    return load(path) if path.exists() else {}


def next_task(ready, failures, disagreement):
    if disagreement:
        return "Reconcile the first differing fi0 certificate or sealed gate check with the published freeze."
    if ready:
        return "Freeze and seal four fresh 3/8 prefix plants and a matched null for the lane 3 gate."
    counts = Counter(failures.values())
    if counts["pruning"] and counts["pruning"] >= max(counts.values()):
        return ("Test a shallow-branch reservation at the same memory ceiling and measure whether "
                "it preserves the planted branch at the observed eviction depths.")
    if counts["selection"] and counts["selection"] >= max(counts.values()):
        return ("Compare the score margins of verified near-exact and incorrect certificates "
                "on a separate 3/8 practice cohort.")
    return ("Test a fixed schedule that periodically expands the oldest queued branch "
            "on the time-limited 3/8 practice plants at the same width.")


def handoff(first, pilots):
    protocol = pin(PLAN)
    widened = max(pilots["widths"].values(), default=BASE_WIDTH)
    has_second = first["c1_passes"] < 3 or not first["results"][NULL].get("null_clean")
    passes = [dict(width=BASE_WIDTH, seconds=STAGE1_CAP)]
    if has_second:
        passes.append(dict(width=widened, seconds=STAGE2_CAP))
    # A fresh evaluator cannot decide beam width with the original planted key.
    # Apply the same fixed schedule to each fresh case and use the earliest qualifying return.
    # Qualification here means the selector returned, without inspecting the answer.
    search_hours = 2*sum(p["seconds"] for p in passes)/3600 + STAGE1_CAP/3600
    proposed = dict(
        name="fresh38_pass716to38_1436", source_step=1436, lane=3, status="READY_TO_FREEZE",
        protocol=protocol, engine=load(PLAN)["engine"], input_prefixes=list(PREFIXES),
        planted_cases=["en0", "en1", "fi0", "fi1"], matched_nulls=1, workers=2,
        runtime_flags=[], tracker=False, decoder_schedule=passes,
        null=dict(width=widened if has_second else BASE_WIDTH, seconds=STAGE1_CAP),
        estimated_awake_hours=round(search_hours + .2, 2),
        selector=load(PLAN)["selector"],
        selection_order="First C1 return in the fixed schedule. Otherwise abstain.",
        success=dict(plants=3, minimum_correct=1007, exact_replay_messages=9,
                     residuals_certified=True, null_must_abstain=True, null_readable_certificates=0),
    )
    schedule = " then ".join(f"{p['seconds']:,} s at nominal width {p['width']:,}" for p in passes)
    text = f"""# Proposed fresh 3/8 gate for lane 3

Freeze the pinned 1393 engine, 1394 tables, no runtime flags and C1 before
generating two new English and two new Finnish 29-card L1249 puzzle plants.
Supply the same nine prefixes, 385 of 1,027 letters, and the fixed readers.
Keep names and moves unknown. Match the null by shuffling a suffix while
holding its known prefixes fixed.

Run each plant for {schedule}. With two schedules, stop after the first C1
return. Use the same predeclared schedule for all languages. The matched
null gets {STAGE1_CAP:,} s at nominal width {proposed['null']['width']:,}.
Keep the old four-gram floor at −2.46 and the archived guarded R0 margins.
The native byte ceiling determines each packet's actual frontier capacity.

Use two workers and allow about **{proposed['estimated_awake_hours']:.2f} awake
hours** including closeout. The revealed practice runs used a planted-key
observer. A fresh run has no observer file, and any second width is fixed
across the cohort before packet generation. Seal the outputs before the
evaluator opens the answers. Independently replay both legal keys against
all nine messages and apply the 1,007/1,027 threshold on at least three
plants. A clean null abstains and has zero certificates at the floor.

[Practice freeze](PROTOCOL.json) · [First panel](STAGE1.json) · [Retry panel](STAGE2.json)
"""
    (OUT / "HANDOFF.md").write_text(text)
    write(OUT / "REQUEST_READY.json", proposed)
    return proposed


def queued_at_cap(result):
    trace = result.get("trace") or {}
    visible = trace.get("last_visible")
    if trace.get("state") != "queued_or_in_flight" or visible is None:
        return None
    # Each expansion can pop at most one higher-priority state. A lower-priority
    # eviction cannot remove a state above the planted one while it remains live.
    pops = result["expanded"] - visible["observed_before"] + 1
    minimum_rank = visible["rank"] - pops
    if minimum_rank > 0:
        return dict(**visible, last_expanded=result["expanded"], minimum_final_rank=minimum_rank)
    return None


def same_width_prefixes(first, second):
    checks = {}
    for tag, retry in second.get("results", {}).items():
        baseline = first.get("results", {}).get(tag, {})
        if (retry.get("width") != baseline.get("width") or
                "CHILD_INCOMPLETE" in (retry.get("status"), baseline.get("status"))):
            continue
        left = path(f"S1_{tag}", ".expansions.jsonl")
        right = path(f"S2_{tag}", ".expansions.jsonl")
        digest = hashlib.sha256()
        matched = 0
        first_difference = None
        with left.open("rb") as a, right.open("rb") as b:
            for pair in zip(a, b):
                if any(not line.endswith(b"\n") for line in pair):
                    break
                if pair[0] != pair[1]:
                    first_difference = matched + 1
                    break
                digest.update(pair[0])
                matched += 1
        checks[tag] = dict(matched_complete_records=matched, sha256=digest.hexdigest(),
                           first_difference=first_difference)
    return checks


def stage3():
    checkpoint("STAGE3_START")
    first, second = optional("STAGE1"), optional("STAGE2")
    gate = [optional("STAGE0_AUDIT"), optional("STAGE0_REPLAY"), optional("STAGE0_PRACTICE")]
    disagreement = any(row.get("status") == "ERROR" for row in gate[:2])
    merged = {tag: second.get("results", {}).get(tag, first.get("results", {}).get(tag, {}))
              for tag in CASES}
    failures = {tag: row.get("link", "unrun") for tag, row in merged.items() if not row.get("success")}
    ready = second.get("ready") is True and not disagreement
    proofs = {}
    plan = load(PLAN) if PLAN.exists() else None
    if plan:
        for tag, row in merged.items():
            if not row.get("success"):
                continue
            case = plan["cases"][tag]
            packet = load(ROOT / verify_pin(case["source"])["path"])
            answer = physical(load(ROOT / verify_pin(case["witness"])["path"]), packet)
            selected = row["C1"]
            witness = verify_pin(selected["witness"])
            alternative = physical(load(ROOT / witness["path"]), packet)
            residuals = [i for i, (a, b) in enumerate(zip(answer, alternative, strict=True)) if a != b]
            if len(answer) - len(residuals) != selected["correct"]:
                raise ValueError(f"{tag} residual count differs from the practice grade")
            proofs[tag] = dict(correct=selected["correct"], residual_positions_zero_based=residuals,
                               plant_and_return_replayed_messages=9, selected_witness=witness)
    proof_queue = {stage: {tag: proof for tag, row in panel.get("results", {}).items()
                            if (proof := queued_at_cap(row))}
                   for stage, panel in (("stage1", first), ("stage2", second))}
    proposal = handoff(first, optional("STAGE2_PILOTS")) if ready else None
    checkpoint("STAGE3", status="HANDOFF_READY" if ready else
               "STAGE0_DISAGREEMENT" if disagreement else "NO_HANDOFF",
               cases={tag: dict(link=row.get("link", "unrun"), passed=bool(row.get("success")))
                      for tag, row in merged.items()},
               clean_null=second.get("clean_null"), stage0_disagreement=disagreement,
               next=next_task(ready, failures, disagreement), proposal=proposal, equivalence=proofs,
               queued_at_cap=proof_queue, same_width_branch_prefixes=same_width_prefixes(first, second))


def scored(row, key):
    if not row:
        return "—"
    if row.get("selection_evaluable") is False or row["status"] == "CHILD_INCOMPLETE":
        return "unevaluable"
    target = row.get(key)
    if not target:
        return "abstain"
    correct = target.get("correct")
    return f"{correct:,}/1,027" if correct is not None else "return"


def panel_table(first, second):
    lines = ["|Stage / case|Status|Certificates|Best correct|C1|R2|Finding|",
             "|---|---|---:|---:|---|---|---|"]
    for stage, results in ((1, first), (2, second)):
        for case in (*CASES, NULL):
            row = results.get(case, {})
            if not row:
                label = "carried from Stage 1" if stage == 2 and first.get(case, {}).get("success") else "unrun"
                lines.append(f"|{stage} / {case}|{label}|—|—|—|—|—|")
                continue
            certs = row.get("certificates")
            best = row.get("best_correct")
            cert = f"{certs:,}" if certs is not None else "—"
            accuracy = f"{best:,}/1,027" if best is not None else "—"
            if best is not None and not row.get("best_is_exact_max"):
                accuracy = "≥" + accuracy
            trace = row.get("trace") or {}
            link = row.get("link") or ("clean" if row.get("null_clean") else "unevaluable or readable")
            if trace.get("state") == "pruned":
                evict = trace.get("eviction_decision")
                origin = trace.get("creation_decision")
                origin_detail = (f", created by {origin['node']} at "
                                 f"{origin['letter']}/{origin['cell']}"
                                 f"{' inverse' if origin['inverse'] else ' forward'}") if origin else ""
                where = (f", evicted at expansion {evict['node']} ({evict['letter']}/{evict['cell']}"
                         f"{' inverse' if evict['inverse'] else ' forward'})") if evict else ""
                link += f", planted depth {trace['depth']}{origin_detail}{where}"
            elif trace.get("state") == "queued_or_in_flight":
                rank = (trace.get("last_visible") or {}).get("rank")
                state = "queued" if queued_at_cap(row) else "queued or in flight"
                link += f", {state} at depth {trace.get('depth')}, last rank {rank}"
            if row.get("C1_rule") == "guarded R0":
                link += ", guarded R0"
            lines.append(f"|{stage} / {case}|{row['status']}|{cert}|{accuracy}|"
                         f"{scored(row, 'C1')}|{scored(row, 'R2')}|{link}|")
    return "\n".join(lines)


def verdict(first, second, final):
    stage1 = first.get("c1_passes", 0)
    combined = second.get("combined_passes", 0)
    if final.get("stage0_disagreement"):
        return "The independent verification disagreed with the sealed 7/16 gate."
    if final["status"] == "HANDOFF_READY":
        return f"The 7/16 engine reached 98% on {combined}/4 three-eighths practice plants under C1, with a clean shuffle."
    if not second:
        return "The 3/8 transfer result remains incomplete."
    return (f"The 7/16 engine reached 98% on {stage1}/4 three-eighths practice plants at its frozen width "
            f"and {combined}/4 after the prescribed retries.")


def tracked_row(first, second, final):
    data = list(second.get("results", {}).values()) + list(first.get("results", {}).values())
    widths = sorted(set(row["width"] for row in data if "width" in row))
    settings = ", ".join(f"{n:,}" for n in widths) or "20,000 planned"
    result = (f"Revealed C1 {first['c1_passes']}/4 at frozen width, "
              f"{second['combined_passes']}/4 after retries, "
              f"{'clean' if second.get('clean_null') else 'unevaluable or readable'} final shuffle."
              if first and second else "Transfer ungraded.")
    return ("|2026-11-18 / 1436|Frozen 1393 + 1394 R2 / guarded R0, L1249, "
            "29 cards, names and moves unknown, supplied readers|3/8 (385/1,027)|"
            f"{result}|1,200 then up to 2,400 s, nominal widths {settings}|")


def report(first, second, final):
    gate = optional("STAGE0_AUDIT")
    replay = optional("STAGE0_REPLAY")
    controls = optional("STAGE0_PRACTICE")
    pilots = optional("STAGE2_PILOTS")
    start = optional("START")
    gate_agreed = gate.get("status") == replay.get("status") == "PASS"
    detail = (f"The independent gate check agreed at all four cutoffs. Every selected plant text "
              f"matched all 1,027 letters and replayed nine messages. The null was UNSAT with "
              f"zero certificates. The fi0 rerun exhausted its beam in "
              f"{replay['detail']['timing']['seconds']:.1f} s and reproduced the selected "
              f"certificate byte for byte and the same R2 return."
              if gate_agreed else "The independent gate replay or comparison failed. See the Stage 0 receipts.")
    source = (f"All {len(controls.get('fixed_key', {}))} practice keys independently replayed all "
              f"1,027 letters across nine messages, and the legal wrong-row control was "
              f"{controls.get('wrong_row', {}).get('status', 'ungraded')}. The sealed 7/16 and practice "
              f"3/8 sets both supply prefixes only. The former gives 449 letters. The latter "
              f"gives 385, using prefixes {', '.join(map(str, PREFIXES))}. The packet adapter "
              f"keeps the same messages and unknown-key engine.")
    width_notes = []
    for tag, p in pilots.get("projections", {}).items():
        if "measured_rss" in p:
            chosen = pilots["widths"][tag]
            width_notes.append(f"{tag} sampled {p['measured_rss']/GIB:.2f} GiB, chose {chosen:,}")
        else:
            width_notes.append(f"{tag} had no evaluable pilot sample")
    width_text = ("The 120 s widening pilots gave these samples. " + ". ".join(width_notes) + ". "
                  "The binary applies a 1 GiB frontier cap at every tested wider nominal setting, "
                  "so 4×, 8× and 16× can have the same effective width." if width_notes else
                  "The retry rule widens only for a planted branch evicted by the beam.")
    timed = [second.get("results", {}).get(tag) for tag in CASES
             if final["cases"][tag]["link"] == "time"]
    saturation = [f"{row['case']} peaked at {row['frontier_peak']:,} of {row['frontier_cap']:,} slots"
                  for row in timed if row and row.get("frontier_peak") is not None]
    if saturation:
        width_text += " " + ". ".join(saturation) + "."
    prefixes = final.get("same_width_branch_prefixes", {})
    if prefixes and all(p["first_difference"] is None for p in prefixes.values()):
        width_text += " The same-width retries reproduced every branch record in their shared search prefixes."
    limits = ("The native observer records the complete planted key's compatible choices. "
              "It adds bookkeeping to the timed search. A capped case can end inside a branch. "
              "Each selected plant text was checked against the original nine ciphertexts with both "
              "legal keys. The practice inputs were previously revealed. The puzzle's Eye inputs "
              "were outside the run.")
    readability = any((row.get("readable_certificates") or 0) > 0
                      for results in (first.get("results", {}), second.get("results", {}))
                      for tag, row in results.items() if tag in CASES)
    if readability:
        headline = "**Readable synthetic practice text appeared.** "
    elif gate_agreed:
        headline = "**Readable synthetic text was reproduced in the 7/16 check.** "
    else:
        headline = ""
    if final.get("stage0_disagreement"):
        headline = ""
    replayed = [f"{tag} returned {proof['correct']:,}/1,027"
                + (f" with {len(proof['residual_positions_zero_based'])} certified differences"
                   if proof["residual_positions_zero_based"] else " exactly")
                for tag, proof in final.get("equivalence", {}).items()]
    proof_note = (". ".join(replayed) + f". [Equivalence and queue checks](../{OUT_REL}/STAGE3.json)"
                  if replayed else "")
    lines = [
        "# PASS716TO38 · step 1436", "", headline + verdict(first, second, final), "",
        detail + f" [Gate grade](../{GATE}/JOB_GRADE.json) · [Independent check](../{OUT_REL}/STAGE0_AUDIT.json)"
        f" · [Bitwise replay](../{OUT_REL}/STAGE0_REPLAY.json)", "",
        source + f" [Control and input pins](../{OUT_REL}/STAGE0_PRACTICE.json)", "",
        panel_table(first.get("results", {}), second.get("results", {})), "",
        width_text + f" [Frozen protocol](../{OUT_REL}/PROTOCOL.json)"
        f" · [Stage 1](../{OUT_REL}/STAGE1.json) · [Stage 2](../{OUT_REL}/STAGE2.json)", "",
        limits + (" " + proof_note if proof_note else ""), "",
        f"Started at {start.get('utc', 'unrecorded')} with "
        f"{start.get('first_free_bytes', 0)/GIB:.1f} GiB free. "
        "Each solver used one worker, with a 4 GiB RSS watchdog and a 6 GiB launch disk floor. "
        f"The control rerun replaced five initial launch receipts. [Preflight accounting](../{OUT_REL}/PREFLIGHT_REPEAT.json)", "",
        f"NEXT: {final['next']}", "",
    ]
    NOTE.write_text("\n".join(lines))
    return tracked_row(first, second, final)


def move_pending_links(text):
    def replace(match):
        absolute = posixpath.normpath(posixpath.join("notes/pending", match[1]))
        return "](" + posixpath.relpath(absolute, "notes") + ")"
    return re.sub(r"\]\((\.\./[^)]+)\)", replace, text)


def fold_pending(ledger):
    directory = WORK / "pending"
    directory.mkdir(exist_ok=True)
    stamp_paths, folded, skipped = [], [], []
    finals = ROOT.parents[1] / "eyeloop/last"
    for path in sorted((ROOT / "notes/pending").glob("step*_IDEAS_ROWS.md")):
        tag = re.fullmatch(r"step(\d+)_IDEAS_ROWS\.md", path.name)
        if tag is None:
            continue
        step = int(tag[1])
        final = finals / f"iter{step}_last.md"
        if not final.is_file() or final.stat().st_size == 0:
            skipped.append(step)
            continue
        spec = pin(path)
        stamp = f"<!-- FOLDED_{path.stem}_{spec['sha256'][:12]} -->"
        if stamp not in ledger:
            ledger += "\n\n" + stamp + "\n" + move_pending_links(path.read_text().strip()) + "\n"
        copy = directory / path.name
        shutil.copyfile(path, copy)
        folded.append(dict(step=step, source=spec, archive=pin(copy)))
        stamp_paths.append(path)
    return ledger, stamp_paths, folded, skipped


def update_map(disagreement, add_history):
    ledger = ROOT / "data/research-map.json"
    mapping = load(ledger)
    key = "fg1412-sealed-seven-sixteenths"
    if any(row["id"] == key for row in mapping["nodes"]):
        return
    mapping["nodes"].append(dict(
        id=key, parent="tc-k0-unpowered-1234", kind="gate", status="calibration",
        title="Sealed fresh 7/16 prefix gate passed",
        entryCondition="29-card L1249 practice model, nine resets, 449 known prefix letters, fixed readers and unknown names and moves.",
        rule="Use the pinned faster 1393 solver, frozen 1394 tables and R2 with the −2.46 floor.",
        observed=("Published PASS with 4/4 exact texts, 1,027 characters per plant and legal replay of "
                  "all nine messages at each cutoff from 1,200 to 14,400 s. The matched null was UNSAT "
                  f"with no certificates. Output seal {SEALS[0]}, witness seal {SEALS[1]}, grade {SEALS[2]}. "
                  + ("Independent comparison found a discrepancy." if disagreement else
                     "Step 1436 independently confirmed the result and reproduced the Finnish certificate byte for byte.")),
        description="Fresh synthetic benchmark with sealed inputs and outputs in separate solver and evaluator trees.",
        limits="This gate supplies known prefixes on 29 cards. It establishes recovery only under that framing and model.",
        next="Use a separate frozen fresh gate for a successful three-eighths practice protocol.",
        evidence=[
            dict(label="Published output seal", path=f"{GATE}/JOB_SEALED_OUTPUTS.json"),
            dict(label="Witness replay seal", path=f"{GATE}/WITNESS_REPLAYS.json"),
            dict(label="Published sealed gate grade", path=f"{GATE}/JOB_GRADE.json"),
            dict(label="Independent transfer audit", path=str(NOTE.relative_to(ROOT))),
        ],
    ))
    if add_history:
        mapping["history"].insert(0, dict(date=DATE, summary=(
            "fg1412 sealed fresh 7/16 gate passed 4/4 exactly with a clean null. "
            "Step 1436 recorded the independent check and the three-eighths transfer.")))
    ledger.write_text(json.dumps(mapping, ensure_ascii=False, indent=2) + "\n")


def stage4():
    checkpoint("STAGE4_START")
    final = optional("STAGE3")
    first, second = optional("STAGE1"), optional("STAGE2")
    tracked = report(first, second, final)
    path = ROOT / "notes/IDEAS.md"
    ledger = path.read_text()
    ledger, removals, folded, skipped = fold_pending(ledger)
    if SENTINEL not in ledger:
        agreed = not final["stage0_disagreement"]
        count_text = ["none", "one", "two", "three", "four"]
        daily = [
            "We checked the sealed trial that supplied about seven letters out of every sixteen.",
            ("The published trial matched every letter in all four practice sets, and its shuffled control stayed empty."
             if agreed else "The independent check found a difference that needs to be reconciled with the published trial."),
            "We tested the same solver with fewer letters supplied at the start of each message."
            if first else "The planned smaller-clue decoding panel remained ungraded.",
            (f"With those shorter clues, the solver recovered close to the full text on "
             f"{count_text[second['combined_passes']]} of the four practice sets."
             if second else verdict(first, second, final)),
            ("Next we will give older guesses a regular turn in the search."
             if final["next"].startswith("Test a fixed schedule") else
             "The next step is to " + final["next"][0].lower() + final["next"][1:]),
        ]
        body = "\n".join([
            f"## Daily summary — November 18, 2026, step 1436", "", *daily, "", SENTINEL,
            "## Step 1436 · PASS716TO38", "",
            "|Tier 1 ID|Hypothesis and test|Result|", "|---|---|---|",
            "|1436-GATE|Check all sealed 7/16 returns independently and rerun fi0.|"
            + ("SIGNAL for sealed synthetic recovery. 4/4 exact, null UNSAT, certificate bytes and R2 match."
               if agreed else "UNCLEAR. The independent comparison found a discrepancy.") + "|",
            "|1436-TRANSFER|Try the same engine at 3/8, then widen only after planted-key pruning.|"
            + ("SIGNAL for practice. " if final["status"] == "HANDOFF_READY" else
               "NOTHING for the three-of-four target. " if second else "UNCLEAR. ")
            + verdict(first, second, final) + "|", "",
            "|Date / step|Solver and settings|Known|Development result|Budget and width|",
            "|---|---|---|---|---|", tracked, "",
            f"[Report]({NOTE.name}) · [Receipts](../{OUT_REL}/)", "<!-- END_PASS716TO38_1436 -->", "",
        ])
        ledger = body + "\n" + ledger
    path.write_text(ledger)
    for pending in removals:
        pending.unlink()
    update_map(final["stage0_disagreement"], True)
    write(OUT / "PREFLIGHT_REPEAT.json", dict(
        reason="Repeat supplied-key preflight after correcting the native state's ABI size metadata.",
        completed=[
            dict(tag=tag, pid=pid, completed_seconds=secs, returncode=0)
            for tag, pid, secs in (
                ("round_EN_a", 87446, .64), ("round_EN_c", 87468, .69),
                ("round_en1", 87476, .69), ("round_fi0", 87491, .69),
                ("wrong_row", 87506, .64),
            )
        ],
        limit="Individual free-disk and RSS files of the first five launches were replaced by the retained rerun receipts.",
    ))
    already = [step for step in (1426, 1433) if re.search(fr"<!-- FOLDED_step{step}_IDEAS_ROWS_", ledger)]
    checkpoint("STAGE4", folded=folded, skipped_unfinished=skipped, already_folded=already,
               tracked_number_row=tracked, report=pin(NOTE), map_source=pin(ROOT / "data/research-map.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage3", "stage4"))
    args = parser.parse_args()
    setup()
    (stage3 if args.stage == "stage3" else stage4)()
