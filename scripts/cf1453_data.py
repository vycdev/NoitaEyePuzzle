"""Verify opened synthetic inputs and grade certificates with the frozen selector."""
from dataclasses import replace
from functools import cache
import json
from pathlib import Path
from random import Random
import shutil
import subprocess

from cn1420_stages import load_numpy, validate_witness
from lb1394_common import ROOT, evaluate_witness, pin, verify_pin
from pf1451_pool import (
    OUT as PRIOR, OPENED, PREFIXES, archived_fresh, check, decide, dev_clause,
    framed, fresh_specs, native_top_coverage, replay_archive, score_config, verified,
)
from pt1436_gate import physical, unpack
from sc1409_replay_io import native_input, parse, read, write

WORK = Path("generated/cf1453")
OUT = Path("results/clausefresh_1453_20261119")
PLANTS = ("en0", "en1", "fi0", "fi1")
NULL = "null_en0"
SHUFFLED = "shuffled_en1"
SHUFFLE_SEED = 1453
OLD_FREEZE = "db0e604b8"
OLD_REPORT = "f6e53d389"
SELECT = Path("results/select38_1450_20261119/STAGE1.json")


def git_bytes(ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"])


def publish_check(path, ref):
    check(git_bytes(ref, path) == path.read_bytes(), f"Published bytes differ: {path}")


def grade_one(case, row, truth):
    result = validate_witness(case, row, None if truth is None else truth["plaintext"])
    result["residual_positions"] = None if truth is None else [
        i for i, (x, y) in enumerate(zip(
            (x for body in row["witness"]["plaintext"] for x in body),
            (y for body in truth["plaintext"] for y in body), strict=True)) if x != y
    ]
    result["equivalent"] = truth is not None
    return result


def make_shuffle(case):
    """Keep the full known prefixes and each hidden multiset, with no doubles."""
    rng = Random(SHUFFLE_SEED)
    messages, attempts = [], []
    for cipher, length in zip(case.ciphertext, PREFIXES, strict=True):
        prefix, hidden = cipher[:length], cipher[length:]
        for count in range(1, 100_001):
            suffix = hidden.copy()
            rng.shuffle(suffix)
            boundary = [prefix[-1], *suffix]
            if suffix != hidden and all(x != y for x, y in zip(boundary, boundary[1:])):
                messages.append(prefix + suffix)
                attempts.append(count)
                break
        else:
            raise ValueError("Could not shuffle a synthetic message without doubles")
    return replace(case, ciphertext=messages), attempts


def stage0():
    load_numpy()
    freeze_path = PRIOR / "FREEZE.json"
    for ref in (OLD_FREEZE, "origin/main"):
        publish_check(freeze_path, ref)
    frozen = read(freeze_path)
    specs = frozen["implementation"] + [frozen["stage0"], frozen["root_program"]]
    for spec in specs:
        verified(spec)
    scoring = score_config()
    for spec in [*scoring["assets"], scoring["r2"], scoring["guard"]]:
        verified(spec)
    for path in [PRIOR / f"{name}.json" for name in ("STAGE2", "PILOT", "BULK_MANIFEST")]:
        publish_check(path, OLD_REPORT)
    old_pilot = read(PRIOR / "PILOT.json")
    for spec in read(PRIOR / "BULK_MANIFEST.json")["artifacts"]:
        verified(spec)
    check(old_pilot["certificates"] == 0 and read(verified(old_pilot["output"]))["certificates"] == [],
          "Step 1451 en0 pilot certificate count differs")
    tails = read(Path("results/tailenc_1444_20261119/FREEZE.json"))
    verified(tails["root"])

    checks = {}
    published_dev = read(PRIOR / "STAGE2.json")["cases"]
    exported = ROOT.with_name("NoitaEyePuzzle-lane3") / "generated/sl1450"
    for tag in ("EN_c", "en1"):
        case, truth, clause = dev_clause(tag, full=True)
        published = published_dev[tag]
        dimensions = published["records_by_source"]["fg1412"]
        check(dimensions["records"] == 0 and all(
            (exported / f"1436_S{stage}_{tag}.jsonl").stat().st_size == 0 for stage in (1, 2)),
            f"{tag} development archive differs")
        got = decide(case, truth, [("clause/TAILENC", clause), ("fg1412", [])])
        for key in ("c1", "checks", "top_digests", "records_by_source"):
            check(got[key] == published[key], f"{tag} development {key} differs")
        check(got["c1"]["correct"] == (1025 if tag == "EN_c" else 1027), f"{tag} incorrect replay")
        check(got["checks"]["reason"] == ("R2 accepted" if tag == "EN_c" else "guarded R0 accepted"),
              f"{tag} development selector branch differs")
        checks[tag] = {k: got[k] for k in ("c1", "checks", "records_by_source")}

    published_select = ROOT.with_name("NoitaEyePuzzle-lane3") / SELECT
    verify_pin(pin(SELECT), published_select)
    audit = read(SELECT)["pools"]["1438"]
    earlier = read(PRIOR / "STAGE0.json")["fresh"]
    fresh, packet_sources = {}, {}
    for tag, pool in archived_fresh().items():
        spec = fresh_specs()[tag]
        location = Path("generated/pf1451/inputs") / f"{tag}.txt"
        packet = verified(spec["input"], OPENED / "launch_tree")
        verify_pin(earlier[tag]["input"], packet)
        case = framed(pool.packet, pool.language)
        check(unpack(packet) == pool.packet, f"{tag}: archive packet framing differs")
        packet_sources[tag] = {}
        if location.exists():
            if tag == "en0":
                check(parse(location) == case, "1451 local en0 serializer differs")
                packet_sources[tag]["local_1451_derived"] = pin(location)
            else:
                verify_pin(spec["input"], location)
                packet_sources[tag]["local_1451_exact"] = pin(location)
        dst = WORK / "inputs" / f"{tag}.opened.txt"
        shutil.copyfile(packet, dst)
        verify_pin(spec["input"], dst)
        packet_sources[tag]["archive_pin"] = pin(packet)
        packet_sources[tag]["local_copy"] = pin(dst)

        truth = None
        if tag != NULL:
            archived = verified(spec["answer"], OPENED)
            verify_pin(earlier[tag]["answer"], archived)
            location = Path("generated/pf1451/inputs") / f"{tag}.json"
            if location.exists():
                verify_pin(spec["answer"], location)
                packet_sources[tag]["local_1451_answer"] = pin(location)
            target = WORK / "inputs" / f"{tag}.answer.json"
            shutil.copyfile(archived, target)
            target.chmod(0o600)
            verify_pin(spec["answer"], target)
            packet_sources[tag]["answer_archive_pin"] = pin(archived)
            packet_sources[tag]["answer_copy"] = pin(target)
            truth = read(target)
            check(physical(truth, pool.packet) == evaluate_witness(truth, pool.packet),
                  f"{tag}: planted key replays differ")
        coverage = native_top_coverage(pool)
        check(all(coverage[key] == earlier[tag][key] for key in coverage),
              f"{tag}: archived coverage differs from 1451")
        # The lane 3 grading export covers every ordinal, including evictions.
        exported_rows = (exported / f"1438_{tag}.jsonl").read_text().splitlines()
        check(len(exported_rows) == len(pool.metadata), f"{tag}: lane 3 grading export count differs")
        receipt_rows = {row["rank"]: row for row in map(json.loads, exported_rows)}
        check(set(receipt_rows) == set(range(1, len(pool.metadata)+1)),
              f"{tag}: lane 3 grading export ordinals differ")
        fg = replay_archive(pool, case)
        copied = WORK / "inputs" / f"{tag}.fg.json"
        write(copied, fg)
        result = decide(case, truth, [("fg1412", fg)])
        selected = result["c1"]
        expected = audit[tag]["decisions"]["14400"]["c1"]
        check((selected is None and expected is None) or
              (selected and expected and all(selected[k] == expected[k] for k in ("correct", "text_sha256"))),
              f"{tag}: archived C1 differs")
        check(result["best_correct"] == earlier[tag]["best_retained_correct"],
              f"{tag}: archived best accuracy differs")
        for rank, entry in receipt_rows.items():
            meta = pool.metadata[rank-1]
            check(entry["kept"] == (rank in pool.kept) and all(
                entry[k] == meta[k] for k in ("text_sha256", "seconds", "S", "old4")),
                f"{tag}: lane 3 grading export differs at ordinal {rank}")
        fresh[tag] = dict(coverage=coverage, c1=selected, best_retained_correct=result["best_correct"],
                          full_witness_archive=pin(copied), grading_export=pin(exported / f"1438_{tag}.jsonl"),
                          planted_replay_messages=9 if truth is not None else 0)
    case = opened_case("en1")
    control, attempts = make_shuffle(case)
    packet = WORK / "inputs" / "shuffled_en1.control.txt"
    native_input(control, packet, 1800, stop_first=False)
    check(parse(packet) == control, "Shuffled control serialization changed")
    write(WORK / "outputs" / "preflight.json",
          dict(status="PASS", implementation=specs, prior_freeze=pin(freeze_path),
               score_assets=[*scoring["assets"], scoring["r2"], scoring["guard"]],
               tail_library=tails["root"], development=checks, fresh=fresh, packets=packet_sources,
               shuffled=dict(input=pin(packet), attempts=attempts, seed=SHUFFLE_SEED),
               prior_en0_pilot=pin(PRIOR / "PILOT.json")))


@cache
def opened_case(tag):
    if tag == SHUFFLED:
        return parse(WORK / "inputs" / "shuffled_en1.control.txt")
    return framed(unpack(WORK / "inputs" / f"{tag}.opened.txt"), tag[:2] if tag != NULL else "en")


def answer(tag):
    return read(WORK / "inputs" / f"{tag}.answer.json") if tag in PLANTS else None


def archive(tag):
    return read(WORK / "inputs" / f"{tag}.fg.json")


if __name__ == "__main__":
    stage0()
