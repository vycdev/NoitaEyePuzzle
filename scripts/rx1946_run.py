"""Freeze, calibrate, and conditionally read the Noita recovery-event atlas."""

import argparse
from pathlib import Path
import subprocess
import sys

from ft1578_runtime import environment, pin, read, write
from rx1946_clock import begin, checkpoint, elapsed, tick
from rx1946_detector import FEATURES, OFFSETS, clock_bin, features, iid_false_rates, r_state_support
from rx1946_panels import FAMILY, LAWS, OUT, QS, ROOT, WORK, Panels, git, practice_key, seed, stage0, verify
import rx1946_detector as detector
import rx1946_score as scoring
import ra1941_intake as intake
from fm1577_common import encrypt

import numpy as np

FREEZE = OUT / "FREEZE.json"
PILOTS = ((360, 120, 20), (720, 240, 40))
MAX_MAIN = 1536 * 64
MAIN_SECONDS = 4500
MAX_BOOTSTRAP_BLOCKS = 128
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
# These are used solely for matched, descriptive masking after primary features
# have been counted. They have no path into fit, the pilot, or the main verdict.
FOCUS = (*( (*span, 0) for span in intake.FOCUS), *intake.SHIFTS)


def opportunities(panels):
    lengths = panels.frame["lengths"]
    result = [[0] * 4 for _ in panels.pairs]
    for row, (i, j, fork) in zip(result, panels.pairs, strict=True):
        for t in range(fork, min(lengths[i], lengths[j])):
            row[clock_bin(t)] += 1
    return np.array(result)


