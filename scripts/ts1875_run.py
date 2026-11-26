"""Freeze and run the single Noita Eye comparison over natural source units."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import gzip
from importlib.metadata import version
import json
import multiprocessing
from pathlib import Path
from random import Random

import ts1875_liturgy as liturgy
import ts1875_nulls as nulls
import ts1875_practice as practice
import ts1875_sparse as sparse
from ts1875_sources import audit, heldout_pools, main_pools, normalized
from ts1875_stage0 import OUT, WORK, check, checkpoint, git, load, pin, save
from ts1875_tree import Scanner, forks, score, tree, trim


SAMPLES = 512
METHOD = "method_v2"
SOURCES = "sources_v2"
PREVIOUS_FREEZE = "0bb5317427745a91f6459144f230b3c5f04b7211"


def path(name):
    return OUT / f"ts1875_{name}.json"


def freeze():
    checkpoint("stage1_amendment_start")
    sources = {}
    final = list(main_pools(sources))
    heldout = list(heldout_pools(sources))
    assert {p.edition for p in final}.isdisjoint(p.edition for p in heldout)
    previous = load(path("plants"))
    assert previous["recall"] >= 7 and previous["count"] == 8
    old_sources = load(path("sources"))
    actual, heldout_audit = audit(final), audit(heldout)
    assert actual[:-1] == old_sources["scan"][:-1] and heldout_audit == old_sources["heldout"]
    assert len(actual) == len(old_sources["scan"])
    save(SOURCES, dict(assets=list(sources.values()), scan=actual, heldout=heldout_audit,
                       known_overlap=old_sources["known_overlap"],
                       liturgy_correction="Retain unwrapped text between HTML headings and paragraph "
                                           "boundaries, excluding rubrics and empty placeholders."))
    save(METHOD, dict(
        stage0=pin(path("stage0")), sources=pin(path(SOURCES)), plants=pin(path("plants")),
        predecessor=PREVIOUS_FREEZE,
        amendment="The preliminary Stage 2 null census counted 36,512,028,288 assignments "
                  "in the Finnish scripture letters cell and 7,038,720 in the English cell. "
                  "The two workers were stopped before scoring completed. Store an exact rank "
                  "catalog with sparse exhaustive qualification. Estimate distributions with "
                  "fixed conditional samples. Repair the malformed prayer HTML adapter before "
                  "the first target comparison. The remaining source segmentation and all their "
                  "normalization hashes reproduce the first freeze.",
        code=[pin(f"scripts/{name}.py") for name in ("ts1875_tree", "ts1875_sources", "ts1875_stage0",
                                                    "ts1875_practice", "ts1875_nulls", "ts1875_run",
                                                    "ts1875_liturgy", "ts1875_sparse")],
        dependencies=[pin(f"scripts/{name}.py") for name in ("el1774_model", "nj1775_model",
                                                             "fm1577_common", "en1840_measure")],
        parser_version=version("beautifulsoup4"), worker_limit=2, awake_limit_seconds=10800,
        controls=dict(practice=practice.correctness(), null_scorer=nulls.correctness(),
                      sparse=sparse.correctness(practice.seed("sparse_audit")), prayer=liturgy.correctness()),
        tree="Every exact pairwise longest common prefix including an observed different character. "
             "Require distinct source units and one edition/segmentation/normalizer per assignment. "
             "All labelled assignments have lossless canonical child-edge/product ranks, with no "
             "source-order or adjacency restriction. One unordered unit set has 72 ranks per cell.",
        lengths="Truncate at recipient Eye body length after normalization. Short texts enter if "
                "all their fork letters exist. Out-of-range scores are unknown.",
        score=dict(w="Count literal equal strings at the 18 full 25–34-character windows. "
                     "Also report frozen 1761 nine/nine trims as w_trimmed.",
                   t="Unweighted same-letter count at the 15 published early post-fork pairs.",
                   decision="An exact assignment qualifies only if w exceeds the weighted empirical "
                            "99th percentile of null (ii) and t is at least 12. For every window "
                            "index all equal string pairs at their exact shared prefix and differing "
                            "fork letters. Enumerate anchored completions with an admissible miss cap. "
                            "This checks all possible candidates and separately all possible w=18 rows.",
                   trim_usage="Secondary trimmed scores and shifted distributions use the same draws."),
        nulls=dict(
            sampling=f"Uniform without replacement over exact canonical ranks, {SAMPLES} per nonempty "
                     "cell or a complete census if smaller. Every sample rank is crossed with every "
                     "applicable null draw. Null (ii) cutoff weights each rank by cell population "
                     "divided by number sampled. Type summaries give counts and conditional sample "
                     "histograms. Finite correlated draws have no independent-trial interpretation.",
            tree=f"{nulls.TREE_DRAWS} permuted practice trees for each of two shapes. Exchange "
                 "terminal split depths 20 and 24 for the second shape. The entire fork-depth "
                 "histogram and arities are preserved. Keep windows and tie coordinates in "
                 "recipient slots. Score alternate shape in Stage 2 and pure relabels with "
                 "the original assignment sample in the single Stage 3 comparison.",
            shifts=f"{nulls.SHIFT_DRAWS} draws. Shift right starts together per (pair, original "
                   "offset), preserving overlaps. Nonzero shift in ±12, inside Eye lengths and after "
                   "the relevant fork. Apply the same draws to the full and trimmed windows.",
            ties=f"{nulls.TIE_DRAWS} draws. Shuffle eligible message pairs without replacement "
                 "at fixed fork depth and absolute clock in every stratum.",
            timing="Prepare nulls and alternate-tree comparison in Stage 2. True-tree-conditioned "
                   "null scores use the same ranks as the single Stage 3 comparison.",
        ),
        owner_gate_credit=False, eye_key_fit=False,
    ))
    checkpoint("stage1_amendment_complete", editions=len({p.edition for p in final}), pools=len(final),
               plant_recall=previous["recall"], controls=load(path(METHOD))["controls"])


def verified(revision):
    remote = git("rev-parse", "origin/main")
    git("merge-base", "--is-ancestor", revision, remote)
    method = load(path(METHOD))
    assert json.loads(git("show", f"{revision}:{path(METHOD)}")) == method
    for item in [method[k] for k in ("stage0", "sources", "plants")] + method["code"] + method["dependencies"]:
        assert pin(item["path"]) == item
    assert method["parser_version"] == version("beautifulsoup4")
    return remote


def checked_pools(heldout=False):
    sources = {}
    pools = list((heldout_pools if heldout else main_pools)(sources))
    manifest = load(path(SOURCES))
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


def sample_ranks(count, category, pool_idx, mode):
    if count <= SAMPLES:
        return range(count)
    rng = Random(practice.seed(f"{category}/{pool_idx}/{mode}/canonical-ranks"))
    return sorted(rng.sample(range(count), SAMPLES))


def record_scores(texts, indexes, geo):
    rows = [texts[i][:n] for i, n in zip(indexes, geo["lengths"], strict=True)]
    scores = score(rows, geo["windows"], geo["ties"])
    trim_values = score(rows, geo["trimmed_windows"], ())
    return rows, dict(**scores, w_trimmed=trim_values["w"],
                      trim_hits=trim_values["window_hits"], trim_unknown=trim_values["window_unknown"])


def worker(shard, indexed_pools, plan, geo, category):
    pairs = list(map(tuple, plan["tree"][category]["base_pairs"]))
    node = tree(pairs, len(geo["lengths"]))
    windows, ties = geo["windows"], geo["ties"]
    records, qualifying = [], []
    archive = WORK / f"ts1875_v2_{category}_{shard}_sample.jsonl.gz"
    by_type = defaultdict(Counter)
    real_by_type = defaultdict(Counter)
    null_by_type = defaultdict(dict)
    with archive.open("xb") as compact, gzip.GzipFile(fileobj=compact, mode="wb", mtime=0) as output:
        for pool_idx, pool in indexed_pools:
            for mode, raw, text_sha in normalized(pool):
                check()
                texts = [s[:max(geo["lengths"])] for s in raw]
                scanner = Scanner(texts)
                count = scanner.count(node)
                print(category, shard, pool.edition, pool.segmentation, mode, count, flush=True)
                assert count % 72 == 0 and max(d for _, _, d in pairs) < min(geo["lengths"])
                counts = by_type[pool.kind]
                counts.update(cells=1, assignments=count, unordered_sets=count // 72,
                              nonempty_cells=bool(count))
                record = dict(pool=pool_idx, edition=pool.edition, segmentation=pool.segmentation,
                              source_type=pool.kind, language=pool.lang, normalization=mode,
                              text_sha256=text_sha, rank_count=count, unordered_sets=count // 72)
                records.append(record)
                if not count:
                    continue
                ranks = sample_ranks(count, category, pool_idx, mode)
                record["sample_size"] = len(ranks)
                scorers = score_plans(plan, category, windows, ties)
                for rank in ranks:
                    indexes = scanner.unrank(node, rank)
                    full_rows = [texts[k] for k in indexes]
                    assert forks(full_rows) == tuple(pairs)
                    for scorer in scorers.values():
                        scorer.add(full_rows)
                    _, scores = record_scores(texts, indexes, geo)
                    real_by_type[pool.kind][scores["w"], scores["w_trimmed"], scores["t"]] += 1
                    example = dict(pool=pool_idx, mode=mode, rank=rank, indexes=indexes, **scores)
                    output.write((json.dumps(example, separators=(",", ":")) + "\n").encode())
                record["sample_null_histograms"] = {}
                for name, scorer in scorers.items():
                    record["sample_null_histograms"][name] = dict(+scorer.histogram)
                    combined = null_by_type[pool.kind].setdefault(name, Counter())
                    combined.update(scorer.histogram)
                if category == "same":
                    exact = sparse.positives(scanner, node, texts, pairs, windows, ties, 12)
                    record.update({k: v for k, v in exact.items() if k != "positive_candidates"},
                                  w_ge_1_t_ge_12=len(exact["positive_candidates"]))
                    for indexes in exact["positive_candidates"]:
                        rows, scores = record_scores(texts, indexes, geo)
                        assert scores["w"] >= 1 and scores["t"] >= 12 and forks(rows) == tuple(pairs)
                        qualifying.append(dict(pool=pool_idx, normalization=mode,
                                               units=[pool.units[i][0] for i in indexes],
                                               letters_by_message=dict(zip(geo["names"], rows, strict=True)),
                                               **scores))
    return dict(records=records, counts=dict(by_type), real=dict(real_by_type),
                null=dict(null_by_type), archive=pin(archive), qualifying=qualifying)


def combine(parts):
    counts, actual, controls = defaultdict(Counter), defaultdict(Counter), defaultdict(dict)
    for part in parts:
        for kind, row in part["counts"].items():
            counts[kind].update(row)
        for kind, row in part["real"].items():
            actual[kind].update(row)
        for kind, scores in part["null"].items():
            for field, row in scores.items():
                controls[kind].setdefault(field, Counter()).update(row)
    return (dict(counts), {k: [[*scores, n] for scores, n in sorted(hist.items())]
                           for k, hist in actual.items()}, dict(controls))


def find_all(pools, plan, geo, category):
    indexed = list(enumerate(pools))
    with ProcessPoolExecutor(max_workers=2, mp_context=multiprocessing.get_context("spawn")) as executor:
        jobs = [executor.submit(worker, i, indexed[i::2], plan, geo, category) for i in range(2)]
        parts = [future.result() for future in jobs]
    counts, actual, controls = combine(parts)
    records = sorted((r for p in parts for r in p["records"]),
                     key=lambda row: (row["pool"], row["normalization"]))
    result = dict(cells=records, by_type=counts, sample_actual_w_wtrim_t=actual,
                  sample_null_by_type=controls, sample_archives=[p["archive"] for p in parts])
    return result, [r for part in parts for r in part["qualifying"]]


def positive_control(geo, plan):
    """Force all 18 literal windows and 15 ties on known synthetic rows."""
    rng = Random(practice.seed("positive_constraint_panel"))
    positions = [(i, p) for i, n in enumerate(geo["lengths"]) for p in range(n)]
    parent = dict(zip(positions, positions, strict=True))

    def representative(cell):
        while cell != parent[cell]:
            cell = parent[cell]
        return cell

    def join(a, b):
        parent[representative(a)] = representative(b)

    for a, b, depth in geo["pairs"]:
        for p in range(depth):
            join((a, p), (b, p))
    for a, p, b, q, width in geo["windows"]:
        for k in range(width):
            join((a, p + k), (b, q + k))
    for a, b, p in geo["ties"]:
        join((a, p), (b, p))
    unequal = defaultdict(set)
    for a, b, p in geo["pairs"]:
        left, right = representative((a, p)), representative((b, p))
        assert left != right
        unequal[left].add(right)
        unequal[right].add(left)
    letters = {}
    for cell in sorted({representative(cell) for cell in positions}):
        options = sorted(set("abcdefghijklmnopqrstuvwxyz") - {letters.get(k) for k in unequal[cell]})
        letters[cell] = rng.choice(options)
    rows = ["".join(letters[representative((i, p))] for p in range(n))
            for i, n in enumerate(geo["lengths"])]
    pairs = forks(rows)
    assert [list(r) for r in pairs] == geo["pairs"]
    true = score(rows, geo["windows"], geo["ties"])
    assert true["w"] == 18 and true["t"] == 15
    winners = sparse.positives(Scanner(rows), tree(pairs, 9), rows, pairs, geo["windows"], geo["ties"], 12)
    assert tuple(range(9)) in winners["positive_candidates"]
    shifts = Counter(score(rows, w, ())["w"] for w in plan["shifted"])
    ties = Counter(score(rows, (), t)["t"] for t in plan["shuffled"])
    return dict(w=true["w"], t=true["t"], full_windows=winners["all_windows"],
                positive_completions=len(winners["positive_candidates"]),
                shift_w_hist=shifts, shuffled_t_hist=ties)


def stage2(revision):
    remote = verified(revision)
    assert load(path("plants"))["recall"] >= 7
    checkpoint("stage2_v2_start", freeze=revision, published_main=remote)
    geo = geometry()
    plan = nulls.planned(geo)
    if path("null_geometry").exists():
        assert json.loads(json.dumps(plan)) == load(path("null_geometry"))
    else:
        save("null_geometry", plan)
    positive = positive_control(geo, plan)
    alternate, none = find_all(checked_pools(), plan, geo, "swapped")
    assert not none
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
                        synthetic_positive=positive, alternate_tree=alternate,
                        heldout_source_tree_counts=heldout,
                        literal_original_geometry_scans_on_final_sources=0,
                        null_ii_iii_state="Frozen draws. Score during single true-tree corpus traversal."))
    checkpoint("stage2_complete", alternate_assignments=sum(
        r["assignments"] for r in alternate["by_type"].values()))


def weighted_p99(result, field):
    histogram = defaultdict(Fraction)
    for cell in result["cells"]:
        if cell["rank_count"]:
            weight = Fraction(cell["rank_count"], cell["sample_size"])
            for value, n in cell["sample_null_histograms"][field].items():
                histogram[value] += n * weight
    target = sum(histogram.values()) * Fraction(99, 100)
    cumulative = 0
    for value, n in sorted(histogram.items()):
        cumulative += n
        if cumulative >= target:
            return value, {k: str(v) for k, v in histogram.items()}
    return None, {}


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
    result, positives = find_all(pools, plan, geo, "same")
    q99, shift_hist = weighted_p99(result, "shift_w")
    trim_q99, trim_hist = weighted_p99(result, "shift_trim")
    qualifying = [r for r in positives if r["w"] > q99]
    if qualifying:
        save("crib_supply", dict(coordinates="Zero-based, indexing each supplied string by body position. "
                                              "Positions after a string ends are unknown.",
                                  status="Public-text crib guesses", candidates=qualifying))
    counts = sum(r["assignments"] for r in result["by_type"].values())
    all_windows = sum(cell.get("all_windows", 0) for cell in result["cells"])
    save("stage3", dict(freeze=revision, literal_eye_comparison_count=1, result=result,
                        rank_catalog=dict(exact_count=counts, indexing="Zero-based within each cell. "
                                          "See ts1875_run.py lookup and source manifest.",
                                          all_windows=all_windows),
                        window_shift_weighted_hist=shift_hist, window_shift_p99=q99,
                        trim_shift_weighted_hist=trim_hist, trim_shift_p99=trim_q99,
                        w_ge_1_t_ge_12=len(positives), candidates=len(qualifying),
                        readable_eye_text=False, key_fit=False))
    checkpoint("stage3_complete", tree_assignments=counts, all_windows=all_windows,
               candidates=len(qualifying), shift_p99=q99)


def lookup(pool_idx, mode, rank):
    """Expand one catalog row and its exact scores using the frozen corpus."""
    geo = geometry()
    archived = load(path("stage3"))
    cell = next(r for r in archived["result"]["cells"]
                if (r["pool"], r["normalization"]) == (pool_idx, mode))
    pool = checked_pools()[pool_idx]
    _, rows, digest = next(item for item in normalized(pool) if item[0] == mode)
    assert cell["text_sha256"] == digest
    node = tree(list(map(tuple, geo["pairs"])), 9)
    scanner = Scanner([s[:max(geo["lengths"])] for s in rows])
    assert scanner.count(node) == cell["rank_count"]
    indexes = scanner.unrank(node, rank)
    _, scores = record_scores(rows, indexes, geo)
    print(json.dumps(dict(edition=pool.edition, segmentation=pool.segmentation,
                          normalization=mode, units=[pool.units[i][0] for i in indexes],
                          rank=rank, **scores), ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="stage", required=True)
    sub.add_parser("freeze")
    for stage in ("stage2", "stage3"):
        sub.add_parser(stage).add_argument("revision")
    row = sub.add_parser("lookup")
    row.add_argument("pool", type=int)
    row.add_argument("normalization")
    row.add_argument("rank", type=int)
    arg = parser.parse_args()
    if arg.stage == "freeze":
        freeze()
    elif arg.stage == "stage2":
        stage2(arg.revision)
    elif arg.stage == "stage3":
        stage3(arg.revision)
    else:
        lookup(arg.pool, arg.normalization, arg.rank)
