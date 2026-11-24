"""Publish and grade the frozen 840-letter puzzle cases."""
from collections import Counter

import hf1715_run as v2
import hl1712_run as baseline
import rn1718_run as v3
import sp1710_fresh as frozen
import sp1710_run as history
from ft1578_runtime import ROOT, pin, read, write
import l57_1729_run as run
from l57_1729_packets import tag_for

ORDER = ("en0", "fi0", "en-shuffle", "fi-shuffle", "en1", "fi1")
# Covers watchdog polling, controller checks, and publication around the full caps.
CASE_OVERHEAD = 45


def goal(label, mode="sealed", rung=840):
    if label.endswith("-shuffle"):
        return tag_for(mode, rung, label[:2] + "0") + "-shuffle"
    return tag_for(mode, rung, label)


def out(label):
    return run.OUT / f"{label}.json"


def single_case_limit(label, caps):
    from hf1715_rerank import CAP
    from rn1718_names import NAME_CAP

    if label.endswith("-shuffle"):
        return caps["shuffle"] + CASE_OVERHEAD
    return 16 * caps["proposal"] + CAP + NAME_CAP + caps["engine"] + caps["repair"] + CASE_OVERHEAD


def git(*args, **kwargs):
    v2.hard_end = run.hard_end
    return v2.git(*args, **kwargs)


def existing_commit(path):
    return git("log", "-1", "--format=%H", "--", path.relative_to(ROOT), capture=True).stdout.strip()


def confirm(path):
    commit = existing_commit(path)
    assert commit, f"Missing commit for {path.name}"
    v2.match_commit(commit, path)
    git("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main")
    return commit


def publish(title, path, *more):
    # A retry after an interrupted push publishes the existing immutable receipt.
    commit = existing_commit(path)
    if not commit:
        v2.hard_end = run.hard_end
        v2.publish(title, [path, *more])
    else:
        v2.match_commit(commit, path)
        if git("merge-base", "--is-ancestor", commit, "refs/remotes/origin/main",
               check=False).returncode:
            for _ in range(6):
                if git("push", "origin", "main", check=False).returncode == 0:
                    break
                git("pull", "--rebase", "origin", "main")
            else:
                raise RuntimeError(f"Could not publish {path.name} to origin main")
    return confirm(path)


def timing(row):
    return {k: row[k] for k in ("awake_seconds", "cpu_seconds", "cap_awake_seconds", "watchdog",
                               "peak_rss_bytes", "log") if k in row}


def search_receipt(row):
    if row is None:
        return dict(status="UNRUN")
    return {k: row[k] for k in ("status", "raw", "lower_bound", "scope", "replay",
                               "independent_replay") if k in row} | dict(timing=timing(row["timing"]))


def plant(tag, pair, caps, end):
    selected = frozen.select(tag, pair, end)
    assert selected["proposal"] and selected["complete"] and len(selected["scores"]) == 16
    for item in selected["scores"]:
        trial = item["timing"]
        assert trial["cap_awake_seconds"] == caps["proposal"]
        assert trial["returncode"] == 0 or trial["watchdog"] == "time", trial
    selected = v2.handoff(tag, pair, selected, end)
    selected = v3.rename(tag, pair, selected, end)
    for name, cap in (("handoff", 60), ("name_step", 180)):
        item = selected[name]
        assert item["status"] != "ERROR", item
        if "timing" in item:
            assert item["timing"]["cap_awake_seconds"] == cap
    candidate = v2.primary_and_repair(tag, pair, selected, caps, end)
    assert candidate["primary"]["timing"]["cap_awake_seconds"] == caps["engine"]
    if "repair" in candidate:
        assert candidate["repair"]["timing"]["cap_awake_seconds"] == caps["repair"]
        assert candidate["repair"]["status"] != "ERROR", candidate["repair"]
    # Retain the full candidate menu and every start locally. Publish only receipts and hashes.
    local = run.output(tag + ".decision")
    write(local, candidate)
    compact = {k: selected[k] for k in ("proposal", "first", "index", "prefix_hits", "complete")}
    compact["scores"] = [score | dict(timing=timing(score["timing"])) for score in selected["scores"]]
    for name in ("handoff", "name_step"):
        compact[name] = {k: v for k, v in selected[name].items() if k != "starts"}
    return dict(selection=compact, primary=search_receipt(candidate["primary"]),
                repair=search_receipt(candidate.get("repair")), local_decision=pin(local))


def shuffle(label, mode, rung, pairs, selection, caps, end):
    plant_tag = goal(label[:2] + "0", mode, rung)
    case = v2.matched_shuffle(plant_tag, pairs, selection, caps["shuffle"], end)
    local = run.output(goal(label, mode, rung) + ".decision")
    write(local, case)
    return search_receipt(case) | dict(local_decision=pin(local))


def decide(label, mode, rung, pairs, prior, caps, end):
    tag = goal(label, mode, rung)
    if label.endswith("-shuffle"):
        return shuffle(label, mode, rung, pairs, prior[label[:2] + "0"]["selection"], caps, end)
    return plant(tag, pairs[tag], caps, end)


def decision_path(label):
    return out("DECISION_" + label.upper().replace("-", "_"))


def diagnose(packet, answer, case):
    from lp1722_pair import row_details
    from ss1686_moves import prefix_hits

    guess = read(run.file_of(case["selection"]["proposal"]))
    info = row_details(packet, answer, guess)
    info["supplied_conflicts"] = len(info.pop("conflicts"))
    info["names_fixed_hits"] = prefix_hits(packet, dict(T=guess["T"], q=answer["q"]))
    info["rows_fixed_hits"] = prefix_hits(packet, dict(T=answer["T"], q=guess["q"]))
    info["both_fixed_hits"] = prefix_hits(packet, answer)
    expected = sum(x is not None for body in packet["crib"] for x in body)
    assert info["both_fixed_hits"] == expected
    assert info["supplied_hits"] == case["selection"]["prefix_hits"]
    return info


def assess(intake, cases, mode, rung):
    plants, shuffles = {}, {}
    for label, row in cases.items():
        if label.endswith("-shuffle"):
            assert row["status"] in ("PROVED_KEYLESS", "TIME_CAP", "LEGAL_KEY")
            assert row["timing"]["cap_awake_seconds"] == run.bind()["shuffle"]
            shuffles[label] = row["status"]
            continue
        tag = goal(label, mode, rung)
        packet = read(run.pair_of(intake["inputs"][tag])[0])
        answer = read(run.file_of(intake["commitments"][tag]))
        grade = baseline.grade_case(row, packet, answer)
        grade.update(primary=row["primary"]["status"], repair=row["repair"]["status"],
                     proposal_hits=row["selection"]["prefix_hits"])
        if mode == "opened" or not grade["qualifying"]:
            grade["diagnosis"] = diagnose(packet, answer, row)
        plants[label] = grade
    counts = Counter(shuffles.values())
    return dict(plants=plants, shuffles=shuffles,
                qualifying=sum(grade["qualifying"] for grade in plants.values()),
                exhausted_shuffles=counts["PROVED_KEYLESS"], capped_shuffles=counts["TIME_CAP"],
                shuffle_keys=counts["LEGAL_KEY"])
