"""Run and grade the bounded step 2076 Separator practice experiment."""

import argparse
from pathlib import Path
import resource
import shutil
import subprocess

from br2061_grade import grade as basin_grade
from dr2012_model import CELLS, LENGTHS, N, SPACE, legal, make_key, replay, split, trace
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from md2062_model import Native, literal
from pr2058_frames import word_legal
from sd2065_descent import load_scorer
from sd2065_probe import wire
from sz1996_practice import digest
import sr2070_loop as old

OUT = ROOT / "results/restartrepair_2076_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
HISTORY = ROOT / "results/scoutrepair_2070_20261129"
PILOT = tuple(f"{age}-{tag}-e8" for age in ("archived", "fresh")
              for tag in ("en1", "en2", "fi1", "fi2"))
START = read(OUT / "START.json")
END = START["uptime_s"] + START["hard_awake_s"] - 180
CAP = 600


def checkpoint(label, **row):
    receipt = dict(utc=utc(), awake_s=round(awake() - START["uptime_s"], 3), **row)
    write(OUT / f"{label}.json", receipt)
    print(label, receipt["awake_s"], row.get("status", ""), flush=True)
    return receipt


def begin(label):
    if awake() >= END:
        raise TimeoutError("Measured research limit reached with three minutes reserved for closeout")
    return checkpoint(f"{label}_START", status="RUNNING", free_bytes=free_disk(),
                      research_deadline_awake=END)


def load(item):
    return read(ROOT / verify(item)["path"])


def pilot_pins():
    return read(HISTORY / "STAGE1_INPUTS.json")["jobs"]


def configure_builds():
    old.BUILD = BUILD
    names = ("SCOUT", "CO", "REPAIR", "SCORE", "READER")
    for name, binary in zip(names, ("sd2065-scout", "co2012-v1", "br2061-v1",
                                    "em2064-v1.dylib", "em2064-reader"), strict=True):
        setattr(old, name, BUILD / binary)
    old.MODELS = [BUILD / f"{lang}.lm" for lang in ("en", "fi")]


def prepare_builds():
    """Reuse verified 2070 binaries and rebuild into step-local storage on mismatch."""
    BUILD.mkdir(exist_ok=True)
    builds = read(HISTORY / "BUILDS.json")["builds"]
    local, basin = builds["local"], builds["basin"]
    short = read(HISTORY / "STAGE0.json")["builds"]
    sources = {Path(item["path"]).name: item for item in (
        local["derived_source"], short["source"], basin["generated_source"], *basin["sources"],
    )}
    for name, item in sources.items():
        if Path(item["path"]).parent.name == "build":
            shutil.copyfile(ROOT / verify(item)["path"], BUILD / name)
    commands = dict(zip(("em2064-v1.dylib", "em2064-reader", "co2012-v1", "sd2065-scout"),
                        local["commands"], strict=True))
    commands["sr2070-scout"] = short["command"]
    commands["br2061-v1"] = basin["command"]
    rows = {}
    original_build = str(HISTORY / "generated/build")
    for item in (local["original_scorer"], local["original_reader"], local["original_co"],
                 local["scout"], short["binary"], basin["binary"], *local["models"]):
        name = Path(item["path"]).name
        dest = BUILD / name
        try:
            path = ROOT / verify(item)["path"]
        except (OSError, ValueError):
            if name not in commands:
                raise
            command = [arg.replace(original_build, str(BUILD)) for arg in commands[name]]
            subprocess.run(command, check=True, timeout=min(120, END - awake()))
            rows[name] = dict(method="rebuilt", historical=item, result=verify(item, dest))
        else:
            shutil.copy2(path, dest)
            rows[name] = dict(method="reused", historical=item, result=verify(item, dest))
    configure_builds()
    return rows


def exact_grade(packet, state, named, case):
    """Independently check a legal selected pair and any named equivalent output."""
    if state is not None:
        deck, move, score = (state[k] for k in ("deck", "move", "score"))
        s, bank, paths = literal(packet["glyphs"], deck, move, packet["space"])
        assert s == score
        if not score:
            key = make_key(deck, 1, bank, move)
            tokens = [[bank.index(site) for site in body] for body in paths]
            assert legal(key) and word_legal(tokens)
            assert replay(key, tokens, packet["glyphs"]) == LENGTHS
    correct = None
    residuals = None
    if named is not None:
        assert state["score"] == 0
        key, plain = named["key"], named["plain"]
        assert legal(key) and key["physical"] == deck and key["row"] == move
        assert key["sites"][SPACE] == packet["space"]
        assert trace(key, packet["glyphs"]) == plain
        assert replay(key, plain, packet["glyphs"]) == LENGTHS
        if "plain" in case:
            assert replay(case["key"], case["plain"], packet["glyphs"]) == LENGTHS
            residuals = [[b, i, a, t]
                         for b, (got, want) in enumerate(zip(plain, case["plain"], strict=True))
                         for i, (a, t) in enumerate(zip(got, want, strict=True)) if a != t]
            correct = CELLS - len(residuals)
    return dict(legal_replay=state is not None and state["score"] == 0, named=named is not None,
                correct_chars=correct, exact_text=correct == CELLS, certified_residuals=residuals,
                read=correct is not None and correct * 100 >= CELLS * 98)


def wrong(deck, truth):
    return sum(a != b for a, b in zip(deck, truth, strict=True))


