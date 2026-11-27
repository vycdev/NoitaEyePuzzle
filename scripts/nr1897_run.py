"""Calibrate a four-row Noita screen and gate one letter-free reading."""

import argparse
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
import json
from pathlib import Path
import resource
import shutil
import subprocess
import time
from unittest.mock import patch

import es1884_rebuild
from cc1886_run import FIRST, LAST
from ce1888_practice import make_key, project, split_found
from ce1888_score import charts_for, release_cells, trimmed_windows
from es1884_load import LENGTHS, ROOT, digest, pin, read
from es1884_practice import merged, source_books
from fs1883_geometry import forks
from fs1883_sources import ALPHABET, make_pair, rng
from nr1897_score import (BAND, CUTOFF, EYE_DRAWS, FAMILIES, brute_score, checked_encode,
                          relabel, score, shared_key, toy_checks)

OUT = ROOT / "results/narrowrule_1897_20261127"
WORK = OUT / "generated"
PARENT = ROOT / "results/chartcheck_1886_20261127"
GLYPHS = ROOT / "data/derived/trigrams.csv"
SEED = "nr1897/v1"
PANEL_SIZE = 10
KEY_ATTEMPTS = 96
SOURCE_ATTEMPTS = 6
LANGUAGES = ("English", "Finnish")
CELLS = (*FAMILIES, "row-relabel")
START = read(OUT / "nr1897_START.json")
LOG = OUT / "nr1897_CLOCK.jsonl"
PREVIOUS_CPU = sum(x.get("command_cpu_seconds", 0) for x in map(json.loads, LOG.read_text().splitlines()))


def cpu():
    usage = (resource.getrusage(kind) for kind in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))
    return sum(u.ru_utime + u.ru_stime for u in usage)


def clock():
    anchor_gap = (datetime.fromisoformat(START["anchor_utc"]) - datetime.fromisoformat(START["utc"]))
    return dict(utc=datetime.now(timezone.utc).isoformat(),
                awake_seconds=round(anchor_gap.total_seconds() + time.clock_gettime(time.CLOCK_UPTIME_RAW)
                                    - START["anchor_uptime"], 3),
                cpu_seconds=round(PREVIOUS_CPU + cpu(), 5),
                free_bytes=shutil.disk_usage(ROOT).free)


def check():
    stamp = clock()
    if stamp["awake_seconds"] >= START["awake_cap_seconds"]:
        raise TimeoutError("Three-hour awake cap reached")
    if stamp["cpu_seconds"] >= START["cpu_cap_seconds"]:
        raise TimeoutError("3,000 CPU-second cap reached")
    if stamp["free_bytes"] < START["minimum_launch_free_bytes"]:
        raise RuntimeError("Free disk fell below 6 GiB")
    return stamp


def checkpoint(event, complete=False, **details):
    row = dict(event=event, **check(), **details)
    if complete:
        row["command_cpu_seconds"] = round(cpu(), 5)
    with LOG.open("a") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(row, sort_keys=True), flush=True)
    return row


def write(name, obj):
    destination = OUT / f"nr1897_{name}.json"
    temporary = WORK / f"nr1897_{name}.json.tmp"
    temporary.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(destination)


def geometry():
    choice = read(OUT / "nr1897_CHOICE.json")["provenance"]
    for kind in ("bundle", "recipe"):
        assert pin(choice[kind]["path"]) == choice[kind]
    b = read(PARENT / "EYE_SUPPLY_R.json")
    recipe = read(PARENT / "RECIPE_R.json")
    assert recipe["repaired_bundle"] == choice["bundle"]
    assert tuple(b["header"]["lengths"]) == LENGTHS
    pairs = list(map(tuple, b["header"]["opening_pairs"]))
    windows = trimmed_windows(b)
    assert len(pairs) == 36 and len(windows) == 18
    return pairs, b["windows"], windows, release_cells(b)


def key_for(family, label):
    if family == "shared-W4":
        key, assignment, proposals = shared_key(label, len(ALPHABET))
        return key, sorted(Counter(assignment).values()), proposals
    key = make_key(family, label)
    return key, [1] * len(ALPHABET), 1


