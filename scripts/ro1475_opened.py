"""Replay published synthetic controls and audit the opened reader-withheld cases."""
from dataclasses import replace
from pathlib import Path
from random import Random
import shutil
import sys

from ro1475_runtime import (
    OUT, PYTHON, ROOT, WORK, checked, checkpoint, committed, git, pin, read, setup, supervise, write,
)
import ro1475_pipeline as pipe
from cl1466_engine import load_case
from lf1458_family import family
from sc1409_replay_io import Case, parse
from se1468_packets import replay
from sg1470_common import ASSETS

SG = ROOT / "results/structgate716_1470_20261119"
CL = ROOT / "results/clauselean_1466_20261119"
PS = ROOT / "results/poolsel_1472_20261119"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
FE = ROOT / "results/frontentry_1469_20261119"
LABELS = ("en0", "en1", "fi0", "fi1")
ENGINE = "2c8154cd2226b274379c4ce506517850df081af2"
SELECTOR = "79cbf1a5dd7e0544563886877dc4c0039082c3ce"
REFUTER = "9b5abab64"


def pins():
    refs = [(ENGINE, [ROOT / row["path"] for row in read(SG / "ENGINE_PIN.json")["implementation"]]),
            (REFUTER, sorted((ROOT / "scripts").glob("lf1458_*.py")) + [pipe.FAMILY]),
            (SELECTOR, [pipe.C2_FREEZE, *[ROOT / spec["path"] for spec in
                                          read(pipe.C2_FREEZE)["implementation"]]])]
    records = {}
    for ref, files in refs:
        for path in files:
            committed(path, ref)
        records[git("rev-parse", ref).decode().strip()] = [pin(path) for path in files]
    artifacts = [(pipe.PROP, read(SG / "STAGE3.json")["build"]),
                 (pipe.ROOT_BIN, read(SG / "ENGINE_PIN.json")["build"])]
    binary_pins = []
    for path, spec in artifacts:
        checked(spec["source"])
        original = checked(spec["binary"])
        if not path.exists():
            shutil.copyfile(original, path)
            path.chmod(0o755)
        binary_pins.append(pin(checked(dict(spec["binary"], path=str(path)))))
    scoring = [item for item in read(ASSETS.parents[2] / "RUN_FREEZE.json")["assets"]
               if Path(item["path"]).name in ("lm_en.bin", "lm_fi.bin", "S_en.bin", "S_fi.bin")]
    assert len(scoring) == 4
    for row in scoring:
        checked(row)
    write(OUT / "PINS.json", dict(revisions=records, binaries=binary_pins, scoring=scoring,
                                checksum_scope="Engine, refuter, selector, family, and score assets"))


def layouts():
    rows = read(pipe.FAMILY)["29"]
    assert rows == [dict(row, readers=list(row["readers"])) for row in family(29, 27)]
    assert len(rows) == len({tuple(row["readers"]) for row in rows}) == 82
    return rows


def by_layout(name):
    return next(layout for layout in layouts() if layout["id"] == name)


def neutral(case):
    language = Path(case.lm).stem.removeprefix("lm_")
    assert language in ("en", "fi")
    data = pipe.solver_data(case)
    data.update(lm=str((ASSETS / f"lm_{language}.bin").relative_to(ROOT)),
                source_model=str((ASSETS / f"S_{language}.bin").relative_to(ROOT)))
    return Case(**(data | {field: dict(data[field]) for field in ("moves", "names")}))


def original1470(label):
    return load_case(checked(read(SG / "SEALED_INPUTS.json")["cases"][label]["input"]))


def answer1470(label):
    from sg1470_packets import materialize, normalized_hash, scope

    plan, seal = read(SG / "PROTOCOL.json"), read(SG / "SEALED_INPUTS.json")["cases"][label]
    row = next(row for row in plan["cases"] if row["case"] == label)
    book = next(book for book in read(checked(plan["sources"]))["books"] if book["case"] == label)
    packet, solver, answer, *_ = materialize(row, book, scope()[0])
    assert solver == read(checked(seal["input"])) and normalized_hash(answer) == seal["answer_sha256"]
    return packet, answer


