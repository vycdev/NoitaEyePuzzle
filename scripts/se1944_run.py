"""Run the preregistered Noita separator-window comparison."""

from collections import defaultdict
import csv
from hashlib import sha256
import json
import sys

from cz1759_model import prefix_lengths, signature_hits
from se1944_practice import PRACTICE, counts, framing, generate, intake
from se1944_runtime import (
    EYE_NULLS, EYE_PATH, LAWS, LENGTHS, N, NULLS_PER_PANEL, OUT, ROOT, TRIM,
    checkpoint, git, pin, read, seed, setup, start_stage, tick, write,
)
from se1944_stat import (
    FIT_BINARY, F_NAMES, METRICS, SQUARE_SPANS, build_fit, largest_component, measure,
    ratios, relabel, toy_tests,
)

EYE_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
FREEZE = OUT / "FREEZE.json"
PILOT_PATH = OUT / "PILOT.json"
CONFIRM_PATH = OUT / "CONFIRM.json"
SOURCE_FILES = sorted(ROOT.glob("scripts/se1944_*"))
BASELINES = ("L1249", "W4")


def auc(positive, negative):
    return sum((a > b) + (a == b) * 0.5 for a in positive for b in negative) / (
        len(positive) * len(negative))


def quantile(values, q):
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    base = int(position)
    return ordered[base] + (position - base) * (ordered[min(base + 1, len(ordered) - 1)] - ordered[base])


def empirical_percentile(value, values):
    present = [x for x in values if x is not None]
    if value is None or not present:
        return dict(n=len(present), percentile=None)
    return dict(n=len(present), percentile=100 * sum((x < value) + (x == value) * .5
                                                   for x in present) / len(present))


def inputs(half, end):
    if not PRACTICE.is_file():
        books = read(OUT / "SOURCES.json")["selected"]
        specs = read(FREEZE)["deck_seeds"]
        panels, _, _ = generate(end, books, specs=specs)
        write(PRACTICE, panels)
    assert pin(PRACTICE) == read(OUT / "STAGE0.json")["practice_untracked"]
    return [p for p in read(PRACTICE) if p["half"] == half]


def compact_counts(path, rows):
    pending = path.with_suffix(".json.tmp")
    pending.write_text("[\n" + ",\n".join(json.dumps(row, separators=(",", ":"), sort_keys=True)
                                          for row in rows) + "\n]\n")
    pending.replace(path)


def collect(half, end):
    law_rows, null_rows, receipt = defaultdict(list), defaultdict(list), []
    for p in inputs(half, end):
        tick(end)
        law, label, cipher = (p[k] for k in ("law", "label", "ciphertext"))
        windows = [tuple(w) for w in p["windows"]]
        assert windows == signature_hits(cipher)
        planted = measure(cipher, windows)
        null = [measure(relabel(cipher, seed(f"null/{label}/{i}")), windows)
                for i in range(NULLS_PER_PANEL)]
        law_rows[law].append(ratios(planted))
        null_rows[law].extend(map(ratios, null))
        receipt.append(dict(label=label, law=law, planted=planted, null=null))
    # Compact records contain integer counts only. Scores are derived on demand.
    path = OUT / f"{half.upper()}_COUNTS.json"
    compact_counts(path, receipt)
    return law_rows, null_rows, pin(path)


def reference(rows, key):
    return [row[key] for row in rows if row[key] is not None]


def rate(values, threshold):
    hits = sum(x >= threshold for x in values)
    return dict(hits=hits, n=len(values), rate=hits / len(values))


