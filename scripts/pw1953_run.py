"""Run and checkpoint Noita step 1953 without entering a gated stage early."""
import json
from pathlib import Path
import subprocess
import sys

from ft1578_runtime import ROOT, environment, free_disk, pin, read, verify, write
from pe1952_detector import VERSION as DETECTOR_VERSION
import pw1953_practice as practice
import pw1953_test as test

OUT = practice.OUT
LAWS = practice.LAWS
COHORTS = {"calibration": (48, 24), "diagnostic": (10, 1), "pilot": (20, 24)}


def compact(path, payload):
    temp = path.with_suffix(".tmp")
    with temp.open("w") as stream:
        json.dump(payload, stream, separators=(",", ":"), allow_nan=False)
        stream.write("\n")
    temp.replace(path)


def table_path(law):
    return OUT / f"TABLE_{law}.json"


def freeze_plan():
    assert not (OUT / "PROTOCOL.json").exists()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    plan = practice.seed_plan(COHORTS)
    compact(OUT / "SEEDS.json", plan)
    historical = read(practice.prior.OUT / "DISJOINT_FREEZE.json")
    own = [pin(ROOT / f"scripts/pw1953_{part}.py")
           for part in ("run", "practice", "test", "eye")]
    paths = [
        "results/relabelpersist_1952_20261127/DISJOINT_FREEZE.json",
        "results/relabelpersist_1952_20261127/DISJOINT_SEEDS.json",
        "results/relabelpersist_1952_20261127/PILOT_LINKS.json",
        "results/returnhold_1951_20261127/rh1951_SOURCES.json",
        "results/commtrim_1761_20261125/PROTOCOL.json",
        "results/softties_1933_20261127/EYE.json",
        "results/softties_1933_20261127/TRIM_RULE.json",
        "results/lowfloor_1929_20261127/FREEZE.json",
    ]
    write(OUT / "PROTOCOL.json", dict(
        version="pw1953-v1", detector=DETECTOR_VERSION,
        pinned_code=own + historical["code"],
        pinned_inputs=[pin(ROOT / path) for path in paths] + [pin(OUT / "SEEDS.json")],
        source_books=[{k: book[k] for k in ("id", "raw", "normalized_sha256", "fetch_url")}
                      for book in practice.prior.old_books()[practice.prior.RECIPE]],
        source="1952 disjoint generator 1946-T with seven planted gap resumes per nine-message panel.",
        cohorts={name: dict(decks_per_law=size, panels_per_deck=panels)
                 for name, (size, panels) in COHORTS.items()},
        calibration_unit="One deck means one reset, reader bank, and letter-move table. "
                         "Each key uses its own pool of links across seeded independent source panels; "
                         "across laws, source panels and bank seeds are paired. No links are shared across arms.",
        laws=LAWS,
        wide="W8 and W16 extend the existing W4 proposal draw using a uniformly sampled support "
             "of size 8 or 16 and a uniform derangement on that support, with SPACE identity. "
             "All compose with the same advance and use the inherited separated-reader prior. "
             "The numeric width is the extra support beyond the common advance. "
             "Free uses an unconditional uniform full 83-site permutation per letter including SPACE "
             "(uniform after composition with the advance too), with the same reset and reader prior. "
             "The six inherited laws are unchanged.",
        statistic={"G": practice.G, "definition": "Sum of surviving / shared over eligible links."
                   " Eligible links have positive trimmed gap at most G and a positive pooled denominator."},
        calibration=dict(link_counts=list(test.COUNTS),
                         bands="[0,10), [10,20), [20,30], (30,40), [40,50), ...; "
                               "20 and 30 both belong to the historical pilot band.",
                         interval="Central 95%, empirical inverse CDF at .025 and .975. "
                                  "Exclusion strictly outside the endpoints.",
                         method="4096 attempts per deck and n, each uniformly sampling n distinct "
                                "links. Across n, reuse prefixes of one sampled ordering. "
                                "Condition per deck on the denominator band and give equally "
                                "weighted distributions to decks with accepted samples for the cell. "
                                "Require 2000 accepted attempts total or leave the interval missing. "
                                "Link subsets may recur across independent attempts. Zero denominator is invalid.",
                         min_accepted=test.MIN_ACCEPTED, attempt_cap_per_deck=test.CAP,
                         attempt_cap_per_law_n=COHORTS["calibration"][0] * test.CAP),
        pilot="For each of 20 fresh fixed keys per law, exactly count seven-link subsets with "
              "20..30 shared and use the frozen per-key seed to draw one uniformly by rank. "
              "Missing deck scores do not count as passes. "
              "All nine self rates must be <=2/20 with all 20 scored. At least one directed rate "
              ">=10/20 between Separator16 and L1249/W4 or narrow and W8/W16/Free is required. "
              "Record all 81 cells and all directional powered pairs, including non-gating pairs.",
        replacement="On the first panel per pilot key, replace each right arm 1..8 once with "
                    "unrelated source text, keeping the full shared opening tree. For replaced j "
                    "count links from pairs (i,j), i<j. Pool all gap lengths. At most 1 link per 100 "
                    "replacement panels. Every law contributes 160 panels.",
        diagnostic="Ten independent keys per law, one panel each. Compare detected short links "
                   "with the seven exact known gap boundaries using the shared glyphs on planted "
                   "trimmed flanks, then use all 83 cards on those gaps. Independently check gap "
                   "products against full relative maps. Diagnostic only.",
        eye=dict(allowlist=["data/derived/trigrams.csv"], access="One read only after a passing pilot "
                 "and a pushed freeze. No key fit or plaintext inference. The survival count is the "
                 "unexamined target. Prior inputs include the public opening and window geometry.",
                 verdict="EXPLORATORY. Test all available intervals. For a powered exclusion, the test law "
                         "must have at least one directed fresh power result as the excluded column. "
                         "Report all missing and unpowered tests. Power directly measured only at 7/20..30.",
                 lr="Ratio of frozen exact conditional statistic masses. Empirical zeros "
                    "are reported as such. Two zeros or a missing cell leave the ratio undefined.",
                 nulls="Wrong offsets use nonzero right-anchor shifts within the detector offset "
                       "range and all original anchor guards. Shuffle within unprotected post-fork "
                       "cells and independently permute labels in each touching-by-overlap window block. "
                       "Hold opening branches fixed. Retain up to 100 of at most 10000 draws with exactly "
                       "the original detected windows. Report link counts and short counts.")))


