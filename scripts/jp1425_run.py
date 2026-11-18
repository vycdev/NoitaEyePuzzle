"""Build, validate and measure the repeated-card root filter."""
import argparse
import itertools
import math
import random
import shutil
import statistics
import subprocess
from pathlib import Path

from jp1425_packets import (answer_path, case_path, legal_row, render, verify,
                            write_tracker)
from jp1425_pilot import NULL_SEED, PANEL_SECONDS, PILOT_SECONDS, run_case, synthetic_null
from jp1425_replay import BUILD, CASES, PRIOR
from jp1425_runtime import OUT, ROOT, WORK, begin, checkpoint, load, pin, timed
from lb1394_common import verify_pin

ALPHABET = "abcdefghijklmnopqrstuvwxyz "
CONTROL = "1389_fi1"
OLD_29 = ROOT / "results/cardscale43_1423_20261118/RUN_pilot29.json"
SCRIPTS = ROOT / "scripts"
COUNT_CAP = 600
FREEZE_PATH = OUT / "FILTER_FREEZE.json"


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Unexpected engine structure: {old!r}")
    return source.replace(old, new)


def build():
    prior = load(PRIOR / "STAGE0.json")
    for spec in prior["assets"]:
        source = ROOT / verify_pin(spec)["path"]
        target = WORK / "assets" / source.name
        if not target.exists():
            shutil.copyfile(source, target)
        verify_pin(spec, target)
    result = {}
    for deck in (29, 43):
        spec = prior["builds"][f"fast{deck}"]["source"]
        source = (BUILD / f"fast{deck}.cpp")
        verify_pin(spec, source)
        engine = replace_once(source.read_text(), "struct Solver{",
                              '#include "jp1425_tracks.h"\nstruct Solver{\n bool joint_counts=false;')
        engine = replace_once(
            engine, "   rootok=propagate();rootdone=true;",
            "   rootok=propagate();\n"
            "   if(rootok)rootok=jp1425_root(*this,!joint_counts);\n"
            "   if(joint_counts)return;\n"
            "   rootdone=true;")
        engine = replace_once(engine, 'if(arg=="--rowbranch"',
                              'if(arg=="--joint-counts"){s.joint_counts=true;}else if(arg=="--rowbranch"')
        copy = WORK / f"joint{deck}.cpp"
        copy.write_text(engine)
        output = WORK / f"joint{deck}"
        child = timed(f"build{deck}", ["clang++", "-O3", "-std=c++17",
                      "-Wno-deprecated-declarations", "-I", SCRIPTS, copy, "-o", output], 100)
        assert child["returncode"] == 0 and child["watchdog"] is None
        result[deck] = dict(base=spec, source=pin(copy), binary=pin(output), child=child)
    checkpoint("BUILD", decks=result)


def count(tag, deck, path):
    output = WORK / "runs" / f"{tag}.json"
    assert not Path(str(output) + ".joint.json").exists()
    binary = WORK / f"joint{29 if deck == 7 else deck}"
    child = timed(tag, [binary, path, output, "--joint-counts"], COUNT_CAP)
    assert child["returncode"] == 0 and child["watchdog"] is None
    stats_path = Path(str(output) + ".joint.json")
    assert stats_path.is_file(), f"{tag} did not produce full root statistics"
    result = load(stats_path)
    assert result["consistent"]
    for row in result["letters"]:
        assert row["initial"] - row["retained"] == sum(
            row[key] for key in ("required_move_rejections", "changed_baseline_rejections",
                                 "repeated_move_rejections"))
    return result, dict(input=pin(path), output=pin(stats_path), child=child)


def existing(case):
    prior = load(PRIOR / "STAGE0.json")
    spec = prior["inputs"][case]
    for field, dest in (("packet", case_path(case)), ("answer", answer_path(case))):
        source = ROOT / verify_pin(spec[field])["path"]
        if not dest.exists():
            shutil.copyfile(source, dest)
        verify_pin(spec[field], dest)
    p, answer = load(case_path(case)), load(answer_path(case))
    assert len(verify(answer, p)) == 1027
    verify_pin(spec["tracker"], write_tracker(case, answer))
    return p