def rates(laws, nulls, metric, threshold=None):
    plants = {law: reference(laws[law], metric) for law in LAWS}
    controls = {law: reference(nulls[law], metric) for law in LAWS}
    pooled = [x for law in LAWS for x in controls[law]]
    if threshold is None:
        # Lowest cutoff allowing at most 10% flags in the pooled pilot null.
        # A cutoff above 1 can only be chosen if every attainable cutoff fails.
        candidates = sorted(set(pooled + [x for row in plants.values() for x in row] + [2.0]))
        threshold = next(value for value in candidates if rate(pooled, value)["rate"] <= 0.10)
    ranking = {law: auc(plants["Separator16"], plants[law]) for law in BASELINES}
    null_rate = rate(pooled, threshold)
    return dict(aucs=ranking, threshold=threshold, null=null_rate,
                null_by_source_law={law: rate(row, threshold) for law, row in controls.items()},
                laws={law: rate(row, threshold) for law, row in plants.items()},
                passed=min(ranking.values()) >= .85 and null_rate["rate"] <= .10)


def pilot(end):
    build_fit(end)
    toys = toy_tests()
    checkpoint("TOYS", status="PASS", binary=pin(FIT_BINARY), **toys)
    checkpoint("PILOT_METHOD", status="DECLARED_BEFORE_SCORES", code=[pin(p) for p in SOURCE_FILES],
               metrics=F_NAMES, auc_cutoff=.85, null_alarm_cutoff=.10,
               baselines=BASELINES, pilot_cases_per_law=20, nulls_per_case=NULLS_PER_PANEL)
    laws, nulls, scores = collect("pilot", end)
    stats = {metric: rates(laws, nulls, metric) for metric in F_NAMES}
    passing = [metric for metric, row in stats.items() if row["passed"]]
    selected = max(passing, key=lambda metric: (min(stats[metric]["aucs"].values()),
                                                sum(stats[metric]["aucs"].values()))) if passing else None
    tick(end)
    return checkpoint("PILOT", status="PASS" if selected else "UNPOWERED", selected=selected,
                      stats=stats, counts=scores, eye_raw_glyph_reads=0)


def freeze(end):
    prior = read(PILOT_PATH)
    selected = prior["selected"]
    books = read(OUT / "SOURCES.json")["selected"]
    fields = ("label", "law", "index", "book", "book_id", "half", "source_seed", "bank_seed", "move_seed")
    specs = [{k: p[k] for k in fields} for p in read(PRACTICE)]
    detection = read(OUT / "STAGE0.json")
    tick(end)
    return checkpoint("FREEZE", status="READY_FOR_PUSH" if selected else "UNPOWERED_STOP",
                      code=[pin(p) for p in SOURCE_FILES],
                      cohorts=dict(practice_per_law=40, pilot_per_law=20, confirm_per_law=20,
                                   practice_nulls_per_deck=NULLS_PER_PANEL, eye_nulls=EYE_NULLS),
                      public_sources=pin(OUT / "SOURCES.json"), source_ids={k: b["id"] for k, b in books.items()},
                      deck_seeds=specs, null_seeds=dict(
                          rule="uint64 big endian first 8 SHA256 bytes of SEPEYE1944/v1/null/<label>/<index>",
                          eye=[seed(f"null/eye/{i}") for i in range(EYE_NULLS)]),
                      prior=dict(archived_geometry=detection["archived_geometry"],
                                 detector=detection["detector"], trim=detection["trim"],
                                 frame=detection["frame"], side_square_reported_agreement=[0, 7]),
                      read_allowlist=[str(EYE_PATH.relative_to(ROOT))], period=N, end_trim=TRIM,
                      known_square_spans=SQUARE_SPANS, metric=selected,
                      thresholds={metric: row["threshold"] for metric, row in prior["stats"].items()},
                      statistic=dict(
                          trim="Strip four from each end of each frozen detector window.",
                          denominator="Unique aligned body-cell pairs. Attribute overlaps to the first sorted window.",
                          fixed="Single bijection p with p[b]-p[a]=t-s mod 83 for each compatible pair.",
                          free="Same bijection but a separate shift for every window, including zero.",
                          search="Exact on n<=7. At n=83 report certified achievable lower bounds from weighted modular union-find, rotation packing, swaps and modal shift updates. Fit routine identical across laws, nulls and target.",
                          null="Independent uniform label permutations per message; preserve each original detected span and its within-message equality structure. No detector reselection.",
                          extra="Commutation of forward map pairs, and every ordered sum of two signed shifts with a third target map. Repeated factor allowed. Separate exact historical +2/+1 square. Undefined diagnostics omitted from percentiles.",
                          zero_pairs="F scores zero when no trimmed pair is available.",
                          percentiles="Empirical midrank. Primary practice reference is the confirmation half. Quantiles use linear interpolation at (n-1)*q.",
                      ),
                      pilot_gate="AUC >= .85 for both comparisons to Separator16 and pooled null alarm <= .10. Lowest cutoff with enough null specificity, then maximize worse AUC, then summed AUC, then favour fixed.",
                      confirm_gate="One selected metric must repeat both AUC >= .85 and null alarm <= .10 at its unchanged pilot cutoff. Failure stops target access.",
                      decision=dict(
                          favourable="Selected observed F strictly greater than Separator16 q10 and both L1249 and W4 q95.",
                          rejection="Selected observed F strictly below Separator16 q05 and inside at least one baseline law's closed q05 to q95 band.",
                          unresolved="Any other outcome.",
                          odds="Held-out rates for the fixed favourable event. Report continuity-corrected likelihood ratios via (hits+.5)/(n+1), with no prior-odds assumption.",
                          release="Only on favourable, emit largest nontrivially connected component of the chosen statistic's witness, as relative glyph positions with no names.",
                          scope="One read only after pushed freeze and confirmation. Rederive 18 detector windows and exact raw/trimmed counts before statistics. Stop on unexplained mismatch. No Eye decoder or key recovery."),
                      pilot=pin(PILOT_PATH), input_reads=0)


