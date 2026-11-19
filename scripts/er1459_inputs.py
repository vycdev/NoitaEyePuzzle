"""Verify the opened practice inputs and replay the frozen C1 portfolio."""
from dataclasses import replace
from functools import cache
from pathlib import Path
from random import Random
import shutil
import sys

from cf1453_data import NULL, PLANTS, SHUFFLED, check, opened_case, publish_check, verified
from cf1453_evaluate import passed
from cn1420_stages import load_numpy
from lr1434_score import Model
from nm1399_run import encrypt
from pf1451_pool import (
    DEV, OUT as PF, TAIL, archived_fresh, config, decide, dev_clause, framed,
    physical_truth, replay_archive, same_framing,
)
from sc1409_replay_io import native_input, parse, pin, read, write
from to1442_search import ranks, record
from er1459_watch import OUT, WORK
from er1459_dev import practice_pools

CF = Path("results/clausefresh_1453_20261119")
LOCKED = "41dc0b698"
REPORTED = "02d788158"
CONTROL = ("scrambled_EN_a", "scrambled_fi0")
OPENED = tuple(f"opened_{tag}" for tag in PLANTS)
DEVELOPMENT = tuple(f"dev_{tag}" for tag in DEV)


def copy(spec, destination):
    source = verified(spec)
    shutil.copyfile(source, destination)
    check(pin(destination)["sha256"] == spec["sha256"], f"Copy differs: {destination}")
    return pin(destination)


def path(tag, kind):
    return WORK / "inputs" / f"{tag}.{kind}"


def verify_static():
    publish_check(CF / "FREEZE.json", LOCKED)
    publish_check(CF / "STAGE0.json", LOCKED)
    frozen = read(CF / "FREEZE.json")
    start = read(CF / "STAGE0.json")
    tail = config()
    prior = read(PF / "FREEZE.json")
    for name in ("BULK_MANIFEST", "STAGE1", "STAGE2", "STAGE3", "STAGE4", "STAGE4_FI0_UNION"):
        publish_check(CF / f"{name}.json", REPORTED)
    for section in (frozen["implementation"], start["implementation"], start["score_assets"],
                    tail["sources"], prior["implementation"], [
                        frozen["stage0"], start["prior_freeze"], start["tail_library"],
                        tail["root"], *tail["scoring"]["assets"], tail["scoring"]["r2"],
                        tail["scoring"]["guard"],
                    ]):
        for spec in section:
            verified(spec)
    return dict(freeze=pin(CF / "FREEZE.json"), development_freeze=pin(PF / "FREEZE.json"),
                tail_freeze=pin(TAIL / "FREEZE.json"), clause_report=pin(CF / "STAGE3.json"))


@cache
def archive(tag):
    return read(path(tag, "archive.json"))


def verified_opened():
    # The archive loader verifies the sealed hashes from the already opened run.
    start, bulk = (read(CF / f"{name}.json") for name in ("STAGE0", "BULK_MANIFEST"))
    artifacts = {s["path"]: s for s in bulk["artifacts"]}
    copied = {}
    for tag, original in archived_fresh().items():
        entry = start["packets"][tag]
        case = opened_case(tag)
        check(case == framed(original.packet, original.language), f"{tag}: archive framing differs")
        verified(entry["archive_pin"])
        copied[tag] = [copy(entry["local_copy"], path(tag, "opened.txt"))]
        if tag != NULL:
            verified(entry["answer_archive_pin"])
            copied[tag].append(copy(entry["answer_copy"], path(tag, "answer.json")))
            physical_truth(case, read(path(tag, "answer.json")))
        copied[tag].append(copy(start["fresh"][tag]["full_witness_archive"], path(tag, "archive.json")))
        check(archive(tag) == replay_archive(original, case), f"{tag}: distinct archive witnesses differ")
    for tag in ("en1", "fi0", "fi1", NULL, SHUFFLED):
        src = f"generated/cf1453/outputs/{tag}"
        solver = read(verified(artifacts[src + ".solver.json"]))
        check(solver["certificates"] == artifacts[src + ".certificates.json"], f"{tag}: certificate pins differ")
        count_pins = [copy(solver["certificates"], path(tag, "clause.json"))]
        for item in solver["repair"]["spans"]:
            if item["output"] is not None:
                verified(item["output"])
        copied.setdefault(tag, []).extend(count_pins)
    verified(start["shuffled"]["input"])
    pilot = read(PF / "PILOT.json")
    check(read(verified(pilot["output"]))["certificates"] == [], "en0 pilot must be empty")
    write(WORK / "outputs" / "preflight_pins.json", copied)


def opened_groups(tag, *, primary=False):
    groups = (read(path(tag, "clause.json")) if tag in ("en1", "fi1", "fi0", NULL, SHUFFLED)
              and not (primary and tag == "fi0") else dict(clause=[], TAILENC=[]))
    return list(groups.items()) + ([] if tag == SHUFFLED else [("fg1412", archive(tag))])