def existing_count(case):
    baseline = load(OUT / "STAGE0.json")["cases"][case]
    existing(case)
    path = ROOT / verify_pin(baseline["input"])["path"]
    result, receipt = count(f"joint_{case}", baseline["deck"], path)
    assert result["truth_survives"]
    assert [r["initial"] for r in result["letters"]] == baseline["rows"]
    return compact(result, receipt)


def compact(result, receipt):
    for letter, row in zip(ALPHABET, result["letters"], strict=True):
        row["letter"] = letter if letter != " " else "space"
    rows = result["letters"][1:]
    return dict(result, **receipt, a=statistics.median(r["initial"] for r in rows),
                filtered=statistics.median(r["retained"] for r in rows),
                shrunk=sum(r["initial"] != r["retained"] for r in rows))


def toy():
    """Enumerate legal names and rows independently for the known prefix only."""
    n, a = 7, 3
    readers = [n * x // a for x in range(a)]
    decks = list(itertools.permutations(range(n)))
    moves = [[row for row in decks if legal_row(list(row), x, readers, n)] for x in range(a)]
    branches = list(itertools.product(*moves))
    results = []

    def encrypt(text, deck, rows):
        cipher = []
        for letter in text:
            cipher.append(deck[readers[letter]])
            deck = tuple(deck[(old + 1) % n] for old in rows[letter])
        return cipher

    for seed in range(1425001, 1425009):
        rng = random.Random(seed)
        lengths = (8, 9)
        q = rng.choice(decks)
        planted = rng.choice(branches)
        text = [[rng.randrange(a) for _ in range(size + 1)] for size in lengths]
        crib = [row[:size] + [None] for row, size in zip(text, lengths, strict=True)]
        ct = [encrypt(row, q, planted) for row in text]
        packet = dict(n=n, a=a, readers=readers, language="en", crib=crib, ciphertext=ct)
        tag = f"toy_{seed}"
        tracker = write_tracker(tag, dict(q=q, T=planted))
        path = render(tag, packet, seconds=60, seed=seed, tracker=tracker, beam=0)
        result, receipt = count(tag, n, path)
        assert result["truth_survives"]
        permitted = [{tuple(row) for row in record["rows"]} for record in result["letters"]]
        supports = [set() for _ in range(a)]
        legal_keys = 0
        for rows in branches:
            # Explicitly enumerate every joint row tuple. Its physical
            # replay gives a partial bijection of initial sites to names.
            assignments = set()
            for t, c, size in zip(text, ct, lengths, strict=True):
                initial_sites = encrypt(t[:size], tuple(range(n)), rows)
                assignments.update(zip(initial_sites, c[:size], strict=True))
            if len(assignments) != len({site for site, _ in assignments}):
                continue
            if len(assignments) != len({name for _, name in assignments}):
                continue
            legal_keys += math.factorial(n - len(assignments))
            for found, row in zip(supports, rows, strict=True):
                found.add(row)
        assert legal_keys and all(found <= kept for found, kept in zip(supports, permitted, strict=True))
        results.append(dict(seed=seed, brute_force_keys=len(decks) * len(branches),
                            enumerated_row_tuples=len(branches),
                            consistent_keys=legal_keys, exact_row_support_sizes=list(map(len, supports)),
                            rejection_sizes=[r["initial"] - r["retained"] for r in result["letters"]],
                            repeated_move_rejections=sum(r["repeated_move_rejections"]
                                                         for r in result["letters"]),
                            **receipt))
    assert sum(sum(r["rejection_sizes"]) for r in results) > 0, "Vacuous toy rejection check"
    checkpoint("TOY", cases=results)


def control_counts():
    checkpoint("CONTROL_COUNTS", case=CONTROL, **existing_count(CONTROL))


def control():
    existing(CONTROL)
    actual = run_case("control29", CONTROL, 600, "joint29")
    old = load(OLD_29)
    for field in ("R2", "C1"):
        a = actual["selected"][field]
        b = old["selected"][field]
        assert a["correct"] == b["correct"] == 1027 and a["text_sha256"] == b["text_sha256"]
    checkpoint("CONTROL", same_text=True, reference=pin(OLD_29), **{
        key: actual[key] for key in ("first_certificate_seconds", "certificates",
                                    "distinct_certificates", "selected", "planted")})


def freeze():
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    assert load(OUT / "CONTROL.json")["same_text"]
    assert all(not (WORK / "runs" / f"joint_{case}.json.joint.json").exists()
               for case in CASES if case != CONTROL)
    checkpoint("FILTER_FREEZE", status="FROZEN", cases=list(CASES),
               engine="1424 binaries for baseline, corresponding generated 1393 sources for root-only hook",
               filter="Saturate shared trajectory point and move-row support. Require a path in each repeated-card gap using the same candidate row at every occurrence of its letter, and the current union of rows at other steps. Repeat to fixed point. Only filter root and install row/track restrictions before unchanged search.",
               use_of_answer="Unknown names. Practice tracker verifies retained moves and positions after filtering only.",
               verdict="SHRINK exactly when filtered median <= (a)/20 on each named 43-card puzzle; omit structural a; otherwise NO SHRINK.",
               pilot=dict(case="1315001", seconds=PILOT_SECONDS, continue_depth=34,
                          continue_certificate="R2 >=1007/1027 and legal exact re-encryption"),
               panel=dict(plant_seconds=PANEL_SECONDS, null_seconds=PILOT_SECONDS, null_seed=NULL_SEED,
                          selection="frozen 1419 R2 primary, C1 report only"),
               files=[pin(path) for path in sorted(SCRIPTS.glob("jp1425_*"))],
               builds=load(OUT / "BUILD.json")["decks"])


def published(revision):
    rel = str(FREEZE_PATH.relative_to(ROOT))
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "origin/main"],
                   cwd=ROOT, check=True, timeout=20)
    frozen = subprocess.check_output(["git", "show", f"{revision}:{rel}"], cwd=ROOT, timeout=20)
    assert frozen == FREEZE_PATH.read_bytes()
    bundle = load(FREEZE_PATH)
    for spec in bundle["files"]:
        verify_pin(spec)
    for record in bundle["builds"].values():
        verify_pin(record["source"])
        verify_pin(record["binary"])


