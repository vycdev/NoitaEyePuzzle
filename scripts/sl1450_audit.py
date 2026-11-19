"""Verify and grade retained certificates from the opened synthetic puzzle pools."""

import argparse
from array import array
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
from random import Random

from fg1438_runtime import PREFIXES as SHORT_PREFIXES
from grade38b_1448_audit import weakest_message
from lb1394_common import (
    FLOOR, LENGTHS, PREFIXES, ROOT, evaluate_witness, free_disk, load, pin,
    rows, select_r2, verify_pin,
)
from pt1436_gate import physical, unpack
from sl1450_watch import OUT, WORK, checkpoint

FRESH = ROOT / "results/freshgate38_1438_20261118"
PREVIOUS = ROOT / "results/freshgate716c_1412_20261118"
PRACTICE = ROOT / "results/pass716to38_1436_20261118"
TREE = ROOT / "generated/fg1438/launch_tree"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
GRADE_NOTE = ROOT / "notes/GRADE38B_20261119.md"
TOTAL = sum(LENGTHS)
MIN_CORRECT = 1007
EXPECTED = {"en0": 0, "en1": 7702, "fi0": 461, "fi1": 8308, "null_en0": 0}
SEED = 1450


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def verified(spec, base=ROOT):
    path = base / spec["path"]
    verify_pin(spec, path)
    return path


def prefix_layout(packet, prefixes):
    check(tuple(map(len, packet["ciphertext"])) == LENGTHS, "Unexpected puzzle message lengths")
    for crib, ciphertext, prefix in zip(packet["crib"], packet["ciphertext"], prefixes, strict=True):
        check(all(0 <= x < 27 for x in crib[:prefix]) and all(x == -1 for x in crib[prefix:]) and
              all(0 <= x < 29 for x in ciphertext), "Unexpected supplied prefix or ciphertext")


@dataclass
class Pool:
    tag: str
    language: str
    prefixes: tuple
    packet: dict
    metadata: list
    kept: dict
    sources: dict
    answer: Path | None = None

    def ranked(self, cutoff=math.inf):
        return sorted((r for r in self.metadata if r["seconds"] <= cutoff),
                      key=lambda r: (-r["S"], r["rank"]))


def inventory(tag, language, prefixes, packet_path, files, count, cutoff=math.inf, answer=None):
    packet = unpack(packet_path)
    prefix_layout(packet, prefixes)
    metadata = list(rows(files["native.json.certificates.jsonl"])) if "native.json.certificates.jsonl" in files else []
    check(all(row["rank"] == i and 0 <= row["seconds"] and
              math.isfinite(row["S"]) and math.isfinite(row["old4"])
              for i, row in enumerate(metadata, 1)) and
          all(a["seconds"] <= b["seconds"] for a, b in zip(metadata, metadata[1:])) and
          len({r["text_sha256"] for r in metadata}) == len(metadata),
          f"{tag} certificate log order or identity differs")
    metadata = [row for row in metadata if row["seconds"] <= cutoff]
    check(len(metadata) == count, f"{tag} count {len(metadata)} differs from {count}")
    kept = {}
    sources = {}
    for name, path in files.items():
        if name != "native.json.texts.jsonl" and not name.startswith("snapshot-"):
            continue
        before = len(kept)
        seen = 0
        for entry in rows(path):
            seen += 1
            rank = entry["rank"]
            if entry["seconds"] > cutoff:
                continue
            check(1 <= rank <= len(metadata), f"{tag} witness without certificate")
            check(kept.setdefault(rank, entry) == entry, f"{tag} retained witness conflict")
        sources[name] = dict(rows=seen, unique_added=len(kept)-before)
    return Pool(tag, language, prefixes, packet, metadata, kept, sources, answer)


def gate_pools(receipts, base, prefixes, *, check_all=False, answers=False):
    published = load(receipts / "JOB_GRADE.json")
    seal = load(verified(published["output_seal"]))
    verified(published["witness_replays"])
    verified(seal["run_freeze"], base)
    intake = load(verified(seal["input_seal"], base))
    sources = {row["case"]: row for row in intake["rows"]}
    result = {}
    verified_files = len(seal["case_seals"])
    for item in seal["case_seals"]:
        tag = item["case"]
        endpoint = load(verified(item["file"], base))
        source = sources[tag]
        files = {}
        for spec in endpoint["files"]:
            name = Path(spec["path"]).name
            if check_all or name in ("input.txt", "native.json", "native.json.certificates.jsonl",
                                     "native.json.texts.jsonl") or name.startswith("snapshot-"):
                files[name] = verified(spec, base)
                verified_files += 1
        native = load(files["native.json"])
        endpoint_count = endpoint["certificates"]
        check(endpoint["case"] == tag and native["status"] == item["endpoint"] and
              native["distinct_texts"] == endpoint_count, f"{tag} native summary differs from seal")
        verify_pin(source["input"], files["input.txt"])
        answer = None
        if answers and "answer" in source:
            answer_base = ROOT / "generated/fg1438" if base == TREE else ROOT
            answer = verified(source["answer"], answer_base)
        pool = inventory(tag, source["language"], prefixes, files["input.txt"], files, endpoint_count, answer=answer)
        check(len(pool.metadata) == published["cases"][tag][-1]["certificates"],
              f"{tag} final published count differs")
        result[tag] = pool
    return result, published, verified_files