def preflight_replay(tag):
    case = opened_case(tag)
    truth = read(path(tag, "answer.json")) if tag in PLANTS else None
    groups = opened_groups(tag, primary=True)
    selected = decide(case, truth, groups)
    prior = read(CF / "STAGE3.json")
    ref = prior["cases"][tag]["union"] if tag in PLANTS else prior["controls"][tag]
    check(selected == ref, f"{tag}: primary C1 replay differs")
    replay = {}
    if tag in ("fi1", "en1"):
        repairs = dict(groups)["TAILENC"]
        result = decide(case, truth, [("TAILENC", repairs)])
        expected = 1002 if tag == "fi1" else 1027
        check(result["best_correct"] == expected, f"{tag}: repaired replay differs")
        replay = dict(best_correct=expected,
                      exact_message_checks=result["records_by_source"]["TAILENC"]["exact_message_checks"])
    write(WORK / "outputs" / f"preflight_{tag}.json",
          dict(c1=selected["c1"], pass_98=passed(selected), repair_replay=replay,
               best_correct=selected["best_correct"], reason=selected["checks"]["reason"]))


def dev_groups(tag):
    case, truth, clause = dev_clause(tag, full=True)
    # These are the named fg1412 development inputs and pools referenced by
    # PORTFOLIO38. Its lane 2 directory only contains the en0 pilot.
    fg = []
    for name, pool, _ in practice_pools(tags={tag}):
        if name not in (f"S1_{tag}", f"S2_{tag}"):
            continue
        framed_case = framed(pool.packet, pool.language)
        check(same_framing(case, framed_case), f"{tag}: development archive framing differs")
        fg.extend(replay_archive(pool, framed_case))
    return case, truth, [("clause/TAILENC", clause), ("fg1412", fg)]


def dataset(label):
    split, tag = label.split("_", 1)
    if split == "dev":
        return dev_groups(tag)
    assert split == "opened" or label in (f"control_{NULL}", f"control_{SHUFFLED}")
    return opened_case(tag), (read(path(tag, "answer.json")) if tag in PLANTS else None), opened_groups(tag)


def leader(case, groups):
    model = Model(case)
    for archive_only in (False, True):
        complete = [row for name, rows in groups if (name == "fg1412") == archive_only
                    for row in rows if row["witness"] is not None]
        if complete:
            return max(complete, key=lambda row: model.score(row["witness"]["plaintext"]))
    return None


def scramble(label):
    tag = label.removeprefix("scrambled_")
    packet, selected = (path(f"dev_{tag}", kind) for kind in ("txt", "leader.json"))
    case, base = parse(packet), read(selected)["witness"]
    rng = Random(145900 + CONTROL.index(label))
    text = []
    for crib, line in zip(case.crib, base["plaintext"], strict=True):
        start = crib.index(None)
        hidden = line[start:]
        permuted = rng.sample(hidden, len(hidden))
        assert permuted != hidden
        text.append([*line[:start], *permuted])
    case = replace(case, ciphertext=encrypt(case.packet(), base["q"], base["T"], text))
    signed = record(case, base | {"plaintext": text})
    return case, None, [("scrambled leader", [signed])]


def prepare(label):
    case, truth, groups = scramble(label) if label in CONTROL else dataset(label)
    records = dict(groups)
    if label.startswith("dev_"):
        # Score against the published baseline in the evaluator after runs.
        expected = read(PF / "STAGE2.json")["cases"][label.removeprefix("dev_")]["records_by_source"]
        check(all(len(records[name]) == item["records"] for name, item in expected.items()),
              f"{label}: baseline pool count differs")
    if truth is not None:
        physical_truth(case, truth)
        write(WORK / "answers" / f"{label}.json", truth)
    packet = path(label, "txt")
    native_input(case, packet, 1800)
    check(parse(packet) == case, f"{label}: round trip changed packet")
    write(path(label, "union.json"), records)
    selected = leader(case, groups)
    choice = None
    if selected is not None:
        write(path(label, "leader.json"), selected)
        choice = ranks(Model(case), selected["witness"])[0] + 1
    write(WORK / "outputs" / f"prepare_{label}.json",
          dict(packet=pin(packet), union=pin(path(label, "union.json")),
               leader=pin(path(label, "leader.json")) if selected is not None else None,
               blind_message=choice))


if __name__ == "__main__":
    load_numpy()
    sys_mode, *args = sys.argv[1:-1]
    if sys_mode == "pins":
        static = verify_static()
        verified_opened()
        write(WORK / "outputs" / "preflight_code.json", static)
    elif sys_mode == "replay":
        preflight_replay(args[0])
    elif sys_mode == "prepare":
        prepare(args[0])
    else:
        raise ValueError(sys_mode)
