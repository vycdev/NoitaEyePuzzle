"""Rebuild original-crib synthetic W4 practice inputs and validate their pins."""

from collections import Counter
from pathlib import Path
from shutil import copy2
import subprocess
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/budgetw4_1829_20261126"
WORK = ROOT / "results/budgetw4_1829/generated"
ARCHIVE = ROOT / "results/selfext_1825_20261126"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
READER = "5abe84da8baecad047673c88c349cb37cb382535"
ENGLISH = ("en600-floor", "en720-floor", "en720-nonadj")
SHUFFLES = {"shuffle600-floor": ENGLISH[0], "shuffle720-nonadj": ENGLISH[2]}
FINNISH = "fi720-nonadj"
ORDER = (*ENGLISH, *SHUFFLES, FINNISH)
CAPS = (1500, 3600, 3000, 1500)
ASSETS = ("deadline.dylib", "sound-root.dylib", "sh1723_footprint.dylib", "footprint-2400")


def checkpoint(label, **fields):
    elapsed = awake() - read(OUT / "START.json")["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(10800 - elapsed, 3), **fields)
    write(OUT / f"{label}.json", row)
    return row


def begin(stage):
    path = OUT / f"STAGE{stage}_START.json"
    if not path.exists():
        start = read(OUT / "START.json")["start_awake"]
        deadline = min(start + 10800, (awake() if stage else start) + CAPS[stage])
        checkpoint(path.stem, deadline_awake=deadline, free_bytes=free_disk())
    return check_clock(read(path)["deadline_awake"])


def check_clock(deadline):
    if awake() >= deadline:
        raise TimeoutError("Step reached its awake stage deadline")
    return deadline


def source(spec):
    relative = Path(spec["path"])
    assert not relative.is_absolute() and ".." not in relative.parts
    for root in (ROOT, LANE1):
        path = root / relative
        if path.is_file():
            verify(spec, path)
            return path
    raise FileNotFoundError(str(relative))


def copy(spec, target):
    origin = source(spec)
    target.parent.mkdir(parents=True, exist_ok=True)
    copy2(origin, target)
    local = verify(spec, target)
    return dict(local, archive=spec["path"], archive_clone=origin == LANE1 / spec["path"])


def fixed_rows(packet, root):
    n = packet["n"]
    known = {x for x, _ in packet["moves"]}
    masks = root["root_domains"]
    known.update(x for x in range(packet["a"])
                 if all(mask.bit_count() == 1 for mask in masks[x*n:(x+1)*n]))
    return sorted(known)


def first_for(info, target):
    import sp1710_run

    archived = read(source(info["archived_decision"]))["selection"]
    original = read(source(archived["proposal"]))
    soft = source(archived["soft"])
    # The archived first-file hash includes the soft file's original relative path.
    with patch.object(sp1710_run, "pin", return_value=archived["soft"]):
        sp1710_run.make_first(original, soft, target)
    result = verify(info["first"], target)
    assert read(target)["guess"] == read(source(info["archived_guess"]))
    return result


def intake():
    from lw1780_layout import physical

    end = begin(0)
    previous = read(ARCHIVE / "PINS.json")
    assert previous["reader"] == READER
    frozen_path = ROOT / previous["reader_freeze"]["path"]
    verify(previous["reader_freeze"])
    assert subprocess.check_output(["git", "show", f"{READER}:{frozen_path.relative_to(ROOT)}"],
                                   cwd=ROOT, timeout=30) == frozen_path.read_bytes()
    frozen = read(frozen_path)
    code = [verify(spec) for spec in frozen["code"] + frozen["inherited_code"]]
    assets = {name: copy(previous["reader_assets"][name], WORK / "assets" / name) for name in ASSETS}
    cases, missing, receipt = {}, {}, {}
    for tag in ORDER:
        check_clock(end)
        info = previous["cases"][tag]
        parent = SHUFFLES.get(tag, tag)
        old = read(ARCHIVE / f"CASE_{tag}.json")["initial"]
        folder = WORK / "inputs" / tag
        folder.mkdir(parents=True, exist_ok=True)
        try:
            packet = copy(info["packet"], folder / "packet.json")
            assert packet["sha256"] == old["packet"]["sha256"]
            root = copy(info["root"], folder / "root.json")
            assert root["sha256"] == old["root"]["sha256"]
            first = first_for(info, folder / "first.json")
            menus_dir = WORK / "inputs" / parent / "menus"
            menus = []
            for spec in info["menus"]:
                check_clock(end)
                target = menus_dir / Path(spec["path"]).name
                menus.append(verify(spec, target) if target.exists() else copy(spec, target))
            assert len(menus) == 19
            data = read(ROOT / packet["path"])
            cuts = [sum(v is not None for v in line) for line in data["crib"]]
            assert cuts == info["cuts"] and sum(cuts) == info["supplied"]
            assert all(all(v is not None for v in line[:cut]) and all(v is None for v in line[cut:])
                       for line, cut in zip(data["crib"], cuts, strict=True))
            row = dict(packet=packet, root=root, first=first, menus=menus, supplied=sum(cuts))
            audit = dict(cuts=cuts, initial_verdict=old["verdict"], initial_cpu=old["timing"]["reader"]["cpu_seconds"])
            if tag == parent:
                answer = copy(info["answer"], folder / "answer.json")
                audit["planted_replay"] = physical(data, read(ROOT / answer["path"]), frozen_law=False)
                row["answer"] = answer
            else:
                plant = read(source(previous["cases"][parent]["packet"]))
                assert data["crib"] == plant["crib"] and data["sites"] == plant["sites"]
                assert data["ciphertext"] != plant["ciphertext"]
                for left, right, cut in zip(data["ciphertext"], plant["ciphertext"], cuts, strict=True):
                    assert left[:cut] == right[:cut] and Counter(left[cut:]) == Counter(right[cut:])
                audit["matched_shuffle"] = parent
            cases[tag], receipt[tag] = row, audit
        except (AssertionError, OSError, ValueError) as exc:
            missing[tag] = f"{type(exc).__name__}: {exc}"
    check_clock(end)
    manifest = dict(reader=READER, freeze=previous["reader_freeze"], code=code, assets=assets,
                    cases=cases, order=[tag for tag in ORDER if tag in cases])
    write(WORK / "MANIFEST.json", manifest)
    checkpoint("STAGE0", status="PASS" if sum(tag in cases for tag in ENGLISH) >= 2 else "STOP",
               manifest=pin(WORK / "MANIFEST.json"), asset_pins=assets, frozen_code_files=len(code),
               cases={tag: receipt[tag] | {"packet": row["packet"], "root": row["root"], "first": row["first"],
                                        "answer": row.get("answer"),
                                        "menu_sha256": [spec["sha256"] for spec in row["menus"]]}
                      for tag, row in cases.items()}, missing=missing,
               ledger=dict(paths=["notes/IDEAS.md", "data/research-map.json"],
                           prior_steps={"1796": "600 floor practice; shorter frozen cap",
                                        "1801": "720 non-adjacent English capped at 2,400 CPU s",
                                        "1819": "1,500 CPU s and altered release scopes",
                                        "1825": "360 CPU s initial budget; separate extension arms"},
                           same_case_at_3600_cpu_s_found=False))
    print("Stage 0 rebuilt", list(cases), "missing", missing, flush=True)


if __name__ == "__main__":
    environment(WORK / "tmp")
    intake()