def practice_pools():
    protocol = load(PRACTICE / "PROTOCOL.json")
    for stage, attempts in (("STAGE1", "S1"), ("STAGE2", "S2")):
        for tag, grade in load(PRACTICE / f"{stage}.json")["results"].items():
            case = protocol["cases"][tag]
            wanted = ("native.json", "native.json.texts.jsonl", "native.json.certificates.jsonl")
            files = {}
            for spec in grade["files"]:
                path = Path(spec["path"])
                candidate = path.name.replace(f"{attempts}_{tag}.json", "native.json", 1)
                if candidate in wanted:
                    files[candidate] = verified(spec, LANE1)
            original_packet = verified(case["input"], LANE1)
            packet = original_packet if stage == "STAGE1" else LANE1 / f"generated/pt1436/inputs/S2_{tag}.txt"
            check(load(files["native.json"])["status"] == grade["status"],
                  f"{stage} {tag} endpoint drift")
            answer = verified(case["witness"], LANE1) if case["witness"] else None
            pool = inventory(tag, case["language"], SHORT_PREFIXES, packet, files,
                             grade["certificates"], grade["budget"], answer)
            if stage == "STAGE2":
                original = unpack(original_packet)
                check(all(pool.packet[key] == original[key] for key in ("ciphertext", "crib", "graph")),
                      f"{stage} {tag} changed framing from its pinned practice input")
            yield f"{attempts}_{tag}", pool, grade


def candidate(pool, rank, dual=False):
    meta = pool.metadata[rank - 1]
    entry = pool.kept[rank]
    witness = entry["witness"]
    text = physical(witness, pool.packet)
    check(hashlib.sha256(text).hexdigest() == meta["text_sha256"] and
          witness["S_unknown_mean"] == meta["S"] and entry["seconds"] == meta["seconds"],
          f"{pool.tag} witness differs from sealed metadata at ordinal {rank}")
    if dual:
        check(text == evaluate_witness(witness, pool.packet), "Independent replay differs")
    return text


def stage0():
    start = load(OUT / "START.json")
    freeze = load(FRESH / "RUN_FREEZE.json")
    prior_freeze = load(PREVIOUS / "RUN_FREEZE.json")
    check(freeze["code"] == prior_freeze["code"] and freeze["assets"] == prior_freeze["assets"],
          "The 3/8 and 7/16 engine code or asset pins differ")
    files = [pin(path) for path in (GRADE_NOTE, FRESH / "HANDOFF.md", FRESH / "RUN_FREEZE.json",
             FRESH / "GRADING_FREEZE.json", FRESH / "JOB_GRADE.json", PRACTICE / "PROTOCOL.json",
             ROOT / "scripts/pt1436_practice.py", ROOT / "scripts/grade38b_1448_audit.py")]
    lineage = load(verified(prior_freeze["stage0"]))
    launch = load(FRESH / "LAUNCH_AMENDMENT.json")
    grading = load(FRESH / "GRADING_FREEZE.json")
    protocol = load(PRACTICE / "PROTOCOL.json")["selector"]
    check((protocol["floor"], protocol["k"], protocol["agreement"]) == (FLOOR, 20, .98),
          "C1 and R2 base constants differ")
    for spec in [*freeze["code"], *freeze["assets"], prior_freeze["stage0"], lineage["lineage"],
                 lineage["fast_build"], *lineage["fast_dependencies"], launch["launch_adapter"],
                 launch["route"], grading["grader"], grading["handoff_adapter"],
                 protocol["r2"], protocol["guard"]]:
        verify_pin(spec)
        files.append(spec)
    for spec in [*freeze["code"], *freeze["assets"], launch["prefix_adapter"]]:
        verify_pin(spec, TREE / spec["path"])
    pools, _, archive_files = gate_pools(FRESH, TREE, SHORT_PREFIXES, check_all=True)
    archive_receipt = ROOT / "results/grade38b_1448_20261119/STAGE2B.json"
    archive = load(archive_receipt)["archive"]
    result_path = verified(archive["local_result"], TREE)
    result = load(result_path)
    verify_pin(pin(FRESH / "JOB_SEALED_OUTPUTS.json"), result_path.with_name("JOB_SEALED_OUTPUTS.json"))
    progress_path = result_path.with_name("PROGRESS.json")
    check(load(progress_path)["finished"] == result["finished"], "Progress and result endpoint differ")
    archive_files += 3
    check(archive_files == archive["copied_files_verified"], "Archive file count differs")
    files.append(pin(archive_receipt))
    check({tag: len(pool.metadata) for tag, pool in pools.items()} == EXPECTED, "Unexpected fresh counts")
    rng = Random(SEED)
    summary = {}
    for tag, pool in pools.items():
        ranks = [row["rank"] for row in pool.ranked()]
        top = ranks[:50]
        check(set(top) <= pool.kept.keys(), f"{tag} is missing a top-50 witness")
        rest = sorted(pool.kept.keys() - set(top))
        sampled = rng.sample(rest, min(200, len(rest)))
        for rank in top + sampled:
            candidate(pool, rank, dual=True)
        summary[tag] = dict(certificate_rows=len(ranks), witnesses_kept=len(pool.kept),
                            metadata_only=len(ranks)-len(pool.kept), streams=pool.sources,
                            top50_replayed_ordinals=top, sampled_other_ordinals=sampled,
                            exact_message_checks=9*(len(top)+len(sampled)))
    check(start["stage0_limit_seconds"] == 900, "Stage 0 cap drift")
    return dict(status="PASS", pools=summary, frozen_pins=files, archive_sealed_files_verified=archive_files,
                archive_progress=pin(progress_path), sample_seed=SEED, sample_limit_per_plant=200,
                sampled_with_two_implementations=True)


