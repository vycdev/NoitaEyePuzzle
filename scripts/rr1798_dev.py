"""Develop against archived synthetic floor cases, then grade the exact runs."""

from dataclasses import dataclass
from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import pin, read, write
from rg1797_run import FLOOR720, OLD
from rg1797_rows import Enumerator
from rr1798_repair import Prefix, Relist, SETTINGS, search
from rr1798_run import GEN, LIBRARY, OUT, ROOT, WORK, checkpoint, configure, remaining
from se1731_panel import checked, confirm_pushed
from sp1710_run import make_first

MATES = {"opened-en-shuffle": "opened-en0", "floor-en-shuffle": "floor-en0"}
PLANTS = ("opened-en0", "floor-en0", "opened-fi0", "floor-en1")
ORDER = ("opened-en0", "opened-en-shuffle", "floor-en0", "floor-en-shuffle",
         "opened-fi0", "floor-en1")


@dataclass
class Case:
    packet: Path
    root: Path
    selection: dict
    proposals: dict


def packet_pair(case):
    return [[(x, g) for x, g in zip(text, glyphs, strict=True) if x is not None]
            for text, glyphs in zip(case["crib"], case["ciphertext"], strict=True)]


def archive():
    cases = {}
    for directory, tags, label, name in (
        (OLD, ("opened-en0", "opened-en-shuffle", "opened-fi0"), "OPENED_INPUTS", "opened"),
        (FLOOR720, ("floor-en0", "floor-en-shuffle", "floor-en1"), "PANEL720_INPUTS", "720"),
    ):
        inputs = read(directory / f"{label}.json")["inputs"]
        scratch = ROOT / "generated" / directory.name.split("_2026")[0]
        rows = read(scratch / "solve" / f"proposals-{name}.json")
        for tag in tags:
            decision_path = directory / f"DECISION_{tag}.json"
            assert confirm_pushed(decision_path)
            decision = read(decision_path)
            cases[tag] = Case(checked(decision["packet"]), checked(inputs[tag]["domains"]),
                              decision["selection"], rows[MATES.get(tag, tag)])
    for control, plant in MATES.items():
        assert cases[control].selection == cases[plant].selection
        assert pin(cases[control].root)["sha256"] == pin(cases[plant].root)["sha256"]
        assert packet_pair(read(cases[control].packet)) == packet_pair(read(cases[plant].packet))
    return cases


def original_paths(case, starts):
    return [checked(case.proposals[str(index)]["proposal"]) for index in starts]


def prepare(tag, case, starts, native):
    assert remaining() > 300
    paths = original_paths(case, starts)
    favorite = case.selection["index"]
    assert case.selection["proposal"] == case.proposals[str(favorite)]["proposal"]
    order = [starts.index(favorite), *(i for i, index in enumerate(starts) if index != favorite)]
    proposals = [(starts[i], read(paths[i])) for i in order]
    menus, witness, detail = search(read(case.packet), read(case.root), proposals, native)
    new_path = WORK / "solve" / f"{tag}.repair-menu.json"
    write(new_path, menus)
    first = WORK / "solve" / f"{tag}.first.json"
    guess = proposals[0][1]
    if witness and witness["scope"]:
        # A full-prefix witness seeds the unchanged reader.
        guess = guess | {key: witness[key] for key in ("T", "q")} | {
            "prefix_hits": sum(map(len, packet_pair(read(case.packet))))}
    make_first(guess, checked(case.selection["soft"]), first)
    proof = dict(menu=pin(new_path), first=pin(first),
                 original_menus=[case.proposals[str(i)]["proposal"] for i in starts], **detail)
    write(WORK / "solve" / f"{tag}.repair.json", proof)
    return proof


def launch(runner, tag, case, repair):
    source = WORK / "solve" / f"{tag}.reader-input.json"
    fields = dict(menus=[str(ROOT / spec["path"]) for spec in repair["original_menus"]] +
                        [str(checked(repair["menu"]))],
                  reader_cpu=runner.READER_CPU, concluded=[])
    write(source, fields)
    return runner.exact_job(tag, "reader", case.packet, case.root, checked(repair["first"]),
                            source, runner.READER_CPU)


def diagnose(case, answer, repair, decision):
    selected = read(checked(case.selection["proposal"]))["T"]
    used = {x for body in answer["plaintext"] for x in body[:-1]}
    original = [read(checked(spec))["rankings"] for spec in repair["original_menus"]]
    found = read(checked(repair["menu"]))["rankings"]
    truth = answer["T"]
    wrong = sorted(x for x in used if truth[x] != selected[x])
    absent = sorted(x for x in used if not any(truth[x] in menu[x] for menu in original))
    recovered = [x for x in absent if truth[x] in found[x]]
    left = sorted(set(absent) - set(recovered))
    first = read(checked(repair["first"]))["guess"]["T"]
    by_start, covered = {}, set()
    for trial in repair["starts"]:
        x = trial["start"]
        guess = read(checked(case.proposals[str(x)]["proposal"]))["T"]
        errors = {i for i in used if truth[i] != guess[i]}
        tried = trial["tried"]
        overlaps = [errors.intersection(scope) for scope in tried]
        if x == case.selection["index"]:
            covered.update(set(wrong).intersection(y for scope in tried for y in scope))
        by_start[x] = dict(wrong=sorted(errors), sizes=trial["scope_sizes"],
                           best_hit_count=max(map(len, overlaps), default=0),
                           all_wrong_hit_in_one_scope=any(errors <= set(scope) for scope in tried),
                           wrong_hit_any=sorted(set().union(*overlaps)))
    return dict(wrong_selected=wrong, wrong_in_any_selected_scope=sorted(covered),
                original_absent=absent, recovered_to_union=recovered, still_absent=left,
                listed_but_unselected_at_launch=sorted(x for x in used if first[x] != truth[x] and x not in left),
                first_wrong=sorted(x for x in used if first[x] != truth[x]),
                by_start=by_start, scope_count=repair["scopes"],
                repair_tallies=repair["tallies"], reader_status=decision["status"],
                reader_cpu_seconds=decision["reader_cpu_seconds"])


