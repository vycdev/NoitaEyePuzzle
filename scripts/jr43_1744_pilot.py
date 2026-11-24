"""Publish the JOINTROW test, seal answer-free outputs, then grade the archived misses."""
from collections import Counter
from pathlib import Path
import sys

from c43_1735_inputs import read_answer
import jr43_1744_runtime as rt
from rs43_1742_pilot import cases as prior_cases, CONTROL, EARLY_EN, FRESH_FI

PAST = rt.ROOT / "results/rowsynth43_1742_20261124"
RULE = rt.OUT / "PILOT_RULE.json"


def inputs():
    archive = rt.read(PAST / "PILOT_SCORES.json")["scored"]
    cases = {tag: item for tag, item in prior_cases().items() if tag != FRESH_FI}
    # Keep English final/initial adjacent before the other specimens and null.
    cases[EARLY_EN] = cases.pop(EARLY_EN)
    cases[CONTROL] = cases.pop(CONTROL)
    return {tag: dict(packet=rt.pin(paths[0]), root=rt.pin(paths[1]), proposal=selected["proposal"],
                      archive=archive[tag]) for tag, (paths, selected, _) in cases.items()}


def recorded_end():
    started = rt.read(rt.OUT / "ld1719_STAGE1_START.json")
    end = started["deadline_awake"]
    if rt.awake() >= end:
        raise TimeoutError("Stage 1 awake budget exhausted")
    return end


def register():
    from jr43_1744_joint import FOCI, LOOKAHEAD, PREFIX_SLACK, ROUNDS, SEPARATION, SUSPECTS, WIDTH

    assert rt.read(rt.OUT / "STAGE0.json")["status"] == "PASS"
    end = recorded_end()
    rt.m43.compile_library("/usr/bin/clang++", ("-O3", "-std=c++17"), "jr43_1744_join.cpp",
                          rt.JOINT, end)
    rt.m43.compile_library("/usr/bin/clang++", ("-O3", "-std=c++17"), "rs43_1742_rows.cpp",
                          rt.SYNTH, end)
    check_path = rt.OUT / "ENUMERATION.json"
    timing = rt.launch("joint-check", (check_path,), "complete-enumeration", 40, end)
    rt.m43.check(timing)
    checked = rt.read(check_path)
    assert checked["status"] == "PASS"
    rt.write(check_path, checked | dict(timing=timing))
    historical = [
        rt.ROOT / "generated/sealed43_840_1724/STAGE0.json",
        rt.ROOT / "generated/sealed43_840_1724/versions.json",
    ]
    code = [rt.ROOT / "scripts" / name for name in (
        "jr43_1744_runtime.py", "jr43_1744_exec.py", "jr43_1744_precheck.py",
        "jr43_1744_pilot.py", "jr43_1744_joint.py", "jr43_1744_join.cpp",
        "rs43_1742_rows.cpp", "rs43_1742_synth.py",
    )]
    rt.write(RULE, dict(status="PUBLISHED_BEFORE_PILOT_SCORES_AND_COMPARISON", cases=inputs(),
        precursor=rt.pin(rt.OUT / "PILOT_RULE_V0.json"),
        code=[rt.pin(path) for path in code], historical_control=[rt.pin(path) for path in historical],
        joints=dict(rounds=ROUNDS, lookahead=LOOKAHEAD, suspect_limit=SUSPECTS, focus_limit=FOCI,
                    rows_per_stream=WIDTH, single_prefix_slack=PREFIX_SLACK,
                    focus="Try up to three windows in shortest successfully read hidden prefix and "
                          "message-index order. Advance on the first accepted repair. Nominate up to "
                          "three reached hidden-only letters, three rare local letters, then local "
                          "letters with the highest blocked-glyph route and supplied-fault influence. "
                          "Record supplied contradictions and force supplied letters through them.",
                    repair="Require the focus to traverse the blocked glyph and two more if present. "
                            "Preserve a perfect prefix. Allow up to two fewer matches if already imperfect. "
                           "Maximize total uninterrupted hidden "
                           "reads across the nine messages then supplied matches. Stop without gain.",
                    prune="Legal rows, root-domain admission, individual supplied matches within two "
                           "of incumbent, or within two of the best changed row if the incumbent band "
                          "has no better cutoff. Four bounded streams (supplied order, total hidden order, "
                          "focus hidden order, hash order). The exact reader-card window join "
                          "projects out individual rows without any compatible partner.",
                    joint_search="All unordered pairs of suspect rows in the shortlist, and every "
                                 "suspect row with one reset transposition from its focus window. "
                                 "Fix other moves, feed supplied letters and infer each hidden letter "
                                 "from the glyph card at each step, before scoring the complete replay.",
                    tie_order="Family order by row index, then shortlist indices. After three rounds "
                              "rerun ROWSYNTH on all legal root-compatible rows for all variable letters.",
                    hidden_separation=SEPARATION),
        null=dict(control=CONTROL,
                  failure="For every accepted repair separated by at least three hidden reads "
                          "from the runner-up (or with no runner-up), recompute supplied replay for "
                          "the entire identical shortlist Cartesian family without any hidden/window "
                          "constraints. The same edit must be the unique supplied-only winner "
                          "with a lead of at least three supplied matches. Otherwise the shuffle "
                          "has unexplained separation and fails."),
        gate=dict(targets="The 1742 missing-row targets (pilot_target) in the five plant "
                          "incumbents, including the 440-match precursor. Also break out the original "
                          "1742 eight excluding the precursor. Report all wrong used rows separately.",
                  pass_rule="At least half of the missing rows must be the installed joint choice or "
                            "rank <=8 after the final repair, and the shuffle must pass its control."),
        cap_awake_seconds=dict(per_joint=450, per_rescan=180),
        exhaustive_control=rt.pin(check_path)))
    sources = [path for path in code if path.name.startswith("jr43_1744_")]
    rt.ladder.publish([RULE, rt.OUT / "PILOT_RULE_V0.json", check_path, *sources],
                      "Freeze the feasible JOINTROW43 pilot before grading")


