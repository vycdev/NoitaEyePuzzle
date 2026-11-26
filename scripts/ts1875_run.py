"""Freeze and run the single Noita Eye comparison over natural source units."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import gzip
from importlib.metadata import version
import json
from math import ceil
import multiprocessing
from pathlib import Path
from random import Random

import ts1875_nulls as nulls
import ts1875_practice as practice
from ts1875_sources import audit, digest, heldout_pools, main_pools, normalized
from ts1875_stage0 import OUT, WORK, check, checkpoint, git, load, pin, save
from ts1875_tree import Scanner, branches, forks, score, tree, trim


def path(name):
    return OUT / f"ts1875_{name}.json"


def freeze():
    check()
    sources = {}
    final = list(main_pools(sources))
    heldout = list(heldout_pools(sources))
    assert {p.edition for p in final}.isdisjoint(p.edition for p in heldout)
    previous = load(path("plants"))
    assert previous["recall"] >= 7 and previous["count"] == 8
    ledger_names = ("FORM_TEMPLATES_20261102", "MARATHON72_NATURAL_CRIBS_20261104",
                    "KALEVALA_TREE_CRIBS_20261104", "FINNISH_WORDSTART_CRIBS_20261104",
                    "CRIBBANK2_20261109")
    tokens = ["Douay", "HELFI", "FABC", "Kalevala", "Kanteletar", "Hiawatha", "Finlex",
              "Chesterfield", "Federalist", "Pensées", "Book of Common Prayer", "Loitsurunoja",
              "13341", "45500", "48751", "65851", "45985", "49600", "3152"]
    mentions = {}
    for filename in ("notes/IDEAS.md", *(f"notes/{n}.md" for n in ledger_names)):
        lines = Path(filename).read_text().splitlines()
        mentions[filename] = {token: [n for n, line in enumerate(lines, 1)
                                      if token.lower() in line.lower()] for token in tokens}
    save("sources", dict(assets=list(sources.values()), scan=audit(final), heldout=audit(heldout),
                         known_overlap=dict(
                             previous=["Kalevala English and Finnish", "Kanteletar", "Hiawatha"],
                             prior_scope="Earlier counts used line/word starts and fixed-length windows. "
                                         "Step 944 scanned KJV and Biblia1776 records per document. "
                                         "Source mention audit is limited to the displayed public ledger and reports.",
                             heldout_scope="Separate editions and sampled locations from this task's main menu. "
                                           "Hiawatha previously supplied an independent decoy in step 1000.",
                             ledger_mentions=mentions)))
    save("method", dict(
        stage0=pin(path("stage0")), sources=pin(path("sources")), plants=pin(path("plants")),
        code=[pin(f"scripts/{name}.py") for name in ("ts1875_tree", "ts1875_sources", "ts1875_stage0",
                                                    "ts1875_practice", "ts1875_nulls", "ts1875_run")],
        dependencies=[pin(f"scripts/{name}.py") for name in ("el1774_model", "nj1775_model",
                                                             "fm1577_common", "en1840_measure")],
        parser_version=version("beautifulsoup4"), worker_limit=2, awake_limit_seconds=10800,
        controls=dict(practice=practice.correctness(), null_scorer=nulls.correctness()),
        tree="Every exact pairwise longest common prefix including an observed different character. "
             "Require distinct source units and one edition/segmentation/normalizer per assignment. "
             "All labelled assignments are kept, with no order or adjacency restriction. "
             "One unordered unit set corresponds to 72 assignments in each matching cell.",
        lengths="Truncate at the recipient Eye body length after normalization. "
                "Short texts enter if all their fork letters exist. Out-of-range scores are unknown.",
        score=dict(w="Count literal equal strings at the 18 full 25–34-character windows. "
                     "Also report frozen 1761 nine/nine trims as w_trimmed.",
                   t="Unweighted number of same letters at the 15 published early post-fork pairs.",
                   decision="An exact assignment can be a candidate only if w exceeds the "
                            "nearest-rank 99th percentile of the per-draw maximum over all "
                            "exact assignments and t is at least 12. The cutoff is undefined if empty.",
                   trim_usage="Report secondary trimmed scores and their own shift percentiles, "
                              "without changing the decision threshold."),
        nulls=dict(
            tree=f"{nulls.TREE_DRAWS} permuted practice trees for each of two shapes. "
                 "The shapes exchange the two terminal split depths 20 and 24, which preserves "
                 "all pair-depth counts and branch arities. Pure relabels preserve assignment counts. "
                 "Keep window and tie coordinates in recipient slots. Score alternate shape in Stage 2 "
                 "and pure relabels from the original assignments during the one Stage 3 traversal.",
            shifts=f"{nulls.SHIFT_DRAWS} draws. Move right starts by a common random nonzero offset "
                   "in each (pair, original offset) group, preserving its overlaps. Use ±12 within "
                   "the Eye body limits and after the fork. Score trimmed and untrimmed on the same draws.",
            ties=f"{nulls.TIE_DRAWS} draws. Shuffle eligible message pairs without replacement "
                 "at fixed fork depth and absolute clock in every stratum.",
            timing="Draw and seal all null geometry in Stage 2. True-tree-conditioned null (ii)/(iii) "
                   "scores require true-tree matches and are collected in the single Stage 3 pass.",
        ),
        owner_gate_credit=False, eye_key_fit=False,
    ))
    checkpoint("stage1_complete", editions=len({p.edition for p in final}), pools=len(final),
               plant_recall=previous["recall"], controls=load(path("method"))["controls"])


def verified(revision):
    remote = git("rev-parse", "origin/main")
    git("merge-base", "--is-ancestor", revision, remote)
    method = load(path("method"))
    assert json.loads(git("show", f"{revision}:{path('method')}")) == method
    for item in [method[k] for k in ("stage0", "sources", "plants")] + method["code"] + method["dependencies"]:
        assert pin(item["path"]) == item
    assert method["parser_version"] == version("beautifulsoup4")
    return remote


def checked_pools(heldout=False):
    sources = {}
    pools = list((heldout_pools if heldout else main_pools)(sources))
    manifest = load(path("sources"))
    expected = {row["path"]: row for row in manifest["assets"]}
    assert sources == {p: expected[p] for p in sources}
    assert audit(pools) == manifest["heldout" if heldout else "scan"]
    return pools


def geometry():
    g = load(path("stage0"))["geometry"]
    assert g["lengths"] == list(practice.LENGTHS)
    return g


def score_plans(plan, category, windows, ties):
    orders = [row["order"] for row in plan["tree"][category]["draws"]]
    trees_w = [[(order[a], p, order[b], q, width) for a, p, b, q, width in windows]
               for order in orders]
    trees_t = [[(order[a], order[b], p) for a, b, p in ties] for order in orders]
    scorers = dict(tree_w=nulls.DrawScorer(trees_w, True),
                   tree_t=nulls.DrawScorer(trees_t, False))
    if category == "same":
        scorers.update(shift_w=nulls.DrawScorer(plan["shifted"], True),
                       shift_trim=nulls.DrawScorer([trim(r) for r in plan["shifted"]], True),
                       shuffle_t=nulls.DrawScorer(plan["shuffled"], False))
    return scorers


def stream(path):
    return gzip.open(path, "rt", encoding="utf-8")


def worker(shard, indexed_pools, plan, geo, category):
    pairs = list(map(tuple, plan["tree"][category]["base_pairs"]))
    caps = geo["lengths"]
    node = tree(pairs, len(caps))
    windows = geo["windows"]
    trimmed = geo["trimmed_windows"]
    ties = geo["ties"]
    records = []
    archive = WORK / f"ts1875_{category}_{shard}.jsonl.gz"
    counts_by_type = defaultdict(Counter)
    real_by_type = defaultdict(Counter)
    null_by_type = defaultdict(dict)
    with archive.open("xb") as compact, gzip.GzipFile(fileobj=compact, mode="wb", mtime=0) as output:
        for pool_idx, pool in indexed_pools:
            for mode, texts, _ in normalized(pool):
                check()
                scanner = Scanner(texts)
                count = scanner.count(node)
                print(category, shard, pool.edition, pool.segmentation, mode, count, flush=True)
                records.append(dict(pool=pool_idx, edition=pool.edition, segmentation=pool.segmentation,
                                    source_type=pool.kind, language=pool.lang,
                                    normalization=mode, tree_assignments=count,
                                    unordered_sets=count // 72))
                assert count % 72 == 0 and max(d for _, _, d in pairs) < min(caps)
                counts_by_type[pool.kind]["assignments"] += count
                counts_by_type[pool.kind]["cells"] += 1
                counts_by_type[pool.kind]["nonempty_cells"] += bool(count)
                if not count:
                    continue
                scorers = score_plans(plan, category, windows, ties)
                visited = 0
                for indexes in scanner.rows(node):
                    if visited % 1024 == 0:
                        check()
                        actual = [texts[i] for i in indexes]
                        assert forks(actual) == tuple(pairs)
                    full_unit_rows = [texts[k] for k in indexes]
                    for scorer in scorers.values():
                        scorer.add(full_unit_rows)
                    if category == "same":
                        clipped = [row[:c] for row, c in zip(full_unit_rows, caps, strict=True)]
                        values = score(clipped, windows, ties)
                        trim_values = score(clipped, trimmed, ())
                        real_by_type[pool.kind][values["w"], trim_values["w"], values["t"]] += 1
                        output.write((json.dumps(
                            [pool_idx, mode, indexes, values["w"], trim_values["w"], values["t"],
                             values["window_hits"], values["window_unknown"],
                             trim_values["window_hits"], trim_values["window_unknown"],
                             values["tie_hits"], values["tie_unknown"]],
                            separators=(",", ":")) + "\n").encode())
                    visited += 1
                assert visited == count
                for name, scorer in scorers.items():
                    current = null_by_type[pool.kind].setdefault(
                        name, dict(hist=Counter(), maxima=[0] * scorer.number))
                    current["hist"].update(scorer.histogram)
                    current["maxima"] = [max(a, b) for a, b in zip(current["maxima"], scorer.maxima, strict=True)]
    return dict(records=records, counts=dict(counts_by_type), real=dict(real_by_type),
                null=dict(null_by_type), archive=pin(archive))


def combine(parts):
    counts, actual, controls = defaultdict(Counter), defaultdict(Counter), defaultdict(dict)
    for part in parts:
        for kind, row in part["counts"].items():
            counts[kind].update(row)
        for kind, row in part["real"].items():
            actual[kind].update(row)
        for kind, scores in part["null"].items():
            for field, row in scores.items():
                entry = controls[kind].setdefault(field, dict(hist=Counter(),
                                                              maxima=[0] * len(row["maxima"])))
                entry["hist"].update(row["hist"])
                entry["maxima"] = [max(a, b) for a, b in zip(entry["maxima"], row["maxima"], strict=True)]
    return (dict(counts), {k: [[*scores, n] for scores, n in sorted(hist.items())]
                           for k, hist in actual.items()}, dict(controls))


def find_all(pools, plan, geo, category):
    indexed = list(enumerate(pools))
    with ProcessPoolExecutor(max_workers=2, mp_context=multiprocessing.get_context("spawn")) as executor:
        jobs = [executor.submit(worker, i, indexed[i::2], plan, geo, category) for i in range(2)]
        parts = [future.result() for future in jobs]
    counts, actual, controls = combine(parts)
    records = sorted((r for part in parts for r in part["records"]),
                     key=lambda row: (row["pool"], row["normalization"]))
    return dict(cells=records, by_type=counts, actual_w_wtrim_t=actual,
                null_by_type=controls, raw=[part["archive"] for part in parts])


def stage2(revision):
    remote = verified(revision)
    assert load(path("plants"))["recall"] >= 7
    checkpoint("stage2_start", freeze=revision, published_main=remote)
    geo = geometry()
    plan = nulls.planned(geo)
    save("null_geometry", plan)
    alternate = find_all(checked_pools(), plan, geo, "swapped")
    heldout = {}
    for pool in checked_pools(heldout=True):
        heldout[pool.edition] = []
        for mode, texts, _ in normalized(pool):
            counts = {}
            for label, spec in plan["tree"].items():
                node = tree(list(map(tuple, spec["base_pairs"])), 9)
                counts[label] = Scanner(texts).count(node)
            heldout[pool.edition].append(dict(normalization=mode, by_shape=counts))
    save("stage2", dict(freeze=revision, null_geometry=pin(path("null_geometry")),
                        alternate_tree=alternate, heldout_source_tree_counts=heldout,
                        literal_original_geometry_scans_on_final_sources=0,
                        null_ii_iii_state="Frozen draws. Score during single true-tree corpus traversal."))
    checkpoint("stage2_complete", alternate_assignments=sum(
        count["assignments"] for count in alternate["by_type"].values()))


def maxima(result, field):
    values = [row[field]["maxima"] for row in result["null_by_type"].values() if field in row]
    return [max(items) for items in zip(*values, strict=True)] if values else []


def p99(values):
    return sorted(values)[ceil(.99 * len(values)) - 1] if values else None


def write_assignments(result, pools, geo, threshold):
    rows_written, candidate_count, all_windows = 0, 0, 0
    size = sum(r["assignments"] for r in result["by_type"].values())
    compact = OUT / "ts1875_assignments.jsonl" if size <= 2400 else WORK / "ts1875_assignments.jsonl"
    supply = []
    cached = lru_cache(maxsize=4)(lambda i: dict((m, t) for m, t, _ in normalized(pools[i])))
    with compact.open("x", encoding="utf-8") as destination:
        for part in result["raw"]:
            with stream(part["path"]) as incoming:
                for line in incoming:
                    (pool_idx, mode, indexes, w, wtrim, t, hits, unknown, trim_hits, trim_unknown,
                     tie_hits, tie_unknown) = json.loads(line)
                    pool = pools[pool_idx]
                    units = [pool.units[i][0] for i in indexes]
                    qualifying = threshold is not None and w > threshold and t >= 12
                    record = [pool_idx, mode, units, w, wtrim, t, hits, unknown, trim_hits, trim_unknown,
                              tie_hits, tie_unknown, qualifying]
                    print(json.dumps(record, ensure_ascii=False, separators=(",", ":")), file=destination)
                    rows_written += 1
                    all_windows += w == 18
                    if qualifying:
                        candidate_count += 1
                        normalized = cached(pool_idx)[mode]
                        plaintext = [normalized[i][:n] for i, n in zip(indexes, geo["lengths"], strict=True)]
                        supply.append(dict(edition=pool.edition, segmentation=pool.segmentation,
                                           normalization=mode, source_units=units, w=w, t=t,
                                           letters_by_message=dict(zip(geo["names"], plaintext, strict=True))))
                    if rows_written % 4096 == 0:
                        check()
    assert rows_written == size
    if supply:
        save("crib_supply", dict(coordinates="Zero-based, indexing each supplied string by body position. "
                                              "Positions after a string ends are unknown.",
                                  status="Public-text crib guesses", candidates=supply))
    return dict(assignments=pin(compact), row_columns=[
        "pool_index", "normalization", "units_in_eye_slot_order", "w", "w_trimmed", "t",
        "window_hits", "window_unknown", "trim_hits", "trim_unknown", "tie_hits", "tie_unknown",
        "candidate"], count=rows_written, candidates=candidate_count, all_18_windows=all_windows)


def stage3(revision):
    remote = verified(revision)
    stage2 = load(path("stage2"))
    assert stage2["freeze"] == revision and stage2["null_geometry"] == pin(path("null_geometry"))
    assert not path("stage3").exists()
    geo = geometry()
    plan = load(path("null_geometry"))
    pools = checked_pools()
    with (WORK / "ts1875_single_eye_comparison_started").open("x") as marker:
        marker.write(f"{revision}\n")
    checkpoint("stage3_start", freeze=revision, published_main=remote)
    result = find_all(pools, plan, geo, "same")
    window_maxima = maxima(result, "shift_w")
    trim_maxima = maxima(result, "shift_trim")
    q99 = p99(window_maxima)
    assignments = write_assignments(result, pools, geo, q99)
    save("stage3", dict(freeze=revision, literal_eye_comparison_count=1, result=result,
                        window_shift_max_hist=dict(Counter(window_maxima)), window_shift_p99=q99,
                        trim_shift_max_hist=dict(Counter(trim_maxima)), trim_shift_p99=p99(trim_maxima),
                        **assignments, readable_eye_text=False, key_fit=False))
    checkpoint("stage3_complete", tree_assignments=assignments["count"],
               candidates=assignments["candidates"], shift_p99=q99)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("freeze", "stage2", "stage3"))
    parser.add_argument("revision", nargs="?")
    arg = parser.parse_args()
    if arg.stage == "freeze":
        freeze()
    elif arg.stage == "stage2":
        stage2(arg.revision)
    else:
        stage3(arg.revision)