def registry():
    inputs = read(OUT / "STAGE0.json")
    panels = Panels()
    source_fields = ("scope", "index", "source_seed", "bank_seed", "move_seed")
    dep_paths = {entry["path"] for entry in inputs["pins"]}
    dep_paths.update(("scripts/ls1748_data.py", "scripts/jp1746_model.py",
                      "results/softties_1933_20261127/EYE.json",
                      "results/lowfloor_1929_20261127/FREEZE.json",
                      "results/softties_1933_20261127/TRIM_RULE.json",
                      "results/recoverafter_1941_20261127/STAGE0.json"))
    tests = detector.tests()
    tests["score_tests"] = scoring.tests()
    checkpoint("TOYS", **tests)
    rules = dict(
        status="FROZEN", version="rx1946-v1",
        exact_input_allowlist=[inputs["historical_input"]],
        inherited_input_pins=[pin(ROOT / path) for path in sorted(dep_paths)],
        code=[pin(path) for path in sorted((ROOT / "scripts").glob("rx1946_*.py"))],
        known_eye_inputs="Body lengths, first-glyph frame, all pair forks, and 18 archived copy "
                         "placements. Step 1941 slices were replayed for indexing only. No "
                         "unexamined Eye event count, profile or atlas has been computed.",
        lengths=panels.frame["lengths"], forks=panels.pairs,
        opening_tree=panels.frame["opening_tree"], copy_windows=panels.frame["planted_windows"],
        geometry=panels.geometry, books=panels.inputs, qs_eighths=QS, laws=LAWS, families=FAMILY,
        exact_w4="Use 1944/1774 exact-width-four W4. Step 1941 uses W(<=4) instead.",
        source_recipe="Reuse the 1944 component projection of all 18 planted copy intervals, "
                      "each copied from its lexicographically first cell. Use the middle half "
                      "of the four 1941 books, 27 symbols, and the exact 1944 opening tree. "
                      "At forks 2,5,9 refresh each child's prose suffix. At 20,24 first "
                      "child is the unchanged template and siblings mutate each subsequent "
                      "position with T(q) and a uniform different symbol. Force distinct "
                      "symbols among siblings at the fork. No observation-specific masks. "
                      "No filtering on doubles or score. Reuse same text and bank draw across laws.",
        seeds=dict(hash="Big-endian first 8 bytes of SHA256('rx1946-v1/' + label)",
                   scopes=["pilot1/{reference,cutoff,holdout}", "pilot2/{reference,cutoff,holdout}",
                           "main/{reference,cutoff,holdout}"],
                   fields=source_fields, scheme="Source and bank labels scope/index/text and "
                   "scope/index/bank. Moves scope/index/law/moves. Book=index%4 and q slot "
                   "(index//4 + index%4)%3. Bootstrap seed label main/bootstrap."),
        offsets=OFFSETS,
        detector=dict(coordinates="Zero-based body positions, half-open; right clock = left+offset.",
                      mask="Exclude first glyph as frame and require both aligned body positions "
                           "at or after the archived pair fork. A fork is first distinct body position.",
                      R="Two successive maximal literal agreement runs, each >=3, separated "
                        "by 1-8 positions all different. Count aligned and shifted separately.",
                      O="Maximal literal origin of >=3 and a distinct-offset maximal literal "
                        "destination of >=4 or an eligible relabelled window. Raw destination "
                        "start follows the exclusive origin end by 0-8 cells in both bodies. "
                        "One event per eligible origin/destination; exact wins duplicate raw start.",
                      relabelled="Use the 1929/1933 length >=24, forward/reverse consistent map, "
                                 ">=3 repeated positions, <=25% literal, left/right maximality "
                                 "and end trim of 4. Search only eligible pair diagonals. "
                                 "Pair-specific fork replaces the old message-wide cut. "
                                 "Report both trimmed and raw destination coordinates.",
                      L="Maximal literal origin >=4, with 20 subsequent cells available in each "
                        "body. No literal 3-cell span lying fully inside those two 20-cell "
                        "windows at any allowed offset. Right-censored origins are unscored.",
                      profile="Count literal matches at offset zero in body clocks 0-19, 20-39, "
                              "40-59, 60 through end, past the respective pair fork."),
        uniform_iid_false_run_expectation_upper_bounds=iid_false_rates(panels.pairs, panels.frame["lengths"]),
        predictive_score=dict(components=FEATURES, events="0 through 31, then 32+ per component",
                              profile_bin_widths=scoring.PROFILE_WIDTHS,
                              profile_opportunities=opportunities(panels).sum(axis=0).tolist(),
                              smoothing="(n_at_bin+0.5)/(n_q+0.5*K); K includes zero-hit bins",
                              combination="Sum log2 of component masses (composite). For a law "
                              "take max over q minus log2(number of configs in family). "
                              "L1249/W4 each have 3, Separator/Shared2 each have 6. "
                              "Correlated event and profile terms prevent Bayes factor interpretation."),
        pilot=dict(samples_per_law_ref_cutoff_holdout=PILOTS,
                   rank="Penalized best-q Separator16 score minus max of the two baseline scores.",
                   cutoff="Max of the two baseline 90th inverted-CDF percentiles from independent "
                          "cutoff decks. Flag strictly greater. Use half credit for tied ranks.",
                   gate="Held-out AUC >= .85 versus each baseline and false-alarm count <=10% "
                        "in each baseline separately. Retry once with fresh sizes doubled."),
        main=dict(reference_size=f"Target {MAIN_SECONDS}s by the slower seconds per paired "
                  "index across pilot reference and cutoff, rounded down to 1536. Min 1536, "
                  f"max {MAX_MAIN}, reserve 5400s stage cap including Eye run. Freeze actual "
                  "N in STAGE3_START before drawing any main inputs.",
                  bootstrap="600 multinomial resamples of 128 balanced matched source/bank "
                            "blocks; 2.5% and 97.5% percentiles of log2 ratios before exponentiation.",
                  profile="Inclusive central 95% marginal inverted-CDF intervals for each raw count "
                          "bin at each law's best-q config. Require all four for a qualifying law.",
                  verdict="CONFIRMED if either separator width's penalized ratio is >=20 to both, "
                          "both bootstrap lower limits >=5, and profile is inside its band. "
                          "Otherwise REFUTED if either baseline scores higher than both widths, "
                          "else EXPLORATORY.",
                  rates="Use 240 independent cutoff and 240 held-out decks per law. Report "
                        "cutoff flags and flags at or above the Eye rank separately for each "
                        "width. Smoothed hit/FAR ratio multiplies prior odds.",
                  attribution="At best-q configs report additive R/O/L/profile component contrasts. "
                              "Rebuild marginals after removing one pair or the four historical "
                              "slices and their two side offsets from both target and reference. "
                              "Attribute events with overlapping flanks (R), origin/destination "
                              "(O) or origin (L), and covered profile cells. Rescore q. "
                              "These descriptions do not enter the verdict.",
                  r_state="R lists both trailing-flank entry coordinates as candidate state ties. "
                          "Even a legal Separator16 key can yield R with unequal states. "
                          "Check actual state support on the synthetic decks by law.",
                  raw_eye_reads="One Stage 3 measurement after a passed pilot and sealed reference "
                                "sample. The Stage 0 historical-slice indexing read is separate.",
                  recovery_gate="No Eye key fitting or recovery trial. No recovery-gate credit."),
        execution=dict(max_processes=2, max_threads_per_process=1,
                       output_allowlist=["scripts/rx1946_*.py", str(OUT.relative_to(ROOT)),
                                         "notes/RECOVERATLAS_20261127.md", "notes/EYE_FACTS.md",
                                         "notes/pending/step1946_IDEAS_ROWS.md"],
                       python=sys.version.split()[0], numpy=np.__version__),
    )
    tick(read(OUT / "STAGE1_START.json")["deadline_awake_seconds"])
    checkpoint("FREEZE", **rules)
    checkpoint("STAGE1", status="FROZEN_AWAITING_PUSH", freeze=pin(FREEZE),
               eye_detector_runs=0)