def checked_freeze():
    frozen = read(FREEZE)
    assert frozen["metric"] is not None
    for item in frozen["code"]:
        assert pin(ROOT / item["path"]) == item
    published = read(OUT / "FREEZE_PUSHED.json")
    revision = published["commit"]
    branch = published["origin_at_check"]
    assert git("show", f"{revision}:{FREEZE.relative_to(ROOT)}") == FREEZE.read_bytes()
    git("merge-base", "--is-ancestor", revision, branch)
    return frozen


def confirm(end):
    frozen = checked_freeze()
    selected = frozen["metric"]
    if not FIT_BINARY.is_file():
        build_fit(end)
    laws, nulls, scores = collect("confirm", end)
    metrics = {name: rates(laws, nulls, name, frozen["thresholds"][name]) for name in F_NAMES}
    thresholds = {
        law: {key: quantile(reference(laws[law], selected), q)
              for key, q in (("q05", .05), ("q10", .10), ("q95", .95))}
        for law in LAWS
    }
    tick(end)
    return checkpoint("CONFIRM", status="PASS" if metrics[selected]["passed"] else "UNPOWERED",
                      selected=selected, stats=metrics, counts=scores, quantiles=thresholds,
                      eye_raw_glyph_reads=0)


def eye_bytes(payload):
    groups = {name: {} for name in EYE_NAMES}
    for row in csv.DictReader(payload.decode().splitlines()):
        name, index, glyph = row["message"], int(row["index"]), int(row["value"])
        assert 0 <= glyph < N and glyph == int(row["digits_base5"], 5)
        assert index not in groups[name]
        groups[name][index] = glyph
    assert all(set(group) == set(range(size + 1))
               for group, size in zip(groups.values(), LENGTHS, strict=True))
    return [[group[i] for i in range(1, size + 1)]
            for group, size in zip(groups.values(), LENGTHS, strict=True)]


def decision(value, bands):
    if value > favourable_cutoff(bands):
        return "Eye windows favour a shared-cycle law"
    if value < bands["Separator16"]["q05"] and any(
            bands[law]["q05"] <= value <= bands[law]["q95"] for law in BASELINES):
        return "Eye windows reject the separator law at this size"
    return "Unresolved"


def favourable_cutoff(bands):
    return max(bands["Separator16"]["q10"], *(bands[law]["q95"] for law in BASELINES))


