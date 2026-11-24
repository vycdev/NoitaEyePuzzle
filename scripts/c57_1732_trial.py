"""Run a menu-only trial with archived v3 proposals and unchanged searches."""
import copy
from pathlib import Path

import c57_1732_run as task
from ft1578_runtime import ROOT, awake, pin, read, verify, write


def menu_worker(rule, packet_path, root_path, selection_path, library, proposal_out,
                first_out, receipt_path, *banks):
    import c57_1732_menu as menu
    from l57_1729_coverage import visited_ranking
    from ms1705_worker import restrict
    import sp1710_run as history
    import wt1694_solver as original

    selected = read(selection_path)
    proposal_path, first_path = [task.run.file_of(selected[key]) for key in ("proposal", "first")]
    raw_path = proposal_path.with_name(proposal_path.name.split(".")[0] +
                                       f".start-{selected['index']:02d}.json")
    rank_path = history.ASSETS / "rank.dylib"
    arm_paths = [task.run.file_of(arm["proposal"])
                 for arm in selected.get("name_step", {}).get("starts", ())]
    allowed = (rule, packet_path, root_path, selection_path, proposal_path, first_path, library,
               proposal_out, first_out, receipt_path, *banks, raw_path, rank_path, *arm_paths)
    restrict(*allowed, *(path.with_suffix(".json.tmp")
                         for path in (proposal_out, first_out, receipt_path)))
    settings = read(rule)
    assert settings["variant"] == "adaptive"
    data, root, guess, first = [read(path) for path in (packet_path, root_path, proposal_path, first_path)]
    assert first["rankings"] == guess["rankings"]
    source = menu.banks_from(banks[0], ())[0]
    original.BINARY = rank_path
    ranked = visited_ranking(data, root, selected, guess, original.NativeRanking().rank)
    width = menu.widths(data, settings["regular_depth"], settings["maximum_depth"],
                        settings["wide_letters"])
    full_prefix = guess["prefix_hits"] == sum(x is not None for row in data["crib"] for x in row)
    rankings = menu.generate(data, root, guess, source, library, ranked, width)
    assert all(1 <= len(rows) <= maximum and len(set(map(tuple, rows))) == len(rows)
               and rows[0] == incumbent for rows, maximum, incumbent in
               zip(rankings, width, guess["T"], strict=True))
    # The existing engine checks the available menu size against the last cut.
    # Keep the full native counts separately while using per-letter stored sizes.
    counts = list(map(len, rankings))
    write(proposal_out, guess | dict(rankings=rankings, menu_counts=counts,
                                     native_menu_counts=guess["menu_counts"]))
    write(first_out, first | dict(rankings=rankings))
    write(receipt_path, dict(menu_rows=sum(counts), full_prefix=full_prefix, widths=counts,
                             changed_lists=sum(x != y for x, y in zip(rankings, guess["rankings"], strict=True)),
                             proposal=pin(proposal_out), first=pin(first_out)))


def bind():
    from l57_1729_run import bind as inherited
    import hf1715_run as v2
    import rn1718_run as v3
    import sp1710_fresh as frozen
    import sp1710_run as history

    caps = inherited()
    v2.launch = v3.launch = frozen.launch = history.launch = task.launch_local
    return caps


def revised(name, pair, selected, end):
    from c57_1732_audit import archive

    _, _, soft, _ = archive(selected)
    proposal, first, receipt = [task.run.output(f"{name}.{suffix}")
                                for suffix in ("v5-proposal", "v5-first", "v5-menu")]
    selection_path = task.run.output(f"{name}.v3-selection")
    write(selection_path, selected)
    timing = task.launch_local("menu", (
        task.OUT / "MENU_RULE.json", *pair, selection_path, task.TMP / "rows.dylib",
        proposal, first, receipt, soft), f"{name}-menu", 180, end)
    assert timing["returncode"] == 0 and not timing["watchdog"], timing
    info = read(receipt)
    return selected | dict(proposal=info["proposal"], first=info["first"],
                           menu=info | dict(timing=timing))