def old4_table(language):
    table = array("d")
    path = PREVIOUS / f"generated/intake/assets/lm_{language}.bin"
    with path.open("rb") as stream:
        table.fromfile(stream, sum(27**degree for degree in range(1, 5)))
    return table


def audit(pool, audit_name, selector, cutoffs):
    truth = None
    if pool.answer:
        planted = load(pool.answer)
        truth = physical(planted, pool.packet)
        check(truth == evaluate_witness(planted, pool.packet), "Planted key replay differs")
    truth_digest = hashlib.sha256(truth).hexdigest() if truth is not None else None
    exact_ordinals = [r["rank"] for r in pool.metadata if r["text_sha256"] == truth_digest]
    ranks = {row["rank"]: i for i, row in enumerate(pool.ranked(), 1)}
    grades, texts = {}, {}
    destination = WORK / f"{audit_name}.jsonl"
    with destination.open("w") as stream:
        for row in pool.metadata:
            rank = row["rank"]
            record = dict(row, r2_rank=ranks[rank], old4_gap_to_floor=row["old4"]-FLOOR,
                          kept=rank in pool.kept)
            if rank in pool.kept:
                text = candidate(pool, rank)
                texts[rank] = text
                residuals = [i for i, (a, b) in enumerate(zip(text, truth, strict=True)) if a != b
                             ] if truth is not None else None
                record.update(correct=TOTAL-len(residuals) if residuals is not None else None,
                              equivalent=truth is not None, exact_messages=9, residual_positions=residuals)
                compact = {k: v for k, v in record.items() if k != "residual_positions"}
                grades[rank] = compact
            else:
                record.update(correct=None, equivalent=None, exact_messages=0, residual_positions=None)
            stream.write(json.dumps(record, separators=(",", ":")) + "\n")
    table = old4_table(pool.language)
    decisions = {}
    for cutoff in cutoffs:
        top = pool.ranked(cutoff)[:20]
        check(all(row["rank"] in grades for row in top), f"{audit_name} R2 cutoff witness missing")
        chosen = select_r2([(row, texts[row["rank"]]) for row in top])
        r0 = top[0] if top else None
        guarded = None
        features = None
        if r0:
            weakest = weakest_message(pool.kept[r0["rank"]]["witness"], pool.prefixes, table)
            margin = r0["S"]-top[1]["S"] if len(top) > 1 else None
            guard = selector["worst_message"][pool.language]
            features = dict(worst_message_old4=weakest, worst_message_floor=guard, s_margin=margin)
            if r0["old4"] >= FLOOR and weakest >= guard and (margin is None or margin > selector["r0_margin"]):
                guarded = r0
        c1 = chosen or guarded
        decisions[str(cutoff)] = dict(
            r2=grades[chosen["rank"]] if chosen else None,
            c1=grades[c1["rank"]] if c1 else None,
            raw_r0=grades[r0["rank"]] if r0 else None,
            r0_guard=features, certificates=len(pool.ranked(cutoff)),
            above_floor=sum(row["old4"] >= FLOOR and row["seconds"] <= cutoff for row in pool.metadata),
        )
    counts = Counter(row["correct"] for row in grades.values() if row["correct"] is not None)
    best = min((row for row in grades.values() if row["correct"] is not None),
               key=lambda row: (-row["correct"], row["r2_rank"]), default=None)
    meets = sum(count for correct, count in counts.items() if correct >= MIN_CORRECT)
    classification = None
    if truth is not None:
        final_r2 = decisions[str(cutoffs[-1])]["r2"]
        classification = ("PASS" if final_r2 and final_r2["correct"] >= MIN_CORRECT else
                          "SELECTION" if meets else "SEARCH")
    return dict(certificate_rows=len(pool.metadata), retained_keys=len(grades),
                metadata_only=len(pool.metadata)-len(grades), full_text_retention=len(pool.metadata)==len(grades),
                planted_key_exact_messages=9 if truth is not None else None, best=best,
                best_tie_count=counts[best["correct"]] if best else 0,
                best_is_full_pool_max=(len(pool.metadata) == len(grades) or counts[TOTAL] > 0),
                exact_digest_ordinals=exact_ordinals, exact_retained_count=counts[TOTAL],
                above_floor_count=sum(row["old4"] >= FLOOR for row in pool.metadata),
                equivalent_98pct_or_better=meets, accuracy_histogram=dict(sorted(counts.items())),
                classification=classification,
                decisions=decisions, per_certificate_receipt=pin(destination))