def stage0():
    begin("STAGE0")
    rows = prepare_builds()
    entry = pilot_pins()["archived-en1-e8"]
    packet, answer = load(entry["solver"]), load(entry["evaluator"])["case"]
    key = answer["key"]
    state = dict(deck=key["physical"], move=key["row"], score=0)
    with Native(load_scorer(old.SCORE), packet["glyphs"], N, packet["space"]) as native:
        assert native.score(state["deck"], state["move"]) == 0
    directory = WORK / "known"
    directory.mkdir(exist_ok=True)
    source, output = directory / "roundtrip.in", directory / "roundtrip.out"
    glyphs = packet["glyphs"]
    source.write_text(wire([
        [-1, 1, packet["naming_seed"], 20, END], state["deck"],
        *([len(row), *row] for row in glyphs), key["sites"], state["move"],
    ]))
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    with source.open() as stdin, output.open("w") as stdout:
        subprocess.run([str(old.CO), *map(str, old.MODELS)], stdin=stdin, stdout=stdout,
                       check=True, timeout=60)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    used = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    header, tokens = output.read_text().splitlines()
    assert header.startswith(f"decode {CELLS} ")
    plain = split(list(map(int, tokens.split())), glyphs)
    checked = exact_grade(packet, state, dict(key=key, plain=plain), answer)
    assert checked["exact_text"]
    checkpoint("STAGE0", status="PASS", builds=rows, known_sheet="archived-en1-e8",
               known={**checked, "bodies": 9, "score": 0, "cpu_s": round(used, 6),
                      "input": pin(source), "output": pin(output)})


def diagnostic_job(packet, deck, move, folder):
    with Native(load_scorer(old.SCORE), packet["glyphs"], N, packet["space"]) as native:
        state, used = yield from old.repair(native, packet, dict(deck=deck, move=move),
                                            CAP, END, folder / "repair")
    return dict(selected=state, cpu_native_s=used, final_score=state["score"])


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin("STAGE1")
    configure_builds()
    base = read(HISTORY / "STAGE1.json")["rows"]
    seal = read(HISTORY / "STAGE1_SEAL.json")["jobs"]
    inputs = pilot_pins()
    labels = [label for label in PILOT if not base[label]["read"] and base[label]["final_distance"] == 0]
    assert {label: base[label]["final_wrong_cards"] for label in labels} == {
        "archived-en1-e8": 16, "archived-en2-e8": 23, "archived-fi1-e8": 9, "fresh-en1-e8": 11,
    }
    jobs = {}
    packets = {}
    input_pins = {}
    for label in labels:
        previous = load(seal[label])["selected"]
        original = load(inputs[label]["solver"])
        for arm, deck in (("drifted", previous["deck"]), ("supplied", original["deck"])):
            job = f"{label}-{arm}"
            directory = WORK / "diagnostic" / job
            directory.mkdir(parents=True, exist_ok=True)
            path = directory / "packet.json"
            write(path, dict(original, deck=deck, supplied_move=previous["move"]))
            packets[job] = original, deck, previous["move"], label, arm
            input_pins[job] = pin(path)
            jobs[job] = diagnostic_job(original, deck, previous["move"], directory), directory / "final.json"
    checkpoint("STAGE1_INPUTS", status="SEALED_INPUTS", packets=input_pins,
               cap_per_arm_s=CAP, continuation="At least 3/4 supplied; choose drifted only if it reads more")
    outputs = old.schedule(jobs, END)
    checkpoint("STAGE1_SEAL", status="SEALED_BEFORE_GRADING",
               jobs={label: pin(job[1]) for label, job in jobs.items()})
    rows = {label: {} for label in labels}
    for job, (original, deck, move, label, arm) in packets.items():
        answer = load(inputs[label]["evaluator"])["case"]
        assert move == answer["key"]["row"]
        spec = dict(case=answer, move=move, deck=deck, site=original["space"],
                    arm="K", role=arm, errors=wrong(deck, answer["key"]["physical"]))
        out = outputs[job]
        state = out["selected"]
        rcpt, final_deck, cert = basin_grade(spec, dict(
            answer_sha256=digest(spec), returncode=0, output=state["output"], cpu_s=out["cpu_native_s"],
        ))
        assert final_deck == state["deck"]
        assert spec["errors"] == (8 if arm == "supplied" else base[label]["final_wrong_cards"])
        check = exact_grade(original, state, None if cert is None else
                            dict(key=cert["key"], plain=cert["plain"]), answer)
        assert check["read"] == rcpt["exact_read"]
        rows[label][arm] = rcpt | check | dict(S=state["score"], initial_S=state["initial_score"],
                                               cpu_total_s=out["cpu_s"])
    counts = {arm: sum(pair[arm]["read"] for pair in rows.values()) for arm in ("drifted", "supplied")}
    passes = counts["supplied"] >= 3
    chosen = ("drifted" if counts["drifted"] > counts["supplied"] else "supplied") if passes else None
    checkpoint("STAGE1", status="PASS" if passes else "FAIL", reads=counts, choice=chosen, rows=rows,
               cpu_s={arm: round(sum(pair[arm]["cpu_total_s"] for pair in rows.values()), 6)
                      for arm in counts})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1"))
    args = parser.parse_args()
    environment(WORK / "tmp")
    globals()[args.stage]()


if __name__ == "__main__":
    main()