def eye_stage(end):
    frozen = checked_freeze()
    confirmed = read(CONFIRM_PATH)
    assert confirmed["status"] == "PASS" and confirmed["selected"] == frozen["metric"]
    selected = frozen["metric"]
    assert not (OUT / "EYE_ACCESS.json").exists()
    assert not (OUT / "EYE.json").exists()
    frame, planned, expected = framing()

    checkpoint("EYE_ACCESS", status="ONE_FROZEN_READ_SCHEDULED", allowlist=frozen["read_allowlist"])
    payload = EYE_PATH.read_bytes()
    cipher = eye_bytes(payload)
    windows = signature_hits(cipher)
    assert windows == planned, dict(actual=windows, expected=planned)
    assert counts(windows) == expected
    assert prefix_lengths(cipher) == list(map(tuple, frame["opening_pairs"]))
    row, details = measure(cipher, windows, True)
    assert row["side_square"] == [0, 7], "Pre-registered historical square did not reproduce"
    null = []
    for draw_seed in frozen["null_seeds"]["eye"]:
        tick(end)
        null.append(measure(relabel(cipher, draw_seed), windows))
    null_path = OUT / "EYE_NULL_COUNTS.json"
    compact_counts(null_path, null)

    comparisons = defaultdict(list)
    for item in read(OUT / "CONFIRM_COUNTS.json"):
        comparisons[item["law"]].append(ratios(item["planted"]))
    comparisons["Null N"] = list(map(ratios, null))
    observed = ratios(row)
    percentiles = {metric: {law: empirical_percentile(observed[metric],
                                                      [value[metric] for value in values])
                            for law, values in comparisons.items()}
                   for metric in METRICS}
    pooled_practice = {law: list(comparisons[law]) for law in LAWS}
    for item in read(OUT / "PILOT_COUNTS.json"):
        pooled_practice[item["law"]].append(ratios(item["planted"]))
    pooled_percentiles = {metric: {law: empirical_percentile(observed[metric],
                                                             [row[metric] for row in values])
                                   for law, values in pooled_practice.items()}
                          for metric in METRICS}
    bands = confirmed["quantiles"]
    verdict = decision(observed[selected], bands)
    exploratory = verdict == "Eye windows favour a shared-cycle law"
    cutoff = favourable_cutoff(bands)
    chance = {}
    for name, values in comparisons.items():
        hits = sum(value[selected] > cutoff for value in values)
        chance[name] = dict(hits=hits, n=len(values), rate=hits / len(values),
                            corrected=(hits + .5) / (len(values) + 1))
    odds = {name: chance["Separator16"]["corrected"] / chance[name]["corrected"]
            for name in (*BASELINES, "Null N")}
    if exploratory:
        checkpoint("CANDIDATE_COMPONENT", status="EXPLORATORY", statistic=selected,
                   component=largest_component(details, selected))
    tick(end)
    return checkpoint("EYE", status="MEASURED", selected=selected, windows=windows,
                      counts=row, scores=observed, percentiles=percentiles,
                      pooled_practice_percentiles=pooled_percentiles,
                      decision=verdict, exploratory=exploratory, quantiles=bands,
                      favourable_rates=chance, implied_odds_multipliers=odds,
                      null_counts=pin(null_path), input=dict(path=frozen["read_allowlist"][0],
                                                             bytes=len(payload),
                                                             sha256=sha256(payload).hexdigest()),
                      key_fit=False, decoding=False, eye_raw_glyph_reads=1)


def main():
    setup()
    command = sys.argv[1]
    stages = {"intake": (0, intake), "pilot": (1, pilot), "freeze": (2, freeze),
              "confirm": (2, confirm), "eye": (3, eye_stage)}
    index, action = stages[command]
    existing = OUT / f"STAGE{index}_START.json"
    end = read(existing)["deadline_awake_seconds"] if existing.is_file() else start_stage(index)
    try:
        action(end)
    except Exception as error:
        checkpoint(f"{command.upper()}_ERROR", status="ERROR", error=repr(error))
        raise


if __name__ == "__main__":
    main()