def oracle_joint(case, answer, repair, split, native):
    """Grade the true release scope once, using only archived synthetic truth."""
    p = Prefix(read(case.packet), read(case.root))
    base = read(checked(case.selection["proposal"]))["T"]
    scope = tuple(x for x in split["wrong_selected"] if p.counts[x])
    expected = {x for x in split["original_absent"] if p.counts[x]}
    old = [dict() for _ in range(p.a)]
    for spec in repair["original_menus"]:
        for x, values in enumerate(read(checked(spec))["rankings"]):
            for row in map(tuple, values):
                if row not in old[x]:
                    old[x][row] = len(old[x])
    true_held = {x: row for x, row in enumerate(answer["T"]) if x not in scope}
    blocks = p.blocks(true_held)
    assert blocks is not None
    by_row = {}
    for x in sorted(expected):
        problem = p.problem(true_held, x, blocks)
        values, detail = native.list(problem)
        assert problem.accepts(answer["T"][x])
        by_row[x] = dict(status=detail["status"], list_size=detail["list_size"],
                         lower_bound=detail["list_size_lower_bound"],
                         planted_in_initial_list=values is not None and answer["T"][x] in values)
    search = Relist(p, native, old, process_time() + 20)
    witness = search.solve(base, scope)
    recovered = [x for x in sorted(expected) if tuple(answer["T"][x]) in search.novel[x]]
    return dict(true_observed_scope=list(scope), absent_without_a_transition=sorted(
                    set(split["original_absent"]) - expected),
                initial_domains=by_row, found_prefix_witness=bool(witness),
                missing_rows_relisted=recovered, tallies=dict(search.tally),
                oracle_only=True)



def grade(runner, cases, repairs, native):
    decisions = {tag: read(OUT / f"DECISION_dev-{tag}.json") for tag in ORDER}
    answers = {**read(OLD / "OPENED_PACKETS.json")["answers"],
               **read(FLOOR720 / "FLOOR_SEALED.json")["answer_commitments"]}
    oracle_prior = read(GEN / "REACH.json")["historical_cases"]
    grades, splits = {}, {}
    for tag, case in cases.items():
        answer = read(checked(answers[tag])) if tag in PLANTS else None
        decision = decisions[tag]
        grades[tag] = runner.grade_case(tag, read(case.packet), decision, answer) | {
            "reader_cpu_seconds": decision["reader_cpu_seconds"]}
        if tag in oracle_prior:
            split = diagnose(case, answer, repairs[tag], decision)
            split["1797_oracle_listed"] = oracle_prior[tag]["modes"]["oracle"]["listed"]
            split["joint_release_oracle"] = oracle_joint(case, answer, repairs[tag], split, native)
            splits[tag] = checkpoint(f"SPLIT_{tag}", status="COMPLETE", **split)
    gates = dict(en600=grades["opened-en0"]["status"] == "PASS",
                 shuffle600=grades["opened-en-shuffle"]["status"] == "SILENT",
                 fi600=grades["opened-fi0"]["status"] == "PASS",
                 en720_regression=grades["floor-en1"]["status"] == "PASS")
    checkpoint("STAGE1", status="PASS" if all(gates.values()) else "FAIL", gates=gates,
               grades=grades, splits={tag: pin(OUT / f"SPLIT_{tag}.json") for tag in splits},
               development_only=True, gate_credit=False)


def main(action):
    runner, _ = configure()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    cases = archive()
    native = Enumerator(LIBRARY)
    if action == "prepare":
        if not (OUT / "STAGE1_START.json").exists():
            checkpoint("STAGE1_START", status="RUNNING", settings=SETTINGS,
                       reader_cpu_seconds=runner.READER_CPU, workers=2)
        for tag in PLANTS:
            result = prepare(f"dev-{tag}", cases[tag], runner.STARTS, native)
            checkpoint(f"REPAIR_{tag}", status="PREFIX_WITNESS" if result["prefix_witness"] else "NO_PREFIX_WITNESS",
                       **result, historical_synthetic_only=True)
    else:
        assert action == "read" and read(OUT / "CHECKS.json")["status"] == "PASS"
        assert remaining() > 300
        repairs = {tag: read(OUT / f"REPAIR_{MATES.get(tag, tag)}.json") for tag in ORDER}

        def begin(tag):
            return launch(runner, f"dev-{tag}", cases[tag], repairs[tag])

        def collect(tag, job, args, timing):
            result = runner.result(job, args[0], timing, cases[tag].packet)
            checkpoint(f"DECISION_dev-{tag}", **result, packet=pin(cases[tag].packet),
                       repair=pin(OUT / f"REPAIR_{MATES.get(tag, tag)}.json"),
                       reader_budget_cpu_seconds=runner.READER_CPU, development_only=True)

        runner.collect_parallel([tag for tag in ORDER if not (OUT / f"DECISION_dev-{tag}.json").exists()],
                                begin, collect, workers=2)
        grade(runner, cases, repairs, native)


if __name__ == "__main__":
    main(sys.argv[1])
