"""Freeze, calibrate and pilot the single-worker Noita return statistic."""

import argparse
from importlib.metadata import version
from itertools import product
import json
from random import Random
import sys
from time import process_time

from sc2082k_counts import audit_basics, protected_ends, shuffle
from sp2119_model import source_factory
from sp2119_run import (
    CODE, EYE, EYE_PIN, GEOMETRY, ROOT, audit_eye, awake, book_inputs, geometry,
    load_books, now, parse_eye, pin, placement, read, sha,
)
from sp2119_score import ARMS, DEPTHS, KINDS, auc
from sr2120_checks import recount, toy
from sr2120_diagnosis import ARCHIVE, PROTOCOL, diagnose
from sr2120_model import MODEL, paired_sheet, seed
from sr2120_score import (
    AGE_BIN, AGE_MAX_SHIFT, CHANNELS, HORIZONS, PRIMARY, WEIGHTS, compact, measure, offsets, view,
)


OUT = ROOT / "results/sharedreturn_2120_20261130"
GEN = OUT / "generated"
SEP = ARMS[:3]
GROUPS = ("all", *DEPTHS)
QUANTILES = (10, 25, 50, 75, 90, 98)
MIN_AUC = {"independent": .90, "template": .85}
CALIBRATION_DRAWS = 40  # per arm and source kind
N_SHUFFLES = 20
PILOT_DRAWS = 20
SHUFFLE_CELL = "SEP12/template"
CLOSEOUT_RESERVE = 120


def write(label, data, compact_json=False):
    tmp = GEN / "tmp" / f"{label}.json"
    if compact_json:
        tmp.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n")
    else:
        tmp.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
    tmp.replace(OUT / f"{label}.json")


def receipt(path):
    return pin(path.relative_to(ROOT))


def elapsed():
    return awake() - read(OUT / "START.json")["start_awake"]


def remaining():
    return read(OUT / "START.json")["hard_awake_seconds"] - elapsed()


def checkpoint(label, **data):
    write(label, dict(utc=now(), awake_s=elapsed(), **data))


def enter(stage):
    start = read(OUT / "START.json")
    deadline = start["start_awake"] + start["hard_awake_seconds"] - CLOSEOUT_RESERVE

    def tick():
        if awake() >= deadline:
            raise TimeoutError(f"{stage} reached the awake-time closeout reserve")

    tick()
    checkpoint(f"{stage}_START", remaining_s=remaining(), eye_reads_before_stage=0)
    return tick


