"""Check and run frozen MOVE83B rungs; independently re-encrypt before grading."""
from collections import Counter
from itertools import permutations
from pathlib import Path
import sys

from nm1399_run import GLYPHS, encrypt, legal_row, read_jsonl
import mb1405_run as task

MODE = "transport"
FREEZE_REVISION = "84b40e2e9527e86ddd54270a68e7a1619c8e758c"


def fixture_toy(deadline):
    case = task.old_input("toy_cert")
    lines = case.read_text().splitlines()
    bodies = [list(map(int, line.split())) for line in lines if len(line.split()) == 61]
    assert len(bodies) == 4 and all(row[0] == 30 for row in bodies)
    cipher = [row[1:31] for row in bodies]
    text = [row[31:] for row in bodies]
    cards = 7
    names = dict(tuple(map(int, line.split())) for line in lines[-cards:])
    q = [names[r] for r in range(cards)]
    identity = list(range(cards))
    packet = dict(n=cards, a=2, readers=[0, 3], ciphertext=cipher, crib=text)
    legal = [row for row in permutations(range(cards)) if legal_row(row, cards, packet["readers"], 1)]
    exact = {row for row in legal if encrypt(packet, q, [identity, row], text) == cipher}
    assert exact
    inp = task.duplicate(case, "toy", 30)
    path, result, _ = task.native("toy", task.BIN, inp, 30, deadline, MODE)
    all_witnesses = read_jsonl(task.suffix(path, ".texts.jsonl"))
    assert {tuple(item["witness"]["T"][1]) for item in all_witnesses} == exact
    assert result["certified_completions"] == len(exact) and result["status"] == "ALL"
    task.grade(path, result, packet, dict(plaintext=text), names)
    return dict(permutations=5040, structural_reader_legal=len(legal), certificates=len(exact))


def score_case(name, source, cap, deadline, lang, count, diagnose=False, deranged=False):
    packet, truth = task.packet_for(lang, 100)
    key = truth["key"]
    frequency = Counter(x for body in packet["crib"] for x in body)
    order = sorted(range(packet["a"]), key=lambda x: (-frequency[x], x))
    names = dict(enumerate(key["q"])) if count is not None else {}
    moves = {x: key["T"][x] for x in order[:count]} if count else {}
    tracker = None
    if diagnose:
        tracker = (task.WORK / "inputs" / f"diagnostic_{lang}.key").resolve()
        assert tracker.exists()
    inp = task.duplicate(source, name, cap, tracker=tracker)
    lines = inp.read_text().splitlines()
    if deranged:
        names = dict(tuple(map(int, row.split())) for row in lines[-packet["n"]:])
        conflicts = sum(names[packet["readers"][body[0]]] != cipher[0]
                        for body, cipher in zip(packet["crib"], packet["ciphertext"], strict=True))
        assert conflicts == 9 and all(key["q"][r] != name for r, name in names.items())
    else:
        for x in range(packet["a"]):
            wanted = moves.get(x, [-1] * packet["n"])
            lines[2 + x] = " ".join(map(str, wanted))
        inp.write_text("\n".join(lines) + "\n")
    path, result, timing = task.native(name, task.BIN, inp, cap, deadline, MODE)
    witnesses = task.grade(path, result, packet, truth, names, moves)
    assert result["certified_completions"] == len(witnesses)
    if witnesses:
        assert all(row["correct"] == 1027 and row["reencrypted"] == 9 for row in witnesses)
    branch = task.read(task.suffix(path, ".transport.json"))
    grade = dict(tag=name, language=lang, known=1027, names=len(names),
                 moves=[GLYPHS[x] for x in moves], cap_seconds=cap, status=result["status"],
                 certificates=len(witnesses), witnesses=witnesses, seconds=result["elapsed_seconds"],
                 first_certificate_seconds=result["first_certificate_seconds"],
                 nodes=result["nodes"], depth=result["maximum_depth"], beam_pruned=result["beam_pruned"],
                 frontier_peak=result["frontier_peak"], transport=branch,
                 timing=timing, input=task.pin(inp), seal=task.pin(path.with_suffix(".seal")))
    if deranged:
        assert result["status"] == "UNSAT" and not witnesses
        grade["conflicting_openings"] = conflicts
    task.checkpoint(f"GRADE_{name}", **grade)
    return grade


