"""Prepare, freeze, and run step 1877's single public Noita crib comparison."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from math import ceil
import os
from pathlib import Path
from statistics import median
import subprocess
import time

import numpy as np

from ps1877_kernel import library
from ps1877_practice import controls, oracle, plants
from ps1877_receipts import OUT, PRIOR, WORK, canonical, check, event, pin, read, stage_start, write
from ps1877_scan import (
    JOIN_STEPS, PAIR_PROJECTION_MAX, TRIM_STEPS, WITNESSES, RepeatIndex, best_key, compare, opening_support,
)
from ps1877_sources import Source, Text, cells, sources
from ts1875_sources import FOLD
from ts1875_tree import trim


CONTROL_COUNT = 100
CORE_BUDGET = 8000


def geometry():
    return read(OUT / "STAGE0.json")["geometry"]


def cache_cell(cid, cell):
    stem = WORK / f"cell_{cid:02d}"
    text = stem.with_suffix(".txt")
    table = stem.with_suffix(".npy")
    text.write_text(cell.text, encoding="utf-8")
    np.save(table, np.stack((cell.starts, cell.remaining)), allow_pickle=False)
    chunks = stem.with_suffix(".json")
    write(chunks, cell.chunks)
    return [pin(text), pin(table), pin(chunks)]


def load_cell(spec):
    text, table, chunks = (Path(item["path"]) for item in spec["cache"])
    for item in spec["cache"]:
        assert pin(item["path"]) == item, item["path"]
    starts, remaining = np.load(table, allow_pickle=False)
    return Text(text.read_text(), starts, remaining, read(chunks))


def prepare():
    check(1)
    began = time.process_time()
    corpus, heldout, assets = sources()
    prepared = []
    for item in corpus:
        for mode, content, signature in cells(item):
            cid = len(prepared)
            prepared.append(dict(id=cid, edition=item.edition, layout=item.layout, mode=mode,
                                 chunks=len(content.chunks), characters=len(content.text),
                                 starts=len(content.starts),
                                 longest=int(content.remaining.max(initial=0)),
                                 normalized_sha256=signature, cache=cache_cell(cid, content)))
    held = [dict(edition=item.edition, layout=item.layout,
                 sha256=sha256(canonical(item.chunks)).hexdigest()) for item in heldout]
    write(WORK / "heldout.json", [dict(edition=item.edition, layout=item.layout, chunks=item.chunks)
                                  for item in heldout])
    checked = oracle()
    synthetic = controls(geometry(), CONTROL_COUNT)
    write(OUT / "CONTROL_GEOMETRIES.json", synthetic)
    write(OUT / "SOURCES.json", dict(
        assets=assets, cells=prepared, heldout=held, prior_manifest=pin(PRIOR / "ts1875_sources_v2.json"),
        source_notes={
            "continuity": "Word starts within ordered normalized chunks. Passages may choose different "
                          "chunks of the same edition/layout/mode. No passage crosses a chunk boundary.",
            "poems": "Apply the pinned verse-line acceptance in physical order within each recognized "
                     "rune, song or spell. Adjacent accepted stanzas and lines can share a passage.",
            "additional": "KJV 1769 Psalms from eBible. Watts Psalms was unavailable from the attempted "
                          "Gutenberg text endpoints and is absent.",
            "game": "Committed community tablet and glyph transcriptions. The historical 28-field "
                    "current-install cache was absent; its exact wording is outside this panel.",
            "legal": "Finlex uses individual step 1875 first-subsection previews because the rest "
                     "of those sections is unavailable in the archive.",
            "protected": "Report coordinates and scores for local-use Newton transcriptions."
        }, cpu_seconds=time.process_time()-began))
    write(OUT / "PLANT_PROTOCOL.json", dict(
        sources=held, cases=8, laws=["L1249", "W4", "C0nd"],
        recipes="Two fixed draws per held-out edition. Each has nine word-start passages and "
                "five real repeat copies in the detector's fork-plus-one / passage-end class. "
                "Treat every detection in that observable class as scanner input.",
        grading="At least 7/8 per law. A hit requires that all nine planted starts, with all "
                "their detected full literal windows, occur in the pre-grade factorized catalog "
                "and that the bounded scanner witnesses at least as many full windows. "
                "Catalog membership measures recall of alternatives.",
        oracle=checked, seed_namespace="Noita/1877/v1",
        artifacts=[pin(path) for path in sorted(Path("scripts").glob("ps1877_*.py"))
                   if path.name != "ps1877_run.py"]))
    check(1)
    event("prepared public corpus and control geometries", 1, cells=len(prepared), controls=len(synthetic))


def run_plants():
    check(1)
    began = time.process_time()
    repair = OUT / "INDEX_EDGE_FIX.json"
    correction = read(repair) if repair.exists() else None
    for item in read(OUT / "PLANT_PROTOCOL.json")["artifacts"]:
        if correction and item == correction["before"]:
            item = correction["after"]
        assert pin(item["path"]) == item
    heldout = [Source(**item) for item in read(WORK / "heldout.json")]
    for item, expected in zip(heldout, read(OUT / "SOURCES.json")["heldout"], strict=True):
        assert sha256(canonical(item.chunks)).hexdigest() == expected["sha256"]
    result = plants(heldout)
    result["cpu_seconds"] = time.process_time()-began
    result["pass"] = min(result["recovered"].values()) >= 7
    write(OUT / "PLANTS.json", result)
    event("plant checkpoint", 1, recovered=result["recovered"], passed=result["pass"])


def dominance():
    """Certify which control cells are redundant in the global maximum."""
    check(1)
    began = time.process_time()
    prepared = read(OUT / "SOURCES.json")["cells"]
    by_cell = {(spec["edition"], spec["layout"], spec["mode"]): spec for spec in prepared}
    dominated, kinds = {}, {}
    for spec in prepared:
        if spec["mode"].startswith("folded_"):
            continue
        folded = by_cell.get((spec["edition"], spec["layout"], f'folded_{spec["mode"]}'))
        if folded is None:
            continue
        left, right = load_cell(spec), load_cell(folded)
        assert np.array_equal(left.starts, right.starts)
        assert np.array_equal(left.remaining, right.remaining)
        assert left.chunks == right.chunks
        assert left.text.translate(FOLD) == right.text
        dominated[str(spec["id"])] = folded["id"]
        kinds[str(spec["id"])] = "accent fold"
    for spec in prepared:
        if spec["layout"] != "address body after initial salutation":
            continue
        longer = by_cell[spec["edition"], "whole address from salutation or after dateline", spec["mode"]]
        left, right = load_cell(spec), load_cell(longer)
        assert len(left.chunks) == len(right.chunks)
        for (label, lo, hi), (other, start, end) in zip(left.chunks, right.chunks, strict=True):
            offset = end - (hi - lo)
            assert label == other and start <= offset
            assert left.text[lo:hi] == right.text[offset:end]
            li, lj = left.starts.searchsorted([lo, hi])
            ri, rj = right.starts.searchsorted([offset, end])
            assert np.array_equal(left.starts[li:lj] - lo, right.starts[ri:rj] - offset)
            assert np.array_equal(left.remaining[li:lj], right.remaining[ri:rj])
        dominated[str(spec["id"])] = longer["id"]
        kinds[str(spec["id"])] = "suffix layout"
    for key in dominated:
        while str(dominated[key]) in dominated:
            dominated[key] = dominated[str(dominated[key])]
    write(OUT / "CONTROL_DOMINANCE.json", dict(
        dominated=dominated, reason=kinds, cpu_seconds=time.process_time()-began,
        proof="Each verified one-symbol accent fold preserves offsets, boundaries and all existing "
              "literal equalities. Each salutation-stripped address is a verified word-start suffix "
              "of the longer address, with a distinct coordinate map within every address. "
              "Omitting a dominated cell leaves the global maximum invariant. "
              "The Eye pass also scores those cells for their exact-fork counts."))
    event("certified redundant control cells", 1, dominated=len(dominated))


def control_shard(shard, only=None):
    check(1)
    began = time.process_time()
    geo = geometry()
    panel = read(OUT / "CONTROL_GEOMETRIES.json")
    prepared = read(OUT / "SOURCES.json")["cells"]
    dominated = read(OUT / "CONTROL_DOMINANCE.json")["dominated"]
    owned = [spec for spec in prepared if spec["id"] % 2 == shard
             and str(spec["id"]) not in dominated and (only is None or spec["id"] in only)]
    # Start with the largest cells so their cost is visible as soon as possible.
    for spec in sorted(owned, key=lambda item: -item["characters"]):
        check(1)
        path = WORK / f'control_{spec["id"]:02d}.json'
        if path.exists():
            continue
        started = time.process_time()
        index = RepeatIndex(load_cell(spec))
        rows = []
        for i, case in enumerate(panel):
            if i % 4 == 0:
                check(1)
                if time.process_time() - began > 3200:
                    raise TimeoutError(f"Control shard {shard} exceeded 3200 CPU seconds")
            rows.append(compare(index, geo["lengths"], case["windows"]))
            if spec["characters"] >= 1000000 and (i+1) % 25 == 0:
                print(f'Cell {spec["id"]} controls {i+1}/{len(panel)}: '
                      f'{time.process_time()-started:.1f} CPU s', flush=True)
        index.view.cache_clear()
        index.relation.cache_clear()
        cpu = time.process_time() - started
        pending = path.with_name(f".{path.name}.{os.getpid()}")
        write(pending, dict(id=spec["id"], rows=rows, cpu_seconds=cpu))
        try:
            os.link(pending, path)
        except FileExistsError:
            assert read(path)["rows"] == rows
            event("verified overlapping control checkpoint", 1, cell=spec["id"], extra_cpu=cpu)
        finally:
            pending.unlink()
        print(f'{spec["id"]:2d} {spec["edition"]} {spec["mode"]}: {cpu:.2f} CPU s', flush=True)


def percentile(values, quantile):
    return sorted(values)[ceil(len(values)*quantile)-1]


def freeze():
    check(1)
    began = time.process_time()
    assert read(OUT / "PLANTS.json")["pass"]
    panel = read(OUT / "CONTROL_GEOMETRIES.json")
    sources_doc = read(OUT / "SOURCES.json")
    domination = read(OUT / "CONTROL_DOMINANCE.json")["dominated"]
    maxima = [dict(full=[0, 0], trimmed=[0, 0]) for _ in panel]
    uncredited = []
    cell_metrics = []
    cpu = 0
    for spec in sources_doc["cells"]:
        path = WORK / f'control_{spec["id"]:02d}.json'
        if not path.exists():
            if str(spec["id"]) in domination:
                cell_metrics.append(dict(id=spec["id"], dominated_by=domination[str(spec["id"])]))
                continue
            uncredited.append(spec["id"])
            continue
        result = read(path)
        cpu += result["cpu_seconds"]
        rows = result["rows"]
        assert len(rows) == len(panel)
        cell_metrics.append(dict(id=spec["id"], cpu_seconds=result["cpu_seconds"],
                                 digest=pin(path), caps=dict(Counter(s for row in rows for s in row["capped"])),
                                 complete=sum(row["complete_source"] for row in rows),
                                 max_full_upper=max(row["full"][1] for row in rows),
                                 max_trimmed_upper=max(row["trimmed"][1] for row in rows)))
        for record, row in zip(maxima, rows, strict=True):
            if row["complete_source"]:
                cell = dict(full=row["full"], trimmed=[max(row["full"][0], row["trimmed"][0]),
                                                       row["trimmed"][1]])
                for key in cell:
                    record[key] = list(map(max, zip(record[key], cell[key], strict=True)))
    assert not uncredited, uncredited
    for i, (maximal, input_row) in enumerate(zip(maxima, panel, strict=True)):
        maximal.update(index=i, kind=input_row["kind"], windows=len(input_row["windows"]))
    summaries = {}
    for family in ("pooled", "shifted", "random-text"):
        chosen = [row for row in maxima if family in ("pooled", row["kind"])]
        summaries[family] = {}
        for key in ("full", "trimmed"):
            lower, upper = zip(*(row[key] for row in chosen), strict=True)
            summaries[family][key] = dict(
                median=[median(values) for values in (lower, upper)],
                percentile99=[percentile(values, .99) for values in (lower, upper)],
                lower_hist=dict(Counter(lower)), upper_hist=dict(Counter(upper)),
                exact=sum(a == b for a, b in zip(lower, upper, strict=True)), count=len(chosen))
    write(OUT / "CONTROLS.json", dict(by_geometry=maxima, summary=summaries,
                                      cells=cell_metrics, cpu_seconds=cpu))
    cutoff = max(4, 1 + summaries["pooled"]["full"]["percentile99"][1])
    names = ("STAGE0.json", "SOURCES.json", "PLANT_PROTOCOL.json", "PLANTS.json", "CONTROL_DOMINANCE.json",
             "CONTROL_GEOMETRIES.json", "CONTROLS.json", "INDEX_EDGE_FIX.json")
    code = ("ts1875_practice.py", "ts1875_sources.py", "ts1875_tree.py", "cz1759_model.py",
            "el1774_model.py", "fm1577_common.py", "ct1761_measure.py", "ls1748_data.py")
    write(OUT / "FREEZE.json", dict(
        test="The sole Eye comparison uses step 1875's 18 full windows and step 1761's 9+9 trims. "
             "One same-source word-start passage per message, distinct source occurrences for each copy.",
        score="Primary maximum count of full 25–34 symbol copies. Also maximize trimmed-core coverage "
              "independently. Among recorded primary witnesses rank by full, trimmed, exact forks, ties. "
              "Fork and tie counts describe selected witnesses; the pair screens bound exact joint fits.",
        controls="100 lag-group right-side shifts in ±12 preserving widths and messages; 100 independent "
                 "random-text practice decks under rotating laws, with at most 18 detector windows "
                 "ranked by repeated glyphs, width, then fixed tie breaks. Use every covered source cell "
                 "in the maximum, with certified accent folds and address suffixes allowing redundant scans "
                 "to be omitted. Use the pooled finite nearest-rank 99th percentile of per-geometry maxima, "
                 "taking upper bounds where the full count is censored.",
        cutoff_full_minimum=cutoff, gate="A complete source set with a verified full-window score at "
             "least this cutoff is a crib candidate. Window positions only are released as supplied "
             "letter hypotheses with both twins. Counts cannot establish cipher plaintext.",
        maxima="Each graph component searches high-coverage subsets of windows first, checking "
               "lossless word-start joins. Record witnessed counts and unresolved upper bounds. "
               "Every full match also witnesses its trimmed core, so the full lower bound also "
               "bounds the trimmed maximum from below.",
        caps=dict(full_component_work=JOIN_STEPS, trimmed_component_work=TRIM_STEPS,
                  per_added_window_fallback=80, sampled_witnesses_per_component=WITNESSES,
                  pair_conflict_posting_limit=PAIR_PROJECTION_MAX,
                  local_fork_tie_pairs_checked_per_window=4096, cpu_seconds=CORE_BUDGET),
        receipts=[pin(OUT / name) for name in names],
        programs=[pin(path) for path in sorted(Path("scripts").glob("ps1877_*.py"))]
                 + [pin(Path("scripts") / name) for name in code],
        native_binary=pin(Path(library()._name).relative_to(Path.cwd())),
        cpu_seconds=time.process_time()-began,
        eye_source_comparisons=0))
    check(1)
    event("control checkpoint and freeze", 1, cutoff=cutoff,
          full=summaries["pooled"]["full"], trimmed=summaries["pooled"]["trimmed"])


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args],
                                   text=True, timeout=50).strip()


def write_supply(index, row, geo, spec):
    from ls1748_data import NORMAL

    chosen = row["best_full"]
    full = chosen["hits"]["full"]
    texts = [index.source.passage(i, n)
             for i, n in zip(chosen["ordinals"], geo["lengths"], strict=True)]
    literal = [[None] * n for n in geo["lengths"]]
    twins = []
    for i in full:
        a, p, b, q, w = geo["windows"][i]
        assert texts[a][p:p+w] == texts[b][q:q+w]
        for k in range(w):
            char = texts[a][p+k]
            for m, s in ((a, p+k), (b, q+k)):
                assert literal[m][s] in (None, char)
                literal[m][s] = char
        twins.append(dict(id=geo["ids"][i], left=[a, p], right=[b, q], length=w))
    assert not (OUT / "CRIB_SUPPLY.json").exists()
    a27 = [[NORMAL.index(c) if c is not None and c in NORMAL else None for c in chars]
           for chars in literal]
    counts = [sum(c is not None for c in chars) for chars in literal]
    write(OUT / "CRIB_SUPPLY.json", dict(
        a=27, alphabet=NORMAL, crib=a27, literal_crib=literal, twins=twins,
        source={k: spec[k] for k in ("id", "edition", "layout", "mode")}, starts=chosen["starts"],
        lengths=geo["lengths"], message_order=geo["names"], supplied=counts,
        supplied_a27=[sum(c is not None for c in chars) for chars in a27],
        offset_convention="Zero-based, excluding the frame. Non-A27 letters remain in literal_crib.",
        status="Candidate copy-window supply"))
    return counts


def summarize_eye(scored):
    by_source = defaultdict(list)
    for row in scored:
        by_source[row["edition"]].append(row)
    panel = read(OUT / "CONTROLS.json")["by_geometry"]
    result = []
    for source, rows in by_source.items():
        eligible = [row for row in rows if row["complete_source"]]
        used = eligible or rows
        best = max(used, key=lambda row: tuple(row["best_full"]["scores"][field]
                                              for field in ("full", "trimmed", "forks", "ties")))
        full = [max(row["full"][side] for row in used) for side in (0, 1)]
        core = [max(row["trimmed"][side] for row in used) for side in (0, 1)]
        result.append(dict(
            edition=source, cells=[row["id"] for row in rows], cap_cells=[row["id"] for row in rows if row["capped"]],
            complete_source=bool(eligible), full=full, trimmed=core, best_full_cell=best["id"],
            witness=best["best_full"]["scores"],
            windows_possible_with_own_fork=max(row["own_pair_fork"]["possible"] for row in used),
            windows_possible_with_own_fork_and_ties=max(row["own_pair_fork_and_ties"]["possible"] for row in used),
            controls_at_least_full=[
                sum(row["full"][0] >= full[1] for row in panel),
                sum(row["full"][1] >= full[0] for row in panel)
            ] if eligible else None))
    return result


def eye():
    frozen = read(OUT / "FREEZE.json")
    assert read(OUT / "PLANTS.json")["pass"]
    assert not (OUT / "EYE.json").exists(), "Eye comparison already completed"
    for item in frozen["programs"] + frozen["receipts"] + [frozen["native_binary"]]:
        assert pin(item["path"]) == item, item["path"]
    freeze_rev = git("log", "-1", "--format=%H", "--", str(OUT / "FREEZE.json"))
    assert freeze_rev
    start_marker = OUT / "EYE_STARTED.json"
    if not start_marker.exists():
        check(1)
        git("fetch", "origin", "main")
        remote = git("rev-parse", "FETCH_HEAD")
        subprocess.run(["git", "merge-base", "--is-ancestor", freeze_rev, remote], check=True)
        stage_start(2)
        write(start_marker, dict(freeze_commit=freeze_rev, remote_tip=remote))
    else:
        assert read(start_marker)["freeze_commit"] == freeze_rev
        check(2)
        event("resume frozen comparison from completed cells", 2)
    began = time.process_time()
    used_cpu = sum(read(OUT / f'{name}.json')["cpu_seconds"]
                   for name in ("SOURCES", "PLANTS", "CONTROL_DOMINANCE", "CONTROLS", "FREEZE"))
    geo = geometry() | dict(ids=read(OUT / "STAGE0.json")["window_ids"])
    scored = []
    best = None
    candidates = []
    for spec in read(OUT / "SOURCES.json")["cells"]:
        check(2)
        if used_cpu + sum(row["cpu_seconds"] for row in scored) >= CORE_BUDGET - 400:
            raise TimeoutError("Step 1877 CPU budget reached during the Eye comparison")
        path = WORK / f'eye_{spec["id"]:02d}.json'
        started = time.process_time()
        if path.exists():
            row = read(path)
            for key in ("id", "mode", "edition", "layout"):
                assert row[key] == spec[key]
            assert row["freeze_commit"] == freeze_rev
        else:
            index = RepeatIndex(load_cell(spec))
            row = compare(index, geo["lengths"], geo["windows"], geo["pairs"], geo["ties"], True)
            row["own_pair_fork"] = opening_support(index, geo["lengths"], geo["windows"], geo["pairs"], ())
            row["own_pair_fork_and_ties"] = opening_support(index, geo["lengths"], geo["windows"],
                                                            geo["pairs"], geo["ties"])
            row["own_pair_trimmed_fork_and_ties"] = opening_support(
                index, geo["lengths"], trim(geo["windows"]), geo["pairs"], geo["ties"])
            if best_key(row["best_trimmed"]["hits"]) > best_key(row["best_full"]["hits"]):
                row["best_full"] = row["best_trimmed"]
            if row["best_full"]["scores"]["trimmed"] > row["best_trimmed"]["scores"]["trimmed"]:
                row["best_trimmed"] = row["best_full"]
            row["full"][0] = max(row["full"][0], row["best_full"]["scores"]["full"])
            row["trimmed"][0] = max(row["trimmed"][0], row["best_trimmed"]["scores"]["trimmed"])
            assert row["full"][0] <= row["full"][1]
            assert row["trimmed"][0] <= row["trimmed"][1]
            row.update({key: spec[key] for key in ("id", "mode", "edition", "layout")})
            row["freeze_commit"] = freeze_rev
            index.view.cache_clear()
            index.relation.cache_clear()
            row["cpu_seconds"] = time.process_time()-started
            write(path, row)
        grade = row["best_full"]["scores"]
        ranking = tuple(grade[s] for s in ("full", "trimmed", "forks", "ties"))
        if row["complete_source"] and ranking[0] >= frozen["cutoff_full_minimum"]:
            candidates.append(spec["id"])
            if best is None or ranking > best[0]:
                best = (ranking, row, spec)
        scored.append(row)
        print(f'{spec["id"]:2d} {spec["edition"]} {spec["mode"]}: '
              f'{row["full"]}/{row["trimmed"]}, {grade["forks"]}/{grade["ties"]} {row["cpu_seconds"]:.2f}s',
              flush=True)
    supply = None
    if best is not None:
        _, row, spec = best
        supply = write_supply(RepeatIndex(load_cell(spec)), row, geo, spec)
    detail = []
    for shard in (0, 1):
        path = OUT / f"EYE_CELLS_{shard}.json"
        rows = scored[shard::2]
        if path.exists():
            assert canonical(read(path)) == canonical(rows)
        else:
            write(path, rows)
        detail.append(pin(path))
    write(OUT / "EYE.json", dict(
        sources=summarize_eye(scored), cell_receipts=detail, exact_comparisons=1, candidate_cells=candidates,
        cutoff=frozen["cutoff_full_minimum"], supplied=supply,
        cpu_seconds=max(time.process_time()-began, sum(row["cpu_seconds"] for row in scored))))
    check(2)
    event("Eye comparison checkpoint", 2, candidate_cells=candidates, supply=supply)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("prepare", "plants", "dominance", "control-0", "control-1",
                                          "freeze", "eye"))
    action = parser.parse_args().phase
    if action.startswith("control-"):
        control_shard(int(action[-1]))
    else:
        {"prepare": prepare, "plants": run_plants, "dominance": dominance, "freeze": freeze, "eye": eye}[action]()


if __name__ == "__main__":
    main()