def freeze_config():
    path = OUT / "FREEZE.json"
    if path.exists():
        raise FileExistsError(path)
    layout, historical = geometry()
    local_code = sorted(str(script_path.relative_to(ROOT)) for module in tuple(sys.modules.values())
                        if (name := getattr(module, "__file__", None))
                        and (script_path := ROOT / name).parent == ROOT / "scripts"
                        and script_path.suffix == ".py")
    checkpoint(
        "FREEZE", status="FROZEN_BEFORE_CALIBRATION_AND_PILOT", model=MODEL,
        layout=layout, historical=historical, metadata_inputs=[pin(p) for p in GEOMETRY],
        code=[pin(p) for p in sorted(set(CODE) | set(local_code))], books=book_inputs(),
        python=sys.version, python_sat=version("python-sat"), workers=1,
        hypotheses={
            "H1": "One shared random 83-card reset. Common unit advance, 28 separated readers, "
                  "identity except the universally no-double space move of 8, 12 or 16 cards. "
                  "The descriptive companion has space size 8..16 and a second letter "
                  "with at least 20 uses and a 4..12-card move, as in step 2119.",
            "H0": "Corrected step 2119 conditional branch-local decks. Independently complete "
                  "each child reset permutation, fixing only that parent's already-emitted "
                  "prefix at the current split. Inherit the prefix actually realized by H0 "
                  "at every deeper split. Reject joint child draws with fork-clock collisions. "
                  "Keep the tree, reader bank, advance, moves, plaintext and each body's "
                  "multiplicity profile. The literal root prefix is paired with H1. "
                  "Later literal prefixes can differ from H1.",
        },
        source="Same step 2119 P donors, alphabet and four pinned public books. Independent "
               "prose redraws branch continuations. Template-related additionally imposes "
               "all 246 exact shifted ties from the 18 repaired windows. Both enforce the "
               "opening tree, no adjacent spaces and the 12-letter word bound. All cells "
               "balance EN/FI and alternate the two books within each language.",
        seed_rule="SHA256 first 128 bits with exact phase/cell/language/index labels. "
                  "sr2120-v1 domain for branch maps and shuffles, inserted as an additional "
                  "namespace into the reused sp2119-v1 key and fd2083-v1 source generators. "
                  "Audit, calibration, pilot and shuffles use disjoint label namespaces.",
        statistic={
            "primary": PRIMARY, "descriptive_horizons": [view(k) for k in HORIZONS if k is not None],
            "geometry": "36 cross-child leaf pairs at their first mismatch d. Compare clocks "
                        "strictly after d, out to their individual body ends (descriptors cap "
                        "each at d+16/32/64). Mask both sides of all repaired copy windows and "
                        "discard any endpoint on a glyph from the pair's common prefix [0,d).",
            "depth_groups": DEPTHS, "channels": dict(zip(CHANNELS, WEIGHTS, strict=True)),
            "lag_to_channel": {str(k): CHANNELS[v] for k, v in sorted(offsets(83).items())},
            "pair_weight": f"2^max(0,{AGE_MAX_SHIFT}-floor((t+u-2(d+1))/{AGE_BIN}))",
            "formula": "Per pair and channel, count age-weighted occurrences and opportunities. "
                       "Center occurrences by opportunities times the overlap of the two "
                       "eligible glyph frequency distributions. Pool signed channel-weighted "
                       "residuals over pairs and divide by total age times absolute channel "
                       "exposure. Report per 1,000 eligible weighted comparisons. Binary flags "
                       "and AUC use the once-rounded float of the exact rational score.",
            "design": "Clean shared trajectories forbid modular neighbor returns. At distance "
                      "two a uniformly separated bank occupies the target with conditional "
                      "probability 27/54. Approximate the same-token chance by .08, giving "
                      "relative lift ~.4 for distance two and ~5.6 for full-turn returns. "
                      "With the middle move touching 12/83 cards every ~6 clocks, retention "
                      "roughly halves over 24 clocks summed across the two arms. "
                      "Use the full body for two-sided 83-clock returns, with the fixed decay "
                      "to discount accumulated moves. Horizons and weights chosen by model "
                      "geometry and toy, before calibration or pilot.",
        },
        calibration=dict(n_per_kind_per_arm=CALIBRATION_DRAWS, n_h0_per_size=2 * CALIBRATION_DRAWS,
                         cut_rule="Per size, pool the two kinds and use ascending rank ceil(.90*n), "
                                  "1-based, on full/all H0. Flag scores strictly above the cutoff. "
                                  "The cutoff is fixed before Stage 1. Two-mover is descriptive.",
                         lr_quantile_edges_pct=QUANTILES),
        pilot=dict(n_per_arm_kind_hypothesis=PILOT_DRAWS, fallback_n=10,
                   fallback_if_remaining_below_s=480, min_auc=MIN_AUC, jointly_qualifying_sizes=2,
                   auc="Compare every H1 score with every H0 score in the pooled bilingual cell, "
                       "count ties as half; both AUC bars must hold at the same qualifying size.",
                   max_h0_flags_20=3, max_h0_flags_10=1, check_all_separator_cells=True,
                   max_shuffle_flags=2, n_shuffles=N_SHUFFLES,
                   shuffle_parent="First EN H1 plant in SEP12/template, index 00. "
                                  "Judge its shuffles at the SEP12 cutoff. Hold literal prefixes "
                                  "through each leaf's last mismatch. Uniform suffix permutations "
                                  "conditional on no doubles, preserving per-body glyph counts.",
                   best_descriptive_horizon="Largest mean pooled AUC across six Separator cells, "
                                            "including the primary; break ties by shorter horizon. "
                                            "This comparison does not alter the gate."),
        eye=dict(path=EYE, expected_sha256=EYE_PIN, raw_reads=1, require_frozen_pilot_pass=True,
                 prediction="Fresh masked unequal-clock returns, using the published geometry "
                            "and prior aggregate equal-clock counts as intake checks.",
                 shuffles=N_SHUFFLES, groups=GROUPS,
                 rangestat="Midrank percentile and inclusive plus-one tails. Mixture is equally "
                           "weighted over jointly qualifying sizes and both plaintext kinds.",
                 lr="Probability mass H1/H0 for the observed group's fixed calibration bin. "
                    "Bin edges are held-out H0 quantiles by size and group. Match the observed "
                    "bin within each size before pooling. Add 0.5 to both pooled counts, with "
                    "equal denominators in both arms.",
                 verdict="Shared favorable if pooled H0 upper tail <=.10, H1 in central 90%, "
                         "LR >=3 and shuffle upper tail <=.10. Branch-local favorable if pooled "
                         "H1 lower tail <=.10, H0 in central 90% and LR <=1/3. Otherwise unresolved."),
        allowed_eye_reads_before_stage2=0,
    )
    return read(path)


