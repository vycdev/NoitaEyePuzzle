"""Freeze and run the local-menu Noita puzzle experiment."""
import argparse
from hashlib import sha256
import json
from math import log2
import subprocess

from fm1863_census import BANK, MENUS, MINIMUM_LENGTH, cpu
from fm1863_pins import FRAME, LENGTHS, ROOT, OUT, WORK, age, pin, record
from fm1863_practice import (
    CONTROL_LAWS, DRAW_CAP, LANGUAGES, MIN_HITS, PER_CELL, SEED_LABEL, SOUND_PER_LANGUAGE,
    load_framing, power, presets, soundness,
)
from fm1863_windows import NAMES, cores_from, leave_one_out, measure
from cz1759_model import prefix_lengths
from ft1578_runtime import environment

FREEZE = OUT / "FREEZE.json"
BASELINE = ROOT / "results/forbid_1804_20261126/FREEZE.json"
SCRIPTS = (
    "fm1863_census.py", "fm1863_exact.cpp", "fm1863_front.hpp", "fm1863_brute.cpp",
    "fm1863_pins.py", "fm1863_practice.py", "fm1863_run.py", "fm1863_shapes.py",
    "fm1863_sources.py", "fm1863_tiny.py", "fm1863_windows.py",
)
DEPENDENCIES = (
    "cr1413_common.py", "cz1759_model.py", "cz1759_packets.py", "cz1759_sources.py",
    "cz1760_packets.py", "eg1279_generator.py", "el1774_model.py", "fm1577_common.py",
    "ft1578_runtime.py", "jp1746_model.py", "ls1748_data.py", "nj1775_model.py",
    "nj1775_run.py",
)


def read(path):
    return json.loads(path.read_bytes())


def git(*args):
    return subprocess.check_output(
        ["git", "-c", "gc.auto=0", "-c", "maintenance.auto=false", "-c", "pack.threads=1",
         "-c", "fetch.parallel=1", *args], cwd=ROOT, timeout=75
    )


def pushed(*paths):
    git("fetch", "--no-tags", "origin", "main")
    for path in paths:
        archived = git("show", f"origin/main:{path.relative_to(ROOT)}")
        assert archived == path.read_bytes(), path
    return git("rev-parse", "origin/main").decode().strip()


def scope_pins():
    files = [ROOT / "scripts" / name for name in (*SCRIPTS, *DEPENDENCIES)]
    files.extend([ROOT / FRAME, BASELINE, OUT / "SOURCES.json", OUT / "STAGE0.json",
                  OUT / "START.json", OUT / "CENSUS.json", OUT / "FRONT.json", OUT / "TINY.json"])
    return [pin(path) for path in files]


def frozen():
    freeze = read(FREEZE)
    for prior in freeze["pins"]:
        assert pin(ROOT / prior["path"]) == prior, prior["path"]
    return freeze


def active_core_proof():
    """Independently exhaust the two updates in a 010 on the 83-cycle."""
    menu = MENUS["R5"]
    deck = list(range(83))
    branches = 0
    for a in range(len(menu.shapes)):
        after_one = menu.physical(deck, 0, a)
        for second in range(83):
            if second in (1, 82) or after_one[second] == deck[0]:
                continue
            for b in range(len(menu.shapes)):
                after_two = menu.physical(after_one, second, b)
                third = after_two.index(deck[0])
                used = {0, second, third}
                assert any((r + 1) % 83 in used for r in used), (a, second, b, third)
                branches += 1
    return branches