def stage2():
    deadline = task.begin(2)
    source = "scripts/mb1405_decode.cpp"
    timing = task.run("variant_build", ["clang++", *task.FLAGS, source, "-o", task.BIN], 90, deadline)
    task.checkpoint("BUILD", status="PASS", timing=timing, binary=task.pin(task.BIN), flags=task.FLAGS,
                    sources=[task.pin(path) for path in (source, "scripts/mb1405_moves.h", "scripts/mb1405_transport.h")])
    audited = task.WORK / "audit"
    task.run("audit_build", ["clang++", *task.FLAGS, "scripts/mb1405_audit.cpp", "-o", audited], 90, deadline)
    audit_timing = task.run("audit", [audited], 25, deadline)
    audit = dict(output=(task.WORK / "tmp/audit.log").read_text().strip(), timing=audit_timing)
    toy = fixture_toy(deadline)
    roots = {}
    old_stage = task.read(task.RECEIPTS / "STAGE1.json")
    for name in task.ROOTS:
        tag = name + "_transport"
        inp = task.duplicate(task.old_input(name), tag, 60)
        path, result, timing = task.native(tag, task.BIN, inp, 60, deadline, "transport-root")
        old = task.seal(name)
        historical = task.read(old["files"][1]["path"])
        observed = task.read(task.suffix(path, ".root.json"))
        assert result["status"] == "ROOT_COMPLETE" and observed["complete"] and observed["consistent"]
        assert observed["rows"] == old["root"]["rows"] and observed["initial_rows"] == old["root"]["initial_rows"]
        assert sum(observed["rows"]) == old_stage["roots"][name]["rows"]
        assert result["root_domains"] == historical["root_domains"]
        roots[name] = dict(rows=observed["rows"], row_sum=sum(observed["rows"]),
                           exact_root_masks=True, timing=timing)
    inp = task.duplicate(task.old_input(task.PREFIX_CASE), "prefix_new_off", 120, limit=300)
    path, _, timing = task.native("prefix_new_off", task.BIN, inp, 120, deadline)
    prefix = dict(task.check_prefix(path), timing=timing)
    fi9 = score_case("check_fi9", task.old_input("fi100_9moves_600"), 60, deadline, "fi", 9)
    expected = task.read(task.RECEIPTS / "GRADE_fi100_9moves_600.json")["best"]["text_sha256"]
    assert fi9["certificates"] == 1 and fi9["witnesses"][0]["text_sha256"] == expected
    task.checkpoint("STAGE2", status="PASS", frozen_revision=FREEZE_REVISION, toy=toy,
                    audit=audit, roots=roots, prefix_options_off=prefix, finnish_plus9=fi9)
    return fi9


def baseline_planted():
    trace = task.read(task.OUT / "TRACE.json")["languages"]["en"]
    old = task.seal("en100_9moves_600")
    log = Path(old["files"][2]["path"])
    records = read_jsonl(log)
    off = trace["first_off_path"]
    assert trace["replay_record_count"] >= off["node"]
    assert off["truth_rank"] == 2 and off["truth_depth"] == off["depth"]
    assert all(row["depth"] > off["depth"] for row in records[off["node"]:])
    assert old["native"]["nodes"] - len(records) <= 1 and not old["native"]["beam_pruned"]
    return dict(deepest_completed_planted=trace["parent"]["depth"],
                competing_sibling_depth=off["depth"], overall_depth=old["native"]["maximum_depth"],
                records=len(records), capped_incomplete_nodes=old["native"]["nodes"] - len(records))


def stage3():
    deadline = task.begin(3)
    assert task.read(task.OUT / "STAGE2.json")["status"] == "PASS"
    task.verify(task.read(task.OUT / "BUILD.json")["binary"])
    base = baseline_planted()
    pilot = score_case("pilot_en9", task.old_input("en100_9moves_600"), 600, deadline, "en", 9, True)
    depth = pilot["transport"]["deepest_planted_expansion"]
    qualified = pilot["certificates"] > 0 or depth > base["competing_sibling_depth"]
    task.checkpoint("STAGE3", status="QUALIFIED" if qualified else "STOP_NO_PROGRESS",
                    baseline=base, pilot=pilot, expanded_planted_depth=depth,
                    comparison="The 1401 600-second log never returned to the competing sibling depth. "
                               "One in-flight node was unlogged; qualification conservatively beats even that depth.")
    return qualified


def rung(lang, count, cap, deadline):
    key = "none" if count is None else str(count)
    source = task.old_input(f"root_{lang}_{'unknown' if count is None else 'all'}")
    return score_case(f"ladder_{lang}_{key}_{cap}", source, cap, deadline, lang, count, True)


def stage4():
    deadline = task.begin(4)
    pilot = task.read(task.OUT / "STAGE3.json")["pilot"]
    fi9 = task.read(task.OUT / "STAGE2.json")["finnish_plus9"]
    control = score_case("deranged", task.old_input("en100_deranged"), 8, deadline, "en", 0, deranged=True)
    outcome = {"en": [], "fi": [fi9]}
    lowest = {"en": None, "fi": fi9["tag"]}
    qualified = []
    blocked = {}
    if pilot["certificates"]:
        outcome["en"].append(pilot)
        lowest["en"] = pilot["tag"]
    for lang in task.LANGUAGES:
        counts = (9, 3, 0, None) if lang == "en" and not pilot["certificates"] else (3, 0, None)
        for count in counts:
            try:
                result = rung(lang, count, 600, deadline)
                outcome[lang].append(result)
                if result["certificates"]:
                    lowest[lang] = result["tag"]
                    if count is None:
                        qualified.append(lang)
                    continue
                retry = rung(lang, count, 1800, deadline)
                outcome[lang].append(retry)
                if retry["certificates"]:
                    lowest[lang] = retry["tag"]
                    if count is None:
                        qualified.append(lang)
                break
            except TimeoutError as error:
                blocked[lang] = str(error)
                break
    task.checkpoint("STAGE4", status="STAGE_TIME_LIMIT" if blocked else "COMPLETE",
                    ladder=outcome, lowest=lowest, partial_qualified=qualified, blocked=blocked,
                    control=control)
    return qualified


def main():
    stages = tuple(map(int, sys.argv[1:]))
    if 2 in stages:
        stage2()
    if 3 in stages and not stage3():
        return
    if 4 in stages:
        if task.read(task.OUT / "STAGE3.json")["status"] == "QUALIFIED":
            stage4()


if __name__ == "__main__":
    main()