def archive1470(label):
    saved = read(SG / "OUTPUT_SEAL.json")["cases"][label]
    output = checked(saved["output"]) if saved["output"] else None
    state, rows = pipe.load_certificates(output, saved["timing"]) if output else (saved["root_status"], [])
    return dict(state=state, certificates=len(rows), root_timing=saved["root"],
                solve_timing=saved["timing"], output=str(output) if output else None,
                archived=pin(output) if output else None)


def refute1470(label):
    saved = read(SG / f"REFUTE_{label.upper()}.json")
    rows = [{key: row.get(key) for key in ("id", "status", "layer", "depth", "seconds")} for row in saved["rows"]]
    survivors = sorted((row for row in rows if pipe.retain(row["status"])), key=lambda row: -row["depth"])
    return dict(survivors=[row["id"] for row in survivors], rows=rows,
                archived=pin(SG / f"REFUTE_{label.upper()}.json"))


def replay1466():
    spec = read(CL / "STAGE3_INPUTS.json")["cases"]["en0"]
    layout = by_layout(spec["layout"])
    case = neutral(load_case(checked(spec["packet"], LANE2)))
    directory = WORK / "correctness/1466_en0"
    result = yield from pipe.solve(case, layout, directory)
    previous = read(CL / "STAGE3.json")["cases"]["en0_lean"]
    old = checked(previous["output"], LANE2)
    saved = dict(state=previous["status"], certificates=previous["certificates"], output=str(old),
                 solve_timing=previous["child"])
    archived_pool = pipe.layout_pool(case, layout, saved)
    new_pool = pipe.layout_pool(case, layout, result)
    chosen, _ = new_pool.c1()
    old_choice, _ = archived_pool.c1()
    prior_root = read(checked(spec["root"], LANE2))
    assert read(directory / "root.json")["root_domains"] == prior_root["root_domains"]
    assert chosen is not None and old_choice is not None
    assert bytes(new_pool.texts[chosen]) == bytes(archived_pool.texts[old_choice])
    digest = new_pool.records[chosen]["text_sha256"]
    assert digest == previous["C1"]["text_sha256"]
    return dict(text_sha256=digest, identical_bytes=1027, messages=9, result=result, archive=pin(old))


def replay1470_fi0():
    label = "fi0"
    packet, answer = answer1470(label)
    name = read(SG / "SEALED_INPUTS.json")["cases"][label]["layout"]
    result = archive1470(label)
    case = neutral(original1470(label))
    pool = pipe.layout_pool(case, by_layout(name), result)
    chosen = pipe.select(pool)["C2"]
    assert chosen is not None and chosen["text_sha256"] == read(SG / "DECISION_SEAL.json")["cases"][label]["C1"]["text_sha256"]
    assert bytes(pool.texts[chosen["layout_rank"]-1]) == replay(packet, answer)
    return dict(C2=chosen, correct=1027, messages=9, layout=name)


def exact_toy_child(packet, root, output):
    from cl1466_checks import exhaust
    from sc1409_replay_io import text_hash

    result = exhaust(load_case(packet), read(root))
    write(output, [[q, moves, text_hash(text)] for (q, moves), text in sorted(result.items())])