def published():
    ended = rt.ladder.git("log", "-1", "--format=%H", "--", RULE.relative_to(rt.ROOT))
    commit = ended.stdout.decode().strip()
    assert commit
    remote = rt.ladder.git("ls-remote", "origin", "refs/heads/main").stdout.decode().split()[0]
    if rt.ladder.git("cat-file", "-e", remote, check=False).returncode:
        rt.ladder.git("fetch", "--no-tags", "origin", "main")
    rt.ladder.git("merge-base", "--is-ancestor", commit, remote)
    rt.ladder.match_commit(commit, RULE)
    return commit


def score():
    end = recorded_end()
    protocol = rt.read(RULE)
    revision = published()
    for spec in protocol["code"]:
        rt.verify(spec)
    assert protocol["cases"] == inputs()
    scores = {}
    for tag, entry in protocol["cases"].items():
        for key in entry:
            rt.verify(entry[key])
        packet, root, incumbent = (rt.at(entry[key]) for key in ("packet", "root", "proposal"))
        path = rt.RUNS / f"{tag}.joint.json"
        mode = "control" if tag == CONTROL else "plant"
        raw = rt.launch("joint", (packet, root, incumbent, path, rt.at(entry["archive"]), mode),
                        f"joint-{tag}", protocol["cap_awake_seconds"]["per_joint"], end)
        rt.m43.check(raw)
        result = rt.read(path)
        final = rt.at(result["proposal"])
        solo = rt.RUNS / f"{tag}.synth.json"
        timing = rt.launch("synth", (packet, root, final, solo, "audit"), f"rescan-{tag}",
                           protocol["cap_awake_seconds"]["per_rescan"], end)
        rt.m43.check(timing)
        assert rt.read(solo)["baseline_score"] == result["after"][::-1]
        scores[tag] = dict(joint=rt.pin(path), rows=rt.pin(solo), joint_timing=raw, rows_timing=timing)
        rt.checkpoint("STAGE1_PROGRESS", status="SCORING", scored=scores, rule_revision=revision)
    rt.checkpoint("STAGE1_SEAL", status="SCORES_SEALED_BEFORE_GRADING", scored=scores,
                  rule_revision=revision)


