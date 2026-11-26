"""Run step 1836's synthetic deck controls, one worker at a time."""
import json
import os
import re
import subprocess
import sys
from glob import glob
from pathlib import Path
from shutil import copy2
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

REPLAY_MODE = os.environ.get("ET1836_REPLAY") == "1"
WORK = ROOT / "generated" / ("errtol_1836_replay" if REPLAY_MODE else "errtol_1836")
OUT = WORK / "receipts" if REPLAY_MODE else ROOT / "results/errtol_1836_20261126"
PRIOR = ROOT / "results/freesite7_1817_20261126"
FRESH = ROOT / "results/freesite8_1822_20261126"
REPLAY = ROOT / "results/freesite9_1830_20261126"
ASSET_SOURCE = ROOT / "generated/freesite7_1817"
FRESH_WORK = ROOT / "generated/freesite8_1822"
REVISION = "c97c7f58c"
PACKET_REVISION = "99fa0cab5"
ORDER = ("fresh-en0", "fresh-fi0", "fresh-en1", "fresh-fi1")
SUPPLIES = (1027, 960, 900, 840)
CPU_CAP = 300
LIMIT = 12600


def checkpoint(name, **fields):
    elapsed = awake() - read(OUT / "START.json")["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(LIMIT - elapsed, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(stage, allowance):
    start = read(OUT / "START.json")["start_awake"]
    now = awake()
    previous = read(OUT / f"STAGE{stage}_START.json")
    end = previous["deadline_awake"] if previous else min(
        start + LIMIT - 180, (start if stage == 0 else now) + allowance)
    if now >= end:
        raise TimeoutError(f"Stage {stage} awake deadline reached")
    if not previous:
        checkpoint(f"STAGE{stage}_START", status="RUNNING", deadline_awake=end,
                   free_bytes=free_disk())
    return end


def tracked(path, rev):
    archived = subprocess.check_output(
        ["git", "show", f"{rev}:{path.relative_to(ROOT)}"], timeout=20, cwd=ROOT)
    assert path.read_bytes() == archived, path
    return pin(path)


def checked(spec):
    return read(ROOT / verify(spec)["path"])


def offsets(value):
    return value // 25, value // 5 % 5, value % 5


def neighbours(value):
    digits = offsets(value)
    return tuple(label for label in range(125)
                 if sum(x != y for x, y in zip(digits, offsets(label), strict=True)) == 1)


def inventory():
    directions = ("center", "up", "right", "down", "left")
    convention = ROOT / "scripts/corpus.py"
    assert json.dumps(list(directions)) in convention.read_text()
    assert "25 * digits[0] + 5 * digits[1] + digits[2]" in convention.read_text()
    rows = []
    for value in range(83):
        near = neighbours(value)
        inside = [label for label in near if label < 83]
        outside = [label for label in near if label >= 83]
        assert len(inside) + len(outside) == 12
        rows.append(dict(label=value, digits=list(offsets(value)),
                         undetectable=len(inside), detectable=len(outside)))
    return dict(direction_map={name: value for value, name in enumerate(directions)},
                rule="Change exactly one digit in 25*d0+5*d1+d2 to one of its four other values",
                source=pin(convention), labels=rows,
                total_inside=sum(row["undetectable"] for row in rows),
                total_outside=sum(row["detectable"] for row in rows),
                terminal="Append one label in 83..124 after the last real body glyph")


def ledger():
    files = [ROOT / path for path in ("notes/IDEAS.md", "data/research-map.json")]
    for pattern in ("notes/*TOLERANT*", "notes/*ERASURE*"):
        files.extend(Path(path) for path in sorted(glob(str(ROOT / pattern))))
    pattern = re.compile(
        r"misread|mistranscri|wrong glyph|corrupt.{0,25}glyph|glyph.{0,25}corrupt|"
        r"eras.{0,20}glyph|glyph.{0,20}eras|one.direction neigh", re.I)
    rows = []
    for path in files:
        matches = [i for i, line in enumerate(path.read_text().splitlines(), 1) if pattern.search(line)]
        rows.append(pin(path) | {"matching_lines": matches})
    return dict(pattern=pattern.pattern, files=rows, finding="No exact repeat found",
                prior_art="November 4 conflict sets charge incorrect crib letters. "
                          "Observable erasure work addresses equality observations and digests.")


def precheck(end):
    from fs1795_reader import certify
    from fs1822_fresh import reveal
    from fs1822_panel import truncate

    freeze_path = PRIOR / "PANEL_FREEZE.json"
    freeze = read(freeze_path)
    pins = [tracked(freeze_path, REVISION)]
    for spec in [*freeze["dependencies"], *freeze["code"]]:
        verify(spec)
        pins.append(tracked(ROOT / spec["path"], REVISION))
    generated_rule = FRESH_WORK / "frozen/RULE.json"
    rule_copy = verify(freeze["rule"], generated_rule)
    for spec in freeze["native_assets"]:
        original = ROOT / verify(spec)["path"]
        dest = WORK / original.relative_to(ASSET_SOURCE)
        dest.parent.mkdir(parents=True, exist_ok=True)
        copy2(original, dest)
        pins.append(verify(spec, dest))
    pins.append(tracked(FRESH / "FRESH_INPUTS.json", PACKET_REVISION))
    intake = read(FRESH / "FRESH_INPUTS.json")
    replay = read(REPLAY / "STAGE1.json")
    pins.append(pin(REPLAY / "STAGE1.json"))
    decks = {}
    for tag in ORDER:
        packet_spec = intake["packets"][tag]
        answer_spec = intake["answers"][tag]
        archived = checked(packet_spec)
        # These four synthetic answers were graded and opened in 1822.
        # The archived revealer checks bytes and restores mode 000 in a finally block.
        answer = reveal(answer_spec)
        full, key = answer["packet"], answer["key"]
        blind = {name: value for name, value in full.items() if name != "sites"}
        assert full["sites"] == key["sites"] and truncate(blind) == archived
        assert all(type(x) is int for row in blind["crib"] for x in row)
        roundtrip = certify(blind, key)
        assert roundtrip == dict(messages=9, letters=1027, forward=True, reverse=True)
        clean_path = WORK / "decks" / f"{tag}.json"
        write(clean_path, blind)
        replay_input = replay["cases"].get(tag, {}).get("input")
        if replay_input:
            assert checked(replay_input)["packet"] == archived
        decks[tag] = dict(packet=packet_spec, answer=answer_spec, roundtrip=roundtrip,
                          clean_packet=pin(clean_path), step1830_input=replay_input,
                          restored_answer_mode="000")
    mapping = inventory()
    write(OUT / "GLYPH_NEIGHBOURS.json", mapping)
    assert awake() < end
    return checkpoint("STAGE0", status="PASS", reader=REVISION, pins=pins,
                      rule=freeze["rule"], generated_rule_copy=rule_copy,
                      requested_rule_alias_present=(ASSET_SOURCE / "RULE.json").exists(),
                      decks=decks, ledger=ledger(), regenerated=[], eye_accesses=0)


def prepare_workspace(end):
    import fs1808_run
    import fs1817_panels

    with patch.multiple(fs1808_run, WORK=WORK, OUT=OUT, PRIOR_WORK=WORK):
        h, fit, _ = fs1808_run.configure(end)
    h.adapter.WORKER = ROOT / "scripts/et1836_worker.py"
    return h, fit, fs1817_panels


def mask(packet, supply, base_cuts):
    remaining = [len(line) - cut for line, cut in zip(packet["crib"], base_cuts, strict=True)]
    extra, total = supply - sum(base_cuts), sum(remaining)
    fractions = [divmod(extra * room, total) for room in remaining]
    additions = [whole for whole, _ in fractions]
    for index in sorted(range(len(remaining)), key=lambda i: (-fractions[i][1], i))[:extra - sum(additions)]:
        additions[index] += 1
    cuts = [base + inc for base, inc in zip(base_cuts, additions, strict=True)]
    assert sum(cuts) == supply
    return packet | {"crib": [line[:cut] + [None] * (len(line) - cut)
                              for line, cut in zip(packet["crib"], cuts, strict=True)]}, cuts


def baseline(end):
    from fs1795_reader import certify
    from fs1815_run import checked_timing

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    h, fit, panels = prepare_workspace(end)
    freeze = read(PRIOR / "PANEL_FREEZE.json")
    rule = checked(freeze["rule"])
    cases = {}
    working = None
    for supply in SUPPLIES:
        rows = cases[str(supply)] = {}
        for tag in ORDER:
            h.require_time()
            label = f"et1836-clean-{supply}-{tag}"
            packet = read(WORK / "decks" / f"{tag}.json")
            supplied, cuts = mask(packet, supply, freeze["model"]["cuts"])
            print(f"{label} prepare", flush=True)
            with patch.object(panels, "WORK", WORK):
                data, prep = panels.prepare(h, fit, freeze, label, supplied, rule)
            h.require_time()
            source = WORK / "inputs" / f"{label}.json"
            output = WORK / "workers" / f"{label}.json"
            write(source, data | {"rule": rule})
            print(f"{label} reader", flush=True)
            timing = checked_timing(h.simple_worker(
                label, "letter-conflicts", CPU_CAP, source, output, end, CPU_CAP - 4))
            trace = read(output) or {}
            status = trace.get("status") if timing["status"] == "FINISHED" else timing["status"]
            grade = None
            if status == "LEGAL_KEY":
                proof = certify(supplied, trace["key"])
                assert all(site in menu for site, menu in zip(trace["key"]["sites"], data["menus"], strict=True))
                correct = sum(x == y for a, b in zip(packet["crib"], trace["key"]["plaintext"], strict=True)
                              for x, y in zip(a, b, strict=True))
                grade = proof | dict(correct=correct, exact_text=correct == 1027)
            rows[tag] = dict(status=status, cpu_seconds=timing["cpu_seconds"],
                             exact=bool(grade and grade["exact_text"]), grade=grade,
                             timing=timing, input=pin(source), output=pin(output) if trace else None,
                             cuts=cuts, preparation=prep)
            checkpoint("STAGE1", status="RUNNING", working_supply=working, cases=cases)
        if not all(row["exact"] for row in rows.values()):
            break
        working = supply
        checkpoint("STAGE1", status="RUNNING", working_supply=working, cases=cases)
    return checkpoint("STAGE1", status="BASELINE_STOP" if working is None else "PASS",
                      working_supply=working, cases=cases)


def main(stage):
    environment(WORK / "tmp")
    (WORK / "decks").mkdir(exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    if stage == "init":
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / "START.json"
        if path.exists():
            raise FileExistsError(path)
        write(path, dict(start_utc=utc(), start_awake=awake(), clock="CLOCK_UPTIME_RAW",
                         hard_awake_seconds=LIMIT, worker_limit=1))
    elif stage == "0":
        precheck(begin(0, 1500))
    elif stage == "1":
        try:
            baseline(begin(1, 2400))
        except TimeoutError as error:
            saved = read(OUT / "STAGE1.json") or {}
            checkpoint("STAGE1", status="AWAKE_LIMIT", reason=str(error),
                       cases=saved.get("cases", {}), working_supply=saved.get("working_supply"))
    else:
        raise ValueError(stage)


if __name__ == "__main__":
    main(*sys.argv[1:])