def stage1():
    check()
    rows_checked = []
    for family in FAMILIES:
        check()
        label = f"{SEED}/stage1/{family}"
        key, sizes, attempts = key_for(family, label)
        generator = rng(f"{label}/letters")
        plain = [generator.choices(range(len(ALPHABET)), k=n) for n in (98, 102, 117)]
        rows = checked_encode(plain, key, family)
        pairs = forks(rows)
        null, moved = relabel(rows, pairs, generator)
        assert score(null, pairs) == brute_score(null, pairs, (), set())
        rows_checked.append(dict(family=family, messages=len(rows), glyphs=sum(map(len, rows)),
                                 row_class_sizes=sizes, key_proposals=attempts,
                                 matched_relabel_moved_labels=moved, ciphertext_sha256=digest(rows)))
    toys = toy_checks()
    write("STAGE1", dict(roundtrip=rows_checked, **toys, eye_reads=0))
    checkpoint("stage1_complete", complete=True, roundtrip_messages=12,
               exhaustive_toy_pairs=sum(toys["exhaustive_pairs_by_cards"].values()))


def select_key(family, label, plain, pairs, windows, released, native):
    counts = Counter()
    for k in range(KEY_ATTEMPTS):
        check()
        key, sizes, proposals = key_for(family, f"{label}/{family}/key/{k}")
        counts["key_draws"] += 1
        counts["move_proposals"] += proposals
        if len({tuple(row) for row in key[1]}) != len(sizes):
            counts["row_collision"] += 1
            continue
        rows = checked_encode(plain, key, family)
        assert forks(rows) == pairs
        if charts_for(rows, windows, released) is None:
            counts["nonbijective_trim"] += 1
            continue
        if not split_found(native, rows):
            counts["missing_blind_split"] += 1
            continue
        return rows, dict(counts), sizes, k
    return None, dict(counts), None, None


def stage2():
    checkpoint("stage2_start", cutoff=CUTOFF, panel_size=PANEL_SIZE)
    pairs, raw, windows, released = geometry()
    with patch.object(es1884_rebuild, "WORK", WORK):
        native = es1884_rebuild.Detectors()
    panel, discarded = [], []
    for book, audit, _ in source_books(pairs):
        lang = audit["language"]
        for i in range(PANEL_SIZE):
            for attempt in range(SOURCE_ATTEMPTS):
                check()
                label = f"{SEED}/power/{lang}/{i}/source/{attempt}"
                draws, used = make_pair(book, label, pairs)
                passage = book.draw(rng(f"{label}/split-passage"), LAST - FIRST, used)
                book = replace(book, forbidden=tuple(merged([*book.forbidden, *used])))
                form = ("FORM", "QUOTE")[i % 2]
                text, _, edits, changed = project(draws[form][0], passage, label, raw)
                assert forks(text) == pairs and tuple(map(len, text)) == LENGTHS
                plain = [[ALPHABET.index(x) for x in row] for row in text]
                arms = {}
                for family in FAMILIES:
                    rows, counts, sizes, key_index = select_key(family, label, plain, pairs, windows,
                                                               released, native)
                    if rows is None:
                        discarded.append(dict(seed=label, arm=family, exhausted_counts=counts,
                                              earlier_selected={k: v["counts"] for k, v in arms.items()}))
                        break
                    value, eligible = score(rows, pairs, windows, released)
                    assert (value, eligible) == brute_score(rows, pairs, windows, released)
                    arms[family] = dict(score=value, eligible_pair_clocks=eligible, flag=value >= CUTOFF,
                                        counts=counts, row_class_sizes=sizes, key_index=key_index,
                                        glyph_sha256=digest(rows))
                    if family == "shared-W4":
                        null, moved = relabel(rows, pairs, rng(f"{label}/row-relabel"))
                        null_score, null_n = score(null, pairs, windows, released)
                        assert (null_score, null_n) == brute_score(null, pairs, windows, released)
                        assert null_n == eligible
                        arms["row-relabel"] = dict(score=null_score, eligible_pair_clocks=null_n,
                                                   flag=null_score >= CUTOFF, moved_labels=moved,
                                                   glyph_sha256=digest(null))
                else:
                    panel.append(dict(language=lang, index=i, seed=label, edition=audit["book"],
                                      form=form, source_ranges_sha256=digest(used), edited_clocks=edits,
                                      projection_changes=changed, arms=arms))
                    break
            else:
                write("STAGE2_PARTIAL", dict(cases=panel, discarded_sources=discarded, eye_reads=0))
                checkpoint("stage2_geometry_exhausted", complete=True, deck=i, language=lang)
                raise RuntimeError(f"Practice geometry exhausted in {lang} deck {i}")

    totals = {lang: {arm: dict(flags=sum(c["arms"][arm]["flag"] for c in panel
                                         if c["language"] == lang), decks=PANEL_SIZE)
                     for arm in CELLS} for lang in LANGUAGES}
    assert len(panel) == PANEL_SIZE * len(LANGUAGES)
    passed = all(v["shared-W4"]["flags"] >= 8
                 and all(v[arm]["flags"] <= 1 for arm in CELLS[1:]) for v in totals.values())
    write("PILOT", dict(cases=panel, totals=totals, discarded_sources=discarded,
                        cutoff=CUTOFF, band=BAND, power_pass=passed,
                        status="powered" if passed else "unpowered at Eye geometry", eye_reads=0))
    checkpoint("stage2_complete", complete=True, totals=totals, power_pass=passed)