def grade_rank(rows, bank, x):
    import numpy as np
    from rs43_1742_synth import index_of, score_pair

    with np.load(rt.at(rows[str(x)]["scores"]), allow_pickle=False) as archive:
        coords, scores = archive["coords"], archive["scores"]
    i = index_of(coords, bank)
    assert i is not None, f"Planted row {x} is absent from the legal archive"
    value = scores[i]
    better = int(np.count_nonzero(scores > value))
    tied = int(np.count_nonzero(scores == value))
    return dict(rank=1+better+int(np.count_nonzero(scores[:i] == value)),
                tie_range=[1+better, better+tied], score=score_pair(value))


def grade():
    end = recorded_end()
    seal = rt.read(rt.OUT / "STAGE1_SEAL.json")
    assert seal["status"] == "SCORES_SEALED_BEFORE_GRADING" and seal["rule_revision"] == published()
    protocol = rt.read(RULE)
    assert seal["scored"].keys() == protocol["cases"].keys()
    history = rt.read(PAST / "STAGE1.json")["cases"]
    cases = prior_cases()
    trials, ranked, null = {}, [], []
    for tag, specs in seal["scored"].items():
        work = rt.read(rt.at(specs["joint"]))
        final = rt.read(rt.at(work["proposal"]))
        after = rt.read(rt.at(specs["rows"]))
        trial = dict(before=work["before"], after=work["after"], rounds=work["rounds"],
                     repaired_incumbent=work["proposal"], joint_cpu_s=specs["joint_timing"]["cpu_seconds"],
                     single_cpu_s=specs["rows_timing"]["cpu_seconds"], ranks=[])
        if tag == CONTROL:
            for row in work["rounds"]:
                if row["status"] == "REPAIRED" and row["separated_hidden"]:
                    null.append(dict(round=row["round"], focus=row["focus"], prefix=row["null_prefix_counterfactual"]))
        else:
            start = rt.read(rt.at(protocol["cases"][tag]["proposal"]))
            before = rt.read(rt.at(protocol["cases"][tag]["archive"]))
            targets = {item["letter"] for item in history[tag]["targets"] if item["pilot_target"]}
            with read_answer(cases[tag][2]) as answer:
                used = {x for text in answer["plaintext"] for x in text[:-1]}
                wrong = sorted(x for x in used if start["T"][x] != answer["T"][x])
                assert wrong == history[tag]["wrong_used_rows"]
                counts = Counter(x for row in work["rounds"] for x in row.get("chosen_rows", []))
                for x in wrong:
                    old_rank = grade_rank(before["rows"], answer["T"][x], x)
                    new_rank = grade_rank(after["rows"], answer["T"][x], x)
                    joint = bool(counts[x] and final["T"][x] == answer["T"][x])
                    effective = 1 if joint else new_rank["rank"]
                    trial["ranks"].append(dict(letter=x, before=old_rank, after=new_rank,
                                               joint_winner=joint, target=x in targets,
                                               effective_rank=effective))
                    if x in targets:
                        ranked.append((tag, effective <= 8))
                trial["wrong_reset_before"] = sum(a != b for a,b in zip(start["q"], answer["q"], strict=True))
                trial["wrong_reset_after"] = sum(a != b for a,b in zip(final["q"], answer["q"], strict=True))
        trials[tag] = trial
    hits = sum(hit for _, hit in ranked)
    prior = [(tag, hit) for tag, hit in ranked if tag != EARLY_EN]
    null_pass = all(item["prefix"]["explained"] for item in null)
    passed = bool(ranked) and 2*hits >= len(ranked) and null_pass
    assert rt.awake() < end
    return rt.checkpoint("STAGE1", status="PASS" if passed else "PILOT_GATE_FAILED", cases=trials,
                         hits=hits, missing=len(ranked), original_1742_hits=sum(hit for _, hit in prior),
                         original_1742_missing=len(prior), shuffle_pass=null_pass,
                         shuffle_separation=null, rule_revision=seal["rule_revision"])


if __name__ == "__main__":
    rt.setup()
    actions = dict(register=register, score=score, grade=grade)
    for command in sys.argv[1:]:
        actions[command]()