def freeze():
    age()
    original = read(OUT / "CENSUS.json")["menus"]
    improved = read(OUT / "FRONT.json")["menus"]
    tiny = read(OUT / "TINY.json")
    assert tiny["status"] == "PASS" and tiny["disagreements"] == 0
    menus = {}
    for name, menu in MENUS.items():
        current = original[name]
        if name in improved:
            repeat = improved[name]
            for width, row in current["entries"].items():
                if width in repeat["entries"]:
                    assert all(row[k] == repeat["entries"][width][k]
                               for k in ("allowed", "forbidden", "minimal"))
            if repeat["complete_through"] >= current["complete_through"]:
                current = repeat
        length = current["complete_through"]
        status = "FROZEN" if length >= MINIMUM_LENGTH else "TIMING_DROP"
        menus[name] = dict(anchor=menu.anchor, shapes=menu.shapes, length=length,
                           status=status, table=current["entries"])
    assert menus["R5"]["table"]["3"]["minimal"] == ["010"]
    record(
        "FREEZE", status="BEFORE_FULL_SIZE_PRACTICE", pins=scope_pins(), menus=menus,
        cards=83, bank=BANK, opening_counts="Window positions stay inside bodies. "
        "Primary counts omit a window when it is wholly inside an earlier body's matching prefix. "
        "Also report every raw window.",
        action="Emit the current reader card, advance left by one, then apply one menu shape. "
        "Read-anchored offsets use the emitted card's post-advance site. Front offsets use site 0. "
        "Offsets wrap. Shape choices may vary freely between reads in the census. "
        "True-menu practice assigns one shape per letter and holds it across all nine bodies.",
        eye=dict(**read(BASELINE)["eye"], notes="One read on powered menus only. "
                 "The anticipated 010 motif was previously reported for fixed base moves. "
                 "This checks a strict menu superset under the same bank, without key fitting."),
        power=dict(languages=LANGUAGES, comparator_laws=CONTROL_LAWS, min_rejections=MIN_HITS,
                   cases_per_control_cell=PER_CELL, true_per_language=PER_CELL,
                   stage1_sound_per_language=SOUND_PER_LANGUAGE, draw_cap=DRAW_CAP,
                   seed_prefix=SEED_LABEL, true_conditioning="None",
                   control_conditioning="First naturally zero-double draw for each law. "
                   "Same text, cycle bank and reset in both control laws and every matched true menu.",
                   rejection="One or more forbidden windows"),
        tiny_decisions=tiny["decisions"], independent_010_branches=active_core_proof(), raw_eye_reads=0,
    )


def evaluate():
    age()
    revision = pushed(FREEZE)
    protocol = frozen()
    if not (OUT / "SOUND.json").is_file():
        soundness(protocol)
    checked = read(OUT / "SOUND.json")
    assert checked["status"] == "PASS"
    assert all(len(rows) == 2 * SOUND_PER_LANGUAGE for rows in checked["by_menu"].values())
    record("STAGE1", status="PASS", tiny_decisions=protocol["tiny_decisions"],
           sound_roundtrips=checked["roundtrips"], sound_windows=checked["raw_windows"],
           sound_violations=checked["wrong_windows"], freeze_revision=revision, raw_eye_reads=0)
    power(protocol, revision)


def eye_once():
    age()
    revision = pushed(FREEZE, OUT / "SOUND.json", OUT / "STAGE2.json")
    protocol = frozen()
    grade = read(OUT / "STAGE2.json")
    assert grade["status"] == "COMPLETE"
    powered = grade["powered"]
    record("STAGE3_START", grade_revision=revision, eligible=powered, raw_eye_reads=0)
    if not powered:
        record("STAGE3", status="SKIP_NO_POWER", raw_eye_reads=0, rows={})
        return
    marker = WORK / "fm1863_eye_read_started"
    with marker.open("x") as guard:
        guard.write(f"{revision}\n")
    data = (ROOT / protocol["eye"]["source"]).read_bytes()
    assert sha256(data).hexdigest() == protocol["eye"]["sha256"]
    messages = json.loads(data)["messages"]
    bodies = [messages[name]["values"][1:] for name in NAMES]
    assert sum(map(len, bodies)) == 1027 and list(map(len, bodies)) == LENGTHS
    assert all(0 <= g < 83 for body in bodies for g in body)
    assert prefix_lengths(bodies) == list(map(tuple, load_framing()["opening_pairs"]))
    rows = {}
    for name in powered:
        age()
        arm = presets(protocol)[name]
        checks = measure(bodies, arm["length"], cores_from(arm["table"]), certificates=True)
        admitted = checks["violating_windows"] == 0
        result = dict(length=arm["length"], verdict="ADMITTED" if admitted else "REJECTED", **checks)
        if admitted:
            result["leave_one_out"] = leave_one_out(bodies, arm["length"])
            result["raw_shape_bits_per_letter"] = log2(len(arm["shapes"]))
        rows[name] = result
        print(name, result["verdict"], checks["violating_windows"], flush=True)
    record("STAGE3", status="COMPLETE", rows=rows, raw_eye_reads=1, bodies=LENGTHS,
           body_glyphs=1027, key_fit=False, readable=False, cpu_seconds=cpu())


def disposition():
    age()
    record("STAGE4_START", raw_eye_reads=0)
    result = read(OUT / "STAGE3.json")
    admitted = [name for name, row in result["rows"].items() if row["verdict"] == "ADMITTED"]
    record("STAGE4", status="SOLVER_ENCODING_NOTE" if admitted else "SKIP_NO_ADMITTED_POWERED_MENU",
           admitted=admitted, raw_eye_reads=0, solver_built=False, gate_credit=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "practice", "eye", "disposition"))
    stage = parser.parse_args().stage
    environment(WORK / "tmp")
    {"freeze": freeze, "practice": evaluate, "eye": eye_once, "disposition": disposition}[stage]()


if __name__ == "__main__":
    main()