def pushed():
    rules = read(FREEZE)
    for spec in (*rules["code"], *rules["inherited_input_pins"]):
        verify(spec)
    path = FREEZE.relative_to(ROOT)
    assert git("show", f"origin/main:{path}") == FREEZE.read_bytes(), "Freeze must be pushed first"
    for spec in rules["code"]:
        assert git("show", f'origin/main:{spec["path"]}') == (ROOT / spec["path"]).read_bytes()
    return git("log", "-1", "--format=%H", "origin/main", "--", path).decode().strip()


def generate_range(scope, first, stop, destination, end, focus=False):
    panels = Panels()
    counts = np.empty((stop - first, len(LAWS), 36, len(FEATURES)), dtype=np.uint16)
    masked = np.zeros((stop - first, len(LAWS), len(FEATURES)), dtype=np.uint16)
    states = np.empty((stop - first, len(LAWS), 2), dtype=np.uint16)
    for local, idx in enumerate(range(first, stop)):
        tick(end)
        book, q, source_seed, bank_seed = panels.specs(scope, idx)
        text = panels.source(book, q, source_seed)
        for column, law in enumerate(LAWS):
            key = practice_key(law, bank_seed, seed(f"{scope}/{idx}/{law}/moves"))
            cipher = encrypt(text, *key)
            rows, removals, _, events = features(cipher, panels.pairs, FOCUS if focus else ())
            counts[local, column] = rows
            if focus:
                masked[local, column] = np.sum(removals, axis=0)
            states[local, column] = r_state_support(text, key, panels.pairs, events)
    with destination.open("wb") as stream:
        np.savez(stream, counts=counts, masked=masked, states=states)