def verified_freeze():
    freeze = read(OUT / "FREEZE.json")
    assert freeze["status"] == "FROZEN_BEFORE_CALIBRATION_AND_PILOT"
    inputs = freeze["code"] + freeze["metadata_inputs"]
    inputs += [{key: row[key] for key in ("path", "bytes", "sha256")}
               for books in freeze["books"].values() for row in books]
    assert all(pin(item["path"]) == item for item in inputs)
    assert version("python-sat") == freeze["python_sat"]
    return freeze


def draws(freeze, phase, n, tick, settings=None):
    layout = freeze["layout"]
    books = load_books(freeze)
    factories = {kind: source_factory(layout, kind) for kind in KINDS}
    cohorts = (product(ARMS, KINDS, range(n)) if settings is None else settings)
    for arm, kind, i in cohorts:
        tick()
        language = ("en", "fi")[i % 2]
        book_id, corpus = books[language][i // 2 % 2]
        label = f"{phase}/{arm}/{kind}/{language}/{i:02}"
        plain, source = factories[kind].draw(corpus, f"{MODEL}/{label}", "P")
        packet = paired_sheet(layout, plain, arm, label, tick)
        meta = dict(label=label, language=language, book_id=book_id, source=source,
                    plaintext_sha256=sha(bytes(token for body in plain for token in body)),
                    move_sizes=packet["key"]["sizes"], branch_attempts=packet["branch_attempts"])
        yield f"{arm}/{kind}", meta, packet


def append(archive, **data):
    archive.write(json.dumps(data, separators=(",", ":")) + "\n")


def stage0():
    tick, cpu = enter("STAGE0_DESIGN"), process_time()
    old = diagnose()
    hand = toy()
    freeze = freeze_config()
    initial_path = OUT / "FREEZE_INITIAL.json"
    if initial_path.exists():
        initial = read(initial_path)
        ignored = {"code", "awake_s", "utc"}
        assert all(freeze[key] == initial[key] for key in freeze.keys() - ignored)
        changes = [new["path"] for new, old_pin in zip(freeze["code"], initial["code"], strict=True)
                   if new != old_pin]
        assert changes == ["scripts/sr2120_run.py"]
    layout = freeze["layout"]
    layout_check = []
    n_recount = 0
    settings = (("SEP8", "independent", 0), ("SEP12", "template", 1), ("SEP16", "independent", 1))
    archive_path = GEN / "audit_sheets.jsonl"
    with archive_path.open("x") as archive:
        for _, meta, packet in draws(freeze, "audit", 0, tick, settings):
            append(archive, meta=meta, **packet)
            checked = []
            for arm in ("shared", "separate"):
                rows = packet[arm]
                assert sum(map(len, rows)) == 1027
                if n_recount < 5:
                    assert measure(rows, layout) == recount(rows, layout)
                    n_recount += 1
                    checked.append(arm)
            layout_check.append(dict(meta=meta, round_trip_per_hypothesis=1027, zero_doubles=True,
                                     independent_recount=checked))
    assert n_recount == 5
    checkpoint("STAGE0_CHECKS", status="PASS", cpu_s=process_time() - cpu, eye_reads=0,
               freeze=receipt(OUT / "FREEZE.json"), diagnosis=old,
               initial_freeze=receipt(initial_path) if initial_path.exists() else None,
               diagnosis_inputs=[pin(ARCHIVE), pin(PROTOCOL), pin("results/sharedpost_2119_20261130/STAGE1.json")],
               toy=hand, known_key_checks=layout_check, recount_sheets=n_recount,
               archives=[receipt(archive_path)])


def quantile(values, percentage):
    assert 0 < percentage <= 100 and values
    return sorted(values)[(percentage * len(values) + 99) // 100 - 1]


def stage0_calibration():
    tick, cpu = enter("CALIBRATION"), process_time()
    precheck = read(OUT / "STAGE0_CHECKS.json")
    assert precheck["status"] == "PASS" and precheck["freeze"] == receipt(OUT / "FREEZE.json")
    freeze = verified_freeze()
    used = {item["meta"]["plaintext_sha256"] for item in precheck["known_key_checks"]}
    scores = {f"{size}/{kind}": [] for size, kind in product(ARMS, KINDS)}
    raw_path = GEN / "calibration_sheets.jsonl"
    with raw_path.open("x") as archive:
        for cell, meta, packet in draws(freeze, "calibration", CALIBRATION_DRAWS, tick):
            assert meta["plaintext_sha256"] not in used
            used.add(meta["plaintext_sha256"])
            result = compact(measure(packet["separate"], freeze["layout"]))
            scores[cell].append(dict(meta=meta, score=result))
            append(archive, meta=meta, **packet)
    edges = {}
    for size in ARMS:
        cohort = [row["score"][PRIMARY] for kind in KINDS for row in scores[f"{size}/{kind}"]]
        assert len(cohort) == 2 * CALIBRATION_DRAWS
        edges[size] = {group: {str(q): quantile([row[group] for row in cohort], q) for q in QUANTILES}
                       for group in GROUPS}
    cutoffs = {size: rows["all"]["90"] for size, rows in edges.items()}
    write("CALIBRATION_SCORES", scores, compact_json=True)
    checkpoint("STAGE0", status="PASS", eye_reads=0, calibration_cpu_s=process_time() - cpu,
               h0_sheets=2 * CALIBRATION_DRAWS * len(ARMS), cutoff_by_size=cutoffs,
               likelihood_edges=edges, freeze=receipt(OUT / "FREEZE.json"),
               checks=receipt(OUT / "STAGE0_CHECKS.json"),
               scores=receipt(OUT / "CALIBRATION_SCORES.json"), archive=receipt(raw_path))


def shuffle_bank(parent, layout, label, tick):
    forks = [row[:3] for row in layout["opening_pairs"]]
    ends = protected_ends(layout["lengths"], forks)
    for i in range(N_SHUFFLES):
        rows, attempts = shuffle(parent, ends, Random(seed(f"{label}/{i:02}")), tick)
        audit_basics(rows, layout["lengths"], forks)
        assert all(row[:end] == orig[:end] for row, orig, end in zip(rows, parent, ends, strict=True))
        yield dict(index=i, attempts=attempts, scores=compact(measure(rows, layout))), rows


def pilot_gate(cells, shuffles, cutoffs, n):
    results = {}
    for horizon in map(view, HORIZONS):
        one_view = {}
        for cell, rows in cells.items():
            cutoff = cutoffs[cell.split("/")[0]]
            outcomes = {}
            for group in GROUPS:
                h1, h0 = ([row[arm][horizon][group] for row in rows] for arm in ("shared", "separate"))
                assert len(h1) == len(h0) == n
                outcomes[group] = dict(auc=auc(h1, h0), shared_mean=sum(h1) / n, separate_mean=sum(h0) / n)
                if horizon == PRIMARY and group == "all":
                    outcomes[group].update(h1_flags=sum(x > cutoff for x in h1),
                                           h0_flags=sum(x > cutoff for x in h0))
            one_view[cell] = outcomes
        results[horizon] = one_view
    primary = results[PRIMARY]
    sep_cells = [f"{family}/{kind}" for family, kind in product(SEP, KINDS)]
    qualifying = [size for size in SEP if all(primary[f"{size}/{kind}"]["all"]["auc"] >= MIN_AUC[kind]
                                             for kind in KINDS)]
    null_limit = 3 * n // 20
    null_ok = all(primary[cell]["all"]["h0_flags"] <= null_limit for cell in sep_cells)
    assert len(shuffles) == N_SHUFFLES
    shuffle_flags = sum(row["scores"][PRIMARY]["all"] > cutoffs[SHUFFLE_CELL.split("/")[0]]
                        for row in shuffles)
    means = {h: sum(c[cname]["all"]["auc"] for cname in sep_cells) / len(sep_cells)
             for h, c in results.items()}
    return dict(summary=results, n_per_hypothesis=n, jointly_qualifying_sizes=qualifying,
                all_separator_null_cells_pass=null_ok, h0_flag_limit=null_limit,
                shuffle_flags=shuffle_flags, shuffle_pass=shuffle_flags <= 2,
                best_mean_auc_horizon=max(means, key=means.get), mean_separator_auc=means,
                passed=len(qualifying) >= 2 and null_ok and shuffle_flags <= 2)


def stage1():
    tick, cpu = enter("STAGE1"), process_time()
    n = PILOT_DRAWS if remaining() >= 480 else 10
    freeze = verified_freeze()
    cal = read(OUT / "STAGE0.json")
    assert cal["status"] == "PASS" and cal["freeze"] == receipt(OUT / "FREEZE.json")
    assert cal["scores"] == receipt(OUT / "CALIBRATION_SCORES.json")
    cal_scores = read(OUT / "CALIBRATION_SCORES.json")
    precheck = read(OUT / "STAGE0_CHECKS.json")
    assert cal["checks"] == receipt(OUT / "STAGE0_CHECKS.json")
    used = {row["meta"]["plaintext_sha256"] for group in cal_scores.values() for row in group}
    used.update(row["meta"]["plaintext_sha256"] for row in precheck["known_key_checks"])
    cells = {f"{size}/{kind}": [] for size, kind in product(ARMS, KINDS)}
    layout = freeze["layout"]
    raw_path = GEN / "pilot_sheets.jsonl"
    with raw_path.open("x") as archive:
        shuffles = []
        for cell, meta, packet in draws(freeze, "pilot", n, tick):
            assert meta["plaintext_sha256"] not in used
            used.add(meta["plaintext_sha256"])
            rows = cells[cell]
            rows.append(dict(meta=meta, **{hyp: compact(measure(packet[hyp], layout))
                                         for hyp in ("shared", "separate")}))
            append(archive, meta=meta, **packet)
            if cell == SHUFFLE_CELL and len(rows) == 1:
                for entry, shuffled in shuffle_bank(packet["shared"], layout, "pilot-shuffle", tick):
                    shuffles.append(entry)
                    append(archive, shuffle=entry, bodies=shuffled, parent=meta["label"])
    write("PILOT_SCORES", dict(cells=cells, shuffles=shuffles), compact_json=True)
    gate = pilot_gate(cells, shuffles, cal["cutoff_by_size"], n)
    checkpoint("STAGE1", status="PASS" if gate["passed"] else "UNPOWERED", eye_reads=0,
               cpu_s=process_time() - cpu, keyed_sheets=2 * len(cells) * n, shuffle_sheets=len(shuffles),
               calibration=receipt(OUT / "STAGE0.json"), scores=receipt(OUT / "PILOT_SCORES.json"),
               archive=receipt(raw_path), **gate)
    if not gate["passed"]:
        checkpoint("EYE_DISPOSITION", status="GATED_UNPOWERED", eye_reads=0, eye_shuffles=0,
                   readable_eye_text=False)


def bin_index(score, edges):
    return sum(score > edges[str(q)] for q in QUANTILES)


def compare(cells, observed, group, edges):
    scores = {"shared": [], "separate": []}
    hits = dict(shared=0, separate=0)
    for cell, rows in cells.items():
        size = cell.split("/")[0]
        one_edge_set = edges[size][group]
        observed_bin = bin_index(observed, one_edge_set)
        for hyp, sample in scores.items():
            values = [row[hyp][PRIMARY][group] for row in rows]
            sample.extend(values)
            hits[hyp] += sum(bin_index(score, one_edge_set) == observed_bin for score in values)
    return dict(shared=placement(scores["shared"], observed), separate=placement(scores["separate"], observed),
                matching_bin_hits=hits, lr=(hits["shared"] + .5) / (hits["separate"] + .5))


def verdict(placement):
    h1, h0 = placement["mixture"]["shared"], placement["mixture"]["separate"]
    lr = placement["mixture"]["lr"]
    if h0["upper"] <= .10 and min(h1["lower"], h1["upper"]) > .05 and lr >= 3 and placement["shuffles"]["upper"] <= .10:
        return "SHARED FAVORABLE"
    if h1["lower"] <= .10 and min(h0["lower"], h0["upper"]) > .05 and lr <= 1 / 3:
        return "BRANCH-LOCAL FAVORABLE"
    return "UNRESOLVED"


def stage2():
    pilot = read(OUT / "STAGE1.json")
    if pilot["status"] != "PASS":
        raise RuntimeError("The pilot did not authorize the Eye read")
    tick, cpu = enter("STAGE2"), process_time()
    freeze = verified_freeze()
    cal = read(OUT / "STAGE0.json")
    assert pilot["calibration"] == receipt(OUT / "STAGE0.json")
    assert cal["freeze"] == receipt(OUT / "FREEZE.json")
    assert pilot["scores"] == receipt(OUT / "PILOT_SCORES.json")
    scores = read(OUT / "PILOT_SCORES.json")
    gate = pilot_gate(scores["cells"], scores["shuffles"], cal["cutoff_by_size"], pilot["n_per_hypothesis"])
    assert gate["passed"] and all(pilot[key] == value for key, value in gate.items())
    qualifying = gate["jointly_qualifying_sizes"]
    layout = freeze["layout"]
    tick()
    with (OUT / "generated" / "eye_access.json").open("x") as marker:
        json.dump(dict(utc=now(), path=EYE, pilot=receipt(OUT / "STAGE1.json")), marker)
    raw = (ROOT / EYE).read_bytes()
    assert sha(raw) == EYE_PIN
    bodies = parse_eye(raw, layout["lengths"])
    intake = audit_eye(bodies, layout, freeze["historical"])
    observed = measure(bodies, layout, (None,))[PRIMARY]
    shuffles = [entry for entry, _ in shuffle_bank(bodies, layout, "eye-shuffle", tick)]
    placements = {}
    cells = scores["cells"]
    mixture = {cell: rows for cell, rows in cells.items() if cell.split("/")[0] in qualifying}
    for group in GROUPS:
        score = observed[group]["score"]
        edges = cal["likelihood_edges"]
        placements[group] = dict(mixture=compare(mixture, score, group, edges),
                                 cells={c: compare({c: rows}, score, group, edges) for c, rows in cells.items()},
                                 shuffles=placement([s["scores"][PRIMARY][group] for s in shuffles], score))
    checkpoint("STAGE2", status="SCORED", conclusion=verdict(placements["all"]), cpu_s=process_time() - cpu,
               qualifying_sizes=qualifying, eye_reads=1, eye_sha256=EYE_PIN, eye_shuffles=len(shuffles),
               readable_eye_text=False, intake=intake, observed=observed, placement=placements,
               shuffle_scores=shuffles, pilot=receipt(OUT / "STAGE1.json"),
               access=receipt(GEN / "eye_access.json"))


if __name__ == "__main__":
    stages = {"0": stage0, "calibrate": stage0_calibration, "1": stage1, "2": stage2}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    (GEN / "tmp").mkdir(parents=True, exist_ok=True)
    try:
        stages[args.stage]()
    except TimeoutError as error:
        checkpoint("TIMEOUT", stage=args.stage, reason=str(error))
        raise