def compare_published(report, published, tag):
    for row in published["cases"][tag]:
        cutoff = report["decisions"][str(row["seconds"])]
        r2 = cutoff["r2"]
        check(("return" if r2 else "abstain") == row["r2"] and
              (r2["correct"] if r2 else None) == row["correct"] and
              cutoff["certificates"] == row["certificates"] and
              cutoff["above_floor"] == row["readable_certificates"], f"{tag} published R2 grade differs")


def stage1():
    free_disk()
    selector = load(PRACTICE / "PROTOCOL.json")["selector"]
    c1_prior = load(ROOT / "results/grade38b_1448_20261119/STAGE2B.json")["cases"]
    cutoffs = (1200, 3600, 7200, 14400)
    reports = {}
    for run, receipts, base, prefixes, expected in (
        ("1438", FRESH, TREE, SHORT_PREFIXES, "FAIL"), ("1412", PREVIOUS, ROOT, PREFIXES, "PASS")
    ):
        pools, grade, _ = gate_pools(receipts, base, prefixes, answers=True)
        check(grade["status"] == expected, f"{run} opened gate grade differs")
        reports[run] = {}
        for tag, pool in pools.items():
            item = audit(pool, f"{run}_{tag}", selector, cutoffs)
            compare_published(item, grade, tag)
            if run == "1438":
                for prior in c1_prior[tag]["cutoffs"]:
                    c1 = item["decisions"][str(prior["seconds"])]["c1"]
                    check(("return" if c1 else "abstain") == prior["c1"] and
                          (not c1 or c1["rank"] == prior["c1_candidate_rank"]),
                          f"{tag} published C1 decision differs")
            final_r2 = item["decisions"]["14400"]["r2"]
            if run == "1412" and pool.answer:
                check(final_r2 and final_r2["correct"] >= MIN_CORRECT, f"{tag} R2 control did not pass")
            reports[run][tag] = item
    reports["1436"] = {}
    for name, pool, grade in practice_pools():
        cutoff = grade["budget"]
        item = audit(pool, f"1436_{name}", selector, (cutoff,))
        for label in ("R2", "C1"):
            actual = item["decisions"][str(cutoff)][label.lower()]
            published = grade[label]
            fields = ("rank", "S", "old4", "correct", "text_sha256")
            check((actual is None and published is None) or
                  (actual and published and all(actual[key] == published[key] for key in fields)),
                  f"{name} {label} control differs from the published practice result")
        reports["1436"][name] = item
    fresh = reports["1438"]
    misses = sum(fresh[tag]["classification"] == "SELECTION" for tag in ("en1", "fi0", "fi1"))
    return dict(status="PASS", pools=reports, selection_misses_among_nonempty_fresh_pools=misses,
                stage2_authorized_by_stop_rule=misses >= 2, fresh_required_characters=MIN_CORRECT,
                fresh_classification_scope="Retained complete witnesses; exact digests checked across full metadata")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1"))
    args = parser.parse_args()
    result = stage0() if args.stage == "stage0" else stage1()
    checkpoint(args.stage.upper(), **result)