def sealed_decisions(dest, end):
    from c57_1732_audit import sealed
    import hf1715_run as v2

    caps = bind()
    selections, pairs, decisions = {}, {}, {}
    for label in ("en1", "en0", "fi0"):
        intake, tag, prior = sealed(label)
        path, root = pair = task.run.pair_of(intake["inputs"][tag])
        pairs[tag] = pair
        archived = read(task.run.file_of(prior["local_decision"]))["selection"]
        selected = revised(tag, pair, archived, end)
        selections[label] = selected
        decision = v2.primary_and_repair(tag, pair, selected, caps, end)
        decisions[label] = decision
        write(dest, decisions)
        print(label, decision["primary"]["status"], decision.get("repair", {}).get("status"), flush=True)
    for label in ("en-shuffle", "fi-shuffle"):
        intake, tag, _ = sealed(label)
        pairs[tag] = task.run.pair_of(intake["inputs"][tag])
        decision = v2.matched_shuffle(tag.removesuffix("-shuffle"), pairs,
                                     selections[label[:2]+"0"], caps["shuffle"], end)
        decisions[label] = decision
        write(dest, decisions)
        print(label, decision["status"], flush=True)


def grade_sealed(decisions):
    """Grade readable witnesses. Recover historic plaintext from published residuals if needed."""
    from c57_1732_audit import sealed
    from hl1712_run import witness
    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    grades = {}
    archived_grade = read(task.HIST_OUT / "GRADE.json")["plants"]
    for label, decision in decisions.items():
        if label.endswith("-shuffle"):
            grades[label] = {k: decision[k] for k in ("status", "raw", "timing")}
            continue
        intake, tag, history = sealed(label)
        packet = read(task.run.pair_of(intake["inputs"][tag])[0])
        route, new = witness(decision)
        grade = dict(route=route, primary=decision["primary"]["status"],
                     repair=decision.get("repair", {}).get("status", "UNRUN"),
                     menu=decision["selection"]["menu"],
                     qualifying=False)
        if new is not None:
            grade.update(replay(packet, new, "L1249"))
            grade["text_sha256"] = text_hash(new["plaintext"])
            try:
                truth = read(task.run.file_of(intake["commitments"][tag]))["plaintext"]
                grade["grading_source"] = "historical planted answer"
            except PermissionError:
                _, old = witness(history)
                truth = None
                if old is not None:
                    old_grade = archived_grade[label]
                    truth = copy.deepcopy(old["plaintext"])
                    assert text_hash(truth) == old_grade["text_sha256"]
                    for message, offset, expected, recovered in old_grade["residuals"]:
                        assert truth[message][offset] == recovered
                        truth[message][offset] = expected
                    assert old_grade["correct"] == 1027 - len(old_grade["residuals"])
                    grade["grading_source"] = "archived plaintext corrected with published residuals"
            if truth is None:
                grade["grading_blocker"] = "Planted answer path is mode 000 and must remain read-only"
            else:
                residuals = [[m, i, x, y] for m, (before, after) in
                             enumerate(zip(truth, new["plaintext"], strict=True))
                             for i, (x, y) in enumerate(zip(before, after, strict=True)) if x != y]
                grade.update(correct=1027-len(residuals), total=1027,
                             residuals=residuals, ciphertext_equivalent=True,
                             qualifying=len(residuals) <= 20)
        grades[label] = grade
    return grades


def run_stage2():
    task.initialize()
    end = task.run.begin(2, 4200)
    rule = read(task.OUT / "MENU_RULE.json")
    assert rule["status"] == "FIXED_FROM_OPENED_CASES"
    for row in rule["code"]:
        verify(row)
    dest = task.run.output("stage2-decisions")
    sealed_decisions(dest, end)
    decisions = read(dest)
    grades = grade_sealed(decisions)
    passed = all(grades[label]["qualifying"] for label in ("en1", "en0", "fi0"))
    passed &= all(grades[label]["status"] in {"TIME_CAP", "PROVED_KEYLESS"}
                  for label in ("en-shuffle", "fi-shuffle"))
    task.run.checkpoint("STAGE2", status="PASS" if passed else "DID_NOT_PASS",
                        decisions=pin(dest), grades=grades)


if __name__ == "__main__":
    run_stage2()