def count43(revision):
    begin("STAGE1_COUNTS")
    published(revision)
    cases = {case: existing_count(case) for case in CASES if case != CONTROL}
    verdict = "SHRINK" if all(row["filtered"] <= row["a"] / 20 for row in cases.values()) else "NO SHRINK"
    checkpoint("STAGE1", verdict=verdict, freeze_commit=revision, cases=cases,
               control=pin(OUT / "CONTROL_COUNTS.json"))


def pilot():
    begin("STAGE2")
    verdict = load(OUT / "STAGE1.json")["verdict"]
    if verdict == "NO SHRINK":
        checkpoint("STAGE2", status="SKIPPED_BY_RULE", verdict=verdict)
        return
    run = run_case("pilot43", "1315001", PILOT_SECONDS, "joint43")
    assert run["graded"], "Pilot did not produce a completed native checkpoint"
    continues = run["selected"]["R2"]["passes"] or run["planted"]["expanded_depth"] >= 34
    checkpoint("PILOT", continue_panel=continues, run=pin(OUT / "RUN_pilot43.json"))
    if not continues:
        checkpoint("STAGE2", status="PILOT_BELOW_BAR", verdict=verdict)


def panel(which):
    assert load(OUT / "PILOT.json")["continue_panel"]
    begin(f"PANEL_{which.upper()}")
    if which == "null":
        run_case("panel_null", f"null_{NULL_SEED}", PILOT_SECONDS, "joint43",
                 null_packet=synthetic_null(load(case_path("1315001"))))
    else:
        case = {"en": "1315001", "fi": "1315004"}[which]
        run_case(f"panel_{which}", case, PANEL_SECONDS, "joint43")
    names = ("panel_en", "panel_fi", "panel_null")
    if all((OUT / f"RUN_{name}.json").exists() for name in names):
        checkpoint("STAGE2", status="PANEL_COMPLETE", verdict="SHRINK",
                   runs=[pin(OUT / f"RUN_{name}.json") for name in names])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("build", "toy", "control_counts", "control",
                                          "freeze", "count43", "pilot", "panel"))
    parser.add_argument("arg", nargs="?")
    args = parser.parse_args()
    command = globals()[args.stage]
    command() if args.arg is None else command(args.arg)