def generate(scope, n, end, *, focus=False):
    start = elapsed()
    file_a = WORK / (scope.replace("/", "_") + "_a.npz")
    file_b = WORK / (scope.replace("/", "_") + "_b.npz")
    log_path = WORK / (scope.replace("/", "_") + "_child.log")
    mid = n // 2
    args = [sys.executable, "-B", __file__, "worker", scope, str(mid), str(n), str(file_b),
            str(end)]
    if focus:
        args.append("--focus")
    with log_path.open("w") as log:
        child = subprocess.Popen(args, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    try:
        generate_range(scope, 0, mid, file_a, end, focus)
        timeout = max(1, end - elapsed())
        assert child.wait(timeout=timeout) == 0, log_path.read_text()
    finally:
        if child.poll() is None:
            child.terminate()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
    with np.load(file_a) as a, np.load(file_b) as b:
        arrays = {k: np.concatenate([a[k], b[k]]) for k in a.files}
    for path in (file_a, file_b, log_path):
        path.unlink()
    duration = elapsed() - start
    return arrays, dict(scope=scope, n_per_law=n, elapsed=round(duration, 3),
                        seconds_per_index=duration / n)


def pilot():
    release = pushed()
    end = begin(2, 1800)
    capacities = scoring.support(opportunities(Panels()).sum(axis=0))
    calls = []
    for attempt, (reference, nulls, test) in enumerate(PILOTS, 1):
        batches = {}
        for block, n in (("reference", reference), ("cutoff", nulls), ("holdout", test)):
            arrays, stamp = generate(f"pilot{attempt}/{block}", n, end)
            calls.append(stamp)
            batches[block] = arrays["counts"].sum(axis=2)
        model = scoring.fit(batches["reference"], capacities)
        fitted_ranks = scoring.deck_ranks(model, batches["cutoff"], LAWS)
        threshold = scoring.cutoff(fitted_ranks)
        ranks = scoring.deck_ranks(model, batches["holdout"], LAWS)
        aucs = {name: scoring.auc(ranks["Separator16"], ranks[name])
                for name in scoring.BASELINES}
        alarms = scoring.frequencies(ranks, threshold)
        passed = all(aucs[name] >= .85 and 10 * alarms[name]["flags"] <= test
                     for name in scoring.BASELINES)
        checkpoint(f"PILOT_ATTEMPT{attempt}", status="PASS" if passed else "FAIL", n=test,
                   freeze_commit=release, auc=aucs, alarm=alarms, cutoff=threshold,
                   cutoff_train_flags=scoring.frequencies(fitted_ranks, threshold),
                   rank_scores={k: v.tolist() for k, v in ranks.items()},
                   holdout_feature_counts=batches["holdout"].tolist(), calls=calls[-3:])
        if passed:
            break
    tick(end)
    checkpoint("STAGE2", status="PASS" if passed else "UNPOWERED_STOP",
               passing_attempt=attempt if passed else None, attempted=attempt,
               freeze_commit=release, generation=calls, eye_detector_runs=0)


def width_ranks(model, populations, width):
    contrasts = {}
    for col, law in enumerate(LAWS):
        scores = scoring.config_scores(model, populations[:, col], LAWS).max(axis=1)
        contrasts[law] = scores[LAWS.index(width)] - np.maximum(
            scores[LAWS.index("L1249")], scores[LAWS.index("W4")])
    return contrasts


def known_ratios(scores):
    return {width: {base: float(2**(scores[LAWS.index(width)] - scores[LAWS.index(base)]))
                    for base in scoring.BASELINES} for width in scoring.SEPARATORS}


def main_atlas():
    stage2 = read(OUT / "STAGE2.json")
    assert stage2["status"] == "PASS", "The two permitted pilot attempts did not release Stage 3"
    release = pushed()
    assert release == stage2["freeze_commit"]
    assert not (OUT / "EYE_OPEN.json").exists(), "Single Eye measurement already started"
    end = begin(3, 5400)
    rate = max(r["seconds_per_index"] for r in stage2["generation"]
               if not r["scope"].endswith("/holdout"))
    block = 12 * MAX_BOOTSTRAP_BLOCKS
    n = min(MAX_MAIN, max(block, int(MAIN_SECONDS / rate) // block * block))
    checkpoint("MAIN_SIZE", n_per_law=n, forecast_seconds=round(n * rate, 3), freeze_commit=release)

    arrays, reference = generate("main/reference", n, end, focus=True)
    cutoff_cases, cutoff_time = generate("main/cutoff", 240, end)
    holdout_cases, holdout_time = generate("main/holdout", 240, end)
    totals = arrays["counts"].sum(axis=2).astype(int)
    panels = Panels()
    opportunities_by_pair = opportunities(panels)
    capacities = scoring.support(opportunities_by_pair.sum(axis=0))
    model = scoring.fit(totals, capacities)
    checkpoint("REFERENCE", status="SEALED", reference=reference, cutoff=cutoff_time,
               holdout=holdout_time, packed_feature_sha256=__import__("hashlib").sha256(
                   arrays["counts"].tobytes()).hexdigest(),
               r_state_support=dict(zip(LAWS, arrays["states"].sum(axis=0).tolist(), strict=True)))
    tick(end)
    checkpoint("EYE_OPEN", status="STARTED", freeze_commit=release)
    bodies, source = intake.glyphs()
    assert source == read(FREEZE)["exact_input_allowlist"][0]
    pair_counts, focused, opp, events = features(bodies, panels.pairs, FOCUS)
    assert np.array_equal(opp, opportunities_by_pair)
    atlas = []
    for (i, j, fork), numbers, available, rows in zip(panels.pairs, pair_counts, opp, events, strict=True):
        for row in rows:
            if row["type"] == "R":
                t = row["after"][0]
                row["candidate_state_cells"] = [[NAMES[i], t], [NAMES[j], t + row["offset"]]]
        atlas.append(dict(pair=[NAMES[i], NAMES[j]], fork=fork,
                          counts=dict(zip(FEATURES, numbers, strict=True)),
                          profile_opportunities=available, events=rows))
    # Preserve the only measurement before attempting any statistical analysis.
    checkpoint("EYE_ATLAS", status="MEASURED", source=source, coordinates=read(FREEZE)["detector"],
               note="R cells are candidate state ties. A supplied-key Separator16 counterexample "
                    "shows that the R condition alone does not establish equal deck states.",
               pairs=atlas, aggregate_counts=np.sum(pair_counts, axis=0).tolist(),
               focus_counts=np.sum(focused, axis=0).tolist())
    wanted = np.sum(pair_counts, axis=0)
    config = scoring.config_scores(model, wanted, LAWS)
    q_best = config.argmax(axis=1)
    scores = config.max(axis=1)
    ratios = known_ratios(scores)
    boots = scoring.bootstrap(totals, wanted, capacities, LAWS, seed("main/bootstrap"))
    intervals = {}
    law_details = {}
    for k, law in enumerate(LAWS):
        band = scoring.predictive_bands(totals, k, q_best[k])
        law_details[law] = dict(log2_score=float(scores[k]), by_q=config[k].tolist(),
                                best_q=QS[q_best[k]] / 8, profile_band=band,
                                profile_inside=all(lo <= x <= hi for x, (lo, hi)
                                                   in zip(wanted[5:], band, strict=True)))
        if law in scoring.SEPARATORS:
            intervals[law] = {
                base: (2**np.quantile(boots[:, k] - boots[:, LAWS.index(base)], [.025, .975])).tolist()
                for base in scoring.BASELINES}
    confirmed = [law for law in scoring.SEPARATORS if law_details[law]["profile_inside"]
                 and all(ratios[law][base] >= 20 and intervals[law][base][0] >= 5
                         for base in scoring.BASELINES)]
    verdict = ("CONFIRMED" if confirmed else "REFUTED" if all(
        any(value < 1 for value in ratios[law].values()) for law in scoring.SEPARATORS)
        else "EXPLORATORY")

    rate_records, attribution = {}, {}
    chosen_components = scoring.components(model, wanted)[np.arange(len(LAWS)), q_best]
    masked_totals = totals - arrays["masked"]
    masked_wanted = wanted - np.sum(focused, axis=0)
    masked_model = scoring.fit(masked_totals, capacities)
    masked_scores = scoring.config_scores(masked_model, masked_wanted, LAWS).max(axis=1)
    pair_removals = {}
    for idx, row in enumerate(atlas):
        tick(end)
        sub_totals = totals - arrays["counts"][:, :, idx]
        sub_wanted = wanted - pair_counts[idx]
        sub_model = scoring.fit(sub_totals, capacities)
        sub_scores = scoring.config_scores(sub_model, sub_wanted, LAWS).max(axis=1)
        pair_removals["/".join(row["pair"])] = known_ratios(sub_scores)

    for law in scoring.SEPARATORS:
        ranks = width_ranks(model, holdout_cases["counts"].sum(axis=2), law)
        training = width_ranks(model, cutoff_cases["counts"].sum(axis=2), law)
        cutoff = scoring.cutoff(training)
        eye_rank = float(np.log2(min(ratios[law].values())))
        rarities = scoring.frequencies(ranks, eye_rank, inclusive=True)
        rate_records[law] = dict(cutoff=cutoff, fixed=scoring.frequencies(ranks, cutoff),
                                 eye_rank=eye_rank, eye_tail=rarities,
                                 implied_odds_multipliers={
            base: ((rarities[law]["flags"] + .5) / (rarities[law]["n"] + 1))
                  / ((rarities[base]["flags"] + .5) / (rarities[base]["n"] + 1))
            for base in scoring.BASELINES})
        k = LAWS.index(law)
        attribution[law] = {}
        for base in scoring.BASELINES:
            b = LAWS.index(base)
            vector = chosen_components[k] - chosen_components[b]
            attribution[law][base] = dict(
                log2_by_group={name: float(np.sum(vector[list(cols)]))
                               for name, cols in scoring.GROUPS.items()},
                relative_family_penalty_bits=float(scoring.penalties(LAWS)[b] -
                                                   scoring.penalties(LAWS)[k]))
    tick(end)
    checkpoint("STAGE3", status=verdict, confirmed=confirmed, laws=law_details,
               penalized_ratios=ratios, ratio_bootstrap_95=intervals,
               observed_profile=wanted[5:].tolist(), rate_records=rate_records,
               attribution=attribution, without_focus=known_ratios(masked_scores),
               without_one_pair=pair_removals, eye_detector_runs=1,
               eye_key_fits=0, eye_decode_attempts=0)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd in ("intake", "freeze", "pilot", "atlas"):
        sub.add_parser(cmd)
    worker = sub.add_parser("worker")
    worker.add_argument("scope")
    worker.add_argument("first", type=int)
    worker.add_argument("stop", type=int)
    worker.add_argument("destination", type=Path)
    worker.add_argument("end", type=float)
    worker.add_argument("--focus", action="store_true")
    args = parser.parse_args()
    environment(WORK / "tmp")
    if args.command == "intake":
        end = begin(0, 1500)
        result = stage0()
        tick(end)
        checkpoint("STAGE0", **result)
    elif args.command == "freeze":
        if not (OUT / "STAGE1_START.json").exists():
            begin(1, 2400)
        registry()
    elif args.command == "pilot":
        pilot()
    elif args.command == "atlas":
        main_atlas()
    else:
        assert args.destination.resolve().is_relative_to(WORK)
        generate_range(args.scope, args.first, args.stop, args.destination, args.end, args.focus)


if __name__ == "__main__":
    main()