def toy_checks():
    from cs1464_checks import banks, brute_force, frozen_key
    from rv1454_toys import encode
    from sc1409_replay_io import text_hash

    rng = Random(14750007)
    rows = [dict(row, readers=list(row["readers"])) for row in family(7, 3)]
    legal = [row for row in rows if row["row_zero_legal"]]
    controls = []
    for trial in range(28):
        name = f"{trial:02d}"
        directory = WORK / "correctness/toys" / name
        readers = rng.choice(legal)
        q = rng.sample(range(7), 7)
        moves = [rng.choice(bank) for bank in banks(tuple(readers["readers"]))]
        text = [[rng.randrange(2 if trial % 7 == 0 else 3) for _ in range(12 + j)]
                for j in range(3)]
        text[1][0] = text[0][0]
        cipher = [list(row) for row in encode(text, tuple(q), moves, readers["readers"])]
        if trial >= 24:
            cipher[1][0] = (cipher[1][0] + 1) % 7
        sizes = [round(len(row)*7/16) for row in text]
        crib = [row[:size] + [None]*(len(row)-size) for row, size in zip(text, sizes, strict=True)]
        case = Case(7, 3, dict(zip(range(4), q)), {0: list(range(7))}, cipher, crib,
                    str((ASSETS / "lm_en.bin").relative_to(ROOT)),
                    str((ASSETS / "S_en.bin").relative_to(ROOT)))
        expected = {}
        for layout in legal:
            clamped = pipe.clamped(case, layout)
            # The brute-force bank and full trace are independent of both root tests.
            expected[layout["id"]] = {key: text_hash(pt) for key, pt in brute_force(clamped).items()}
        if trial < 24:
            assert frozen_key(q, moves) in expected[readers["id"]]
        else:
            assert not any(expected.values())
        scan = yield from pipe.refute(case, rows, directory / "refute", toy=True)
        survivors = scan["survivors"]
        assert len(survivors) <= pipe.MAX_SURVIVORS
        assert all(row["status"] != "CAPPED" for row in scan["rows"])
        result = {}
        for layout in rows:
            label = layout["id"]
            if label not in survivors:
                assert not expected.get(label), (name, label, "refuter lost keys")
                continue
            folder = directory / label
            packet, root, task = pipe.prepare_root(case, layout, folder)
            status = pipe.verdict(root, (yield task))["status"]
            assert status in ("UNSAT", "ROOT_COMPLETE")
            found = {}
            if status == "ROOT_COMPLETE":
                output = folder / "keys.json"
                timing = yield pipe.job(folder / "enumerate", 30, PYTHON, "-B", Path(__file__),
                                        "toy-child", packet, root, output)
                assert not timing["watchdog"]
                found = {frozen_key(q, moves): digest for q, moves, digest in read(output)}
            assert found == expected[label], (name, label, len(found), len(expected[label]))
            result[label] = len(found)
        controls.append(dict(trial=trial, survivors=survivors, legal_pairs=sum(map(len, expected.values())),
                             pairs_per_survivor=result, reset_conflict=trial >= 24))
        write(directory / "check.json", controls[-1])
    return controls


def refuter_and_toys():
    folder = WORK / "correctness/1470_en1"
    if (folder / "summary.json").is_file():
        check = read(folder / "summary.json")
    else:
        check = yield from pipe.refute(neutral(original1470("en1")), layouts(), folder)
    saved = refute1470("en1")
    assert [(row["id"], pipe.retain(row["status"]), row["layer"]) for row in check["rows"]] == [
        (row["id"], pipe.retain(row["status"]), row["layer"]) for row in saved["rows"]]
    assert check["survivors"] == saved["survivors"]
    changes = [dict(layout=new["id"], archived=old["status"], replay=new["status"])
               for old, new in zip(saved["rows"], check["rows"], strict=True)
               if old["status"] != new["status"]]
    assert all({row["archived"], row["replay"]} == {"ROOT_COMPLETE", "CAPPED"} for row in changes)
    write(OUT / "REPLAY_REFUTE.json", dict(check, nonrefutation_timing_changes=changes))
    toys = yield from toy_checks()
    write(OUT / "TOYS.json", dict(cases=toys, legal_pairs=sum(row["legal_pairs"] for row in toys),
                                 trials=len(toys), method="Exhaustive keys and text for every retained layout"))
    return toys


def correctness():
    start = OUT / "STAGE0_START.json"
    if start.exists():
        checkpoint("STAGE0_RESUME", status="RUNNING",
                   previous_error="Comparison treated a cap that resolved at replay as a changed verdict. Both statuses retain the layout. All 82 retain/refute decisions and layers agree.",
                   interrupted_replay=pin(WORK / "correctness_initial.log"))
    else:
        checkpoint("STAGE0_START", status="RUNNING")
    pins()
    fi = replay1470_fi0()
    write(OUT / "REPLAY_C2.json", fi)
    py, toys = supervise(replay1466(), refuter_and_toys())
    checkpoint("STAGE0", status="PASS", replay1466=py, replay1470_fi0=fi,
               exact_toys=len(toys), legal_toy_pairs=sum(row["legal_pairs"] for row in toys))