def verify_plan():
    protocol = read(OUT / "PROTOCOL.json")
    assert protocol["version"] == "pw1953-v1"
    for spec in protocol["pinned_code"] + protocol["pinned_inputs"]:
        verify(spec)
    return read(OUT / "SEEDS.json")["cohorts"]


def stage1():
    freeze_plan()
    cohorts = verify_plan()
    summaries = {}
    for name in ("calibration", "diagnostic"):
        rows = {law: [] for law in LAWS}
        for index, item in enumerate(cohorts[name], start=1):
            drawn = practice.draw(item, diagnostic=name == "diagnostic")
            for law in LAWS:
                rows[law].append(drawn[law])
            if index % 8 == 0 or index == len(cohorts[name]):
                print(f"{name}: {index}/{len(cohorts[name])} keys per law", flush=True)
        if name == "diagnostic":
            write(OUT / "DIAGNOSTIC.json", test.population_diagnostics(rows))
        else:
            for law in LAWS:
                plans = [item["subsets"][law] for item in cohorts[name]]
                table = test.tables(rows[law], plans, practice.tick)
                output = table_path(law)
                compact(output, table)
                primary = table[str(test.TARGET)][str(test.PRIMARY)]
                summaries[law] = dict(links=sum(len(row["links"]) for row in rows[law]),
                                      windows=sum(row["windows"] for row in rows[law]),
                                      window_panels=len(rows[law]) * COHORTS[name][1],
                                      table_cells=sum(map(len, table.values())),
                                      populated_cells=sum(cell["interval"] is not None
                                                          for group in table.values()
                                                          for cell in group.values()),
                                      primary={k: v for k, v in primary.items() if k != "mass"})
            compact(OUT / "CALIBRATION_POOLS.json", rows)
    files = [*(table_path(law) for law in LAWS), OUT / "DIAGNOSTIC.json",
             OUT / "CALIBRATION_POOLS.json", OUT / "PROTOCOL.json", OUT / "SEEDS.json"]
    practice.checkpoint("STAGE1", status="FROZEN", frozen_files=[pin(path) for path in files],
                        laws=summaries, tests_pass=test.sanity(), eye_input_reads=0)


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT,
                                   timeout=90).decode().strip()


def verified_tables(require_pushed=True):
    record = read(OUT / "STAGE1.json")
    assert record["status"] == "FROZEN"
    if require_pushed:
        git("fetch", "--no-tags", "origin", "main")
        remote = git("rev-parse", "refs/remotes/origin/main")
    for spec in [*record["frozen_files"], pin(OUT / "STAGE1.json")]:
        verify(spec)
        if require_pushed:
            assert git("rev-parse", f"{remote}:{spec['path']}") == git("hash-object", spec["path"])
    return {law: read(table_path(law)) for law in LAWS}


def stage2():
    assert not (OUT / "STAGE2.json").exists()
    cohorts = verify_plan()
    calibration = verified_tables()
    remote_commit = git("rev-parse", "refs/remotes/origin/main")
    results = {law: [] for law in LAWS}
    for index, item in enumerate(cohorts["pilot"], start=1):
        drawn = practice.draw(item, controls=True)
        for law, row in drawn.items():
            score = test.deck_value(row["links"], item["subsets"][law])
            results[law].append(dict(label=item["label"], pool=row["links"], null_links=row["null_links"],
                                     **score))
        if index % 5 == 0:
            print(f"pilot: {index}/{len(cohorts['pilot'])} keys per law", flush=True)
    compact(OUT / "PILOT_DECKS.json", results)
    nulls = {law: sum(len(row["null_links"]) for row in rows) for law, rows in results.items()}
    total = sum(nulls.values())
    panels = 8 * sum(map(len, results.values()))
    result = test.gate(results, calibration, total, panels)
    practice.checkpoint("STAGE2", **result, freeze_seen_on_origin=remote_commit,
                        controls=dict(links=total, panels=panels, links_by_law=nulls),
                        draw_receipt=pin(OUT / "PILOT_DECKS.json"), eye_input_reads=0)


def stage3():
    from pw1953_eye import read_once

    pilot = read(OUT / "STAGE2.json")
    assert pilot["status"] == "PASS"
    verify_plan()
    calibration = verified_tables()
    null_seed = read(OUT / "SEEDS.json")["cohorts"]["eye_nulls"]
    result = read_once(calibration, pilot, null_seed)
    practice.checkpoint("STAGE3", **result)


def main(stage):
    environment(practice.WORK)
    practice.tick()
    practice.checkpoint(f"{stage.upper()}_START", status="RUNNING", free_bytes=free_disk())
    if stage != "stage3":
        with practice.local_sources():
            practice.prepare_sources()
            {"stage1": stage1, "stage2": stage2}[stage]()
    else:
        stage3()


if __name__ == "__main__":
    main(sys.argv[1])