def freeze():
    checkpoint("freeze_start")
    pilot = read(OUT / "nr1897_PILOT.json")
    if not pilot["power_pass"]:
        raise RuntimeError("Stage 3 stayed closed at the power gate")
    paths = [OUT / f"nr1897_{name}.json" for name in ("CHOICE", "STAGE1", "PILOT")]
    paths.extend(Path("scripts") / f"{module}.py" for module in
                 ("nr1897_run", "nr1897_score", "ce1888_score", "es1884_build",
                  "es1884_load", "fs1883_geometry", "es1884_rebuild", "es1884_practice",
                  "ce1888_practice", "cc1886_run", "fs1883_sources", "fm1577_common",
                  "el1774_model", "nj1775_model"))
    bundle = read(PARENT / "EYE_SUPPLY_R.json")
    prior_glyph_pin = bundle["header"]["receipts"]["glyphs"]
    assert prior_glyph_pin["path"] == str(GLYPHS.relative_to(ROOT))
    write("FREEZE", dict(inputs=[pin(p) for p in paths], glyph_pin_without_opening=prior_glyph_pin,
                         flags=pilot["totals"], cutoff=CUTOFF, band=BAND, draws=EYE_DRAWS,
                         seed=f"{SEED}/eye/relabel",
                         odds="Pilot likelihood ratios by language and comparator using (flags+0.5)/(n+1)."))
    checkpoint("freeze_complete", complete=True)


def git(*args):
    check()
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=60).strip()


def stage3():
    checkpoint("stage3_start")
    frozen = read(OUT / "nr1897_FREEZE.json")
    assert read(OUT / "nr1897_PILOT.json")["power_pass"]
    assert all(pin(p["path"]) == p for p in frozen["inputs"])
    freeze_path = str((OUT / "nr1897_FREEZE.json").relative_to(ROOT))
    commit = git("log", "-1", "--format=%H", "--", freeze_path)
    assert commit
    git("merge-base", "--is-ancestor", commit, "origin/main")
    assert git("rev-parse", f"{commit}:{freeze_path}") == git("hash-object", freeze_path)
    pairs, _, windows, released = geometry()
    from es1884_build import committed_rows

    with (WORK / "nr1897_EYE_OPENED").open("x") as lock:
        lock.write(clock()["utc"] + "\n")
    raw = GLYPHS.read_bytes()
    assert pin(GLYPHS, raw) == frozen["glyph_pin_without_opening"]
    _, rows = committed_rows(raw)
    assert forks(rows) == pairs
    value, eligible = score(rows, pairs, windows, released)
    generator = rng(frozen["seed"])
    counts = Counter()
    for _ in range(frozen["draws"]):
        check()
        null, _ = relabel(rows, pairs, generator)
        null_score, null_n = score(null, pairs, windows, released)
        assert null_n == eligible
        counts[null_score] += 1
    extreme = sum(n for s, n in counts.items() if s >= value)
    p = (1 + extreme) / (1 + frozen["draws"])
    flag = value >= frozen["cutoff"]
    ratios = {}
    for lang, rates in frozen["flags"].items():
        def rate(arm):
            row = rates[arm]
            return (row["flags"] + 0.5) / (row["decks"] + 1)

        ratios[lang] = {arm: (rate("shared-W4") / rate(arm) if flag
                             else (1 - rate("shared-W4")) / (1 - rate(arm)))
                        for arm in CELLS[1:]}
    write("EYE", dict(status="EXPLORATORY", freeze_commit=commit, eye_reads=1, score=value,
                       eligible_pair_clocks=eligible, null_histogram=dict(counts), extreme=extreme,
                       p=p, flag=flag, pilot_likelihood_ratios=ratios, keys_fitted=0))
    checkpoint("stage3_complete", complete=True, score=value, p=p, flag=flag)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage1", "stage2", "freeze", "stage3"))
    stage = parser.parse_args().stage
    {"stage1": stage1, "stage2": stage2, "freeze": freeze, "stage3": stage3}[stage]()