def original1469(label):
    from hashlib import sha256

    seal = next(row for row in read(FE / "PANEL_INPUTS.json")["rows"] if row["case"] == label)
    case = neutral(parse(checked(seal["packet"], LANE1)))
    external = LANE1 / "generated/fe1469/panel/evaluator" / f"{label}.json"
    assert sha256(external.read_bytes()).hexdigest() == seal["answer_sha256"]
    answer = read(external)
    layout = by_layout(seal["layout"])
    assert answer["readers"] == layout["readers"]
    text = replay(pipe.packet_for_scores(pipe.clamped(case, layout)), answer)
    return case, layout["id"], text


def opened_case(step, label, rows):
    from ro1475_grade import grade_case

    if step == 1470:
        case = neutral(original1470(label))
        true_layout = read(SG / "SEALED_INPUTS.json")["cases"][label]["layout"]
        packet, answer = answer1470(label)
        text = replay(packet, answer)
        archive = {true_layout: archive1470(label)}
        archived_refute = refute1470(label)
    else:
        case, true_layout, text = original1469(label)
        archive, archived_refute = None, None
    directory = WORK / "opened" / f"{step}_{label}"
    directory.mkdir(parents=True, exist_ok=True)
    result, pools, combined = yield from pipe.run(case, rows, directory, archive, archived_refute)
    grade = grade_case(result, pools, combined, text, true_layout)
    assert true_layout in grade["survivors"], (step, label, "known legal layout refuted")
    write(directory / "full.json", result)
    checkpoint(f"OPEN_{step}_{label.upper()}", status="SAFETY_FAILURE" if grade["wrong_layout_safety_failure"]
               else "GRADED", case=grade, bulk=pin(directory / "full.json"),
               total_nine_message_replays=sum(x["certificates"] for x in grade["per_layout"].values()))
    return grade


def opened():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    if (OUT / "STAGE1_START.json").exists():
        checkpoint("STAGE1_RESUME", status="REUSING_REAPED_CASES",
                   correction="Create the output directory for archive-only cases. Reuse each existing graded receipt and its checked bundle.",
                   interrupted_log=pin(WORK / "opened_initial.log"))
    else:
        checkpoint("STAGE1_START", status="RUNNING")
    rows = layouts()

    def lane(tags):
        found = {}
        for step, label in tags:
            receipt = OUT / f"OPEN_{step}_{label.upper()}.json"
            if receipt.exists():
                saved = read(receipt)
                checked(saved["bulk"])
                found[f"{step}_{label}"] = saved["case"]
            else:
                found[f"{step}_{label}"] = yield from opened_case(step, label, rows)
        return found

    a, b = supervise(lane([(1470, "en1"), (1469, "en1"), (1469, "fi1")]),
                     lane([(1469, "en0"), (1469, "fi0"), (1470, "en0"), (1470, "fi0"), (1470, "fi1")]))
    cases = a | b
    stops = {name: row["wrong_layout_safety_failure"] for name, row in cases.items()
             if row["wrong_layout_safety_failure"]}
    losses = {method: [name for name, row in cases.items()
                       if row["supplied_layout"] and row["supplied_layout"][method]
                       and row["supplied_layout"][method]["correct"] >= 1007
                       and (row["union"][method] is None or row["union"][method]["correct"] < 1007)]
              for method in ("C2", "C1")}
    checkpoint("STAGE1", status="SAFETY_FAILURE" if stops else "ADVANCE", cases=cases,
               safety_failures=stops, recoveries_lost=losses)


if __name__ == "__main__":
    if sys.argv[1] == "toy-child":
        exact_toy_child(*map(Path, sys.argv[2:]))
    else:
        setup()
        if sys.argv[1] == "correctness":
            correctness()
        elif sys.argv[1] == "opened":
            opened()
        else:
            raise ValueError(sys.argv[1])
