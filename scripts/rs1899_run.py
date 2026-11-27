"""Run the bounded Noita row-sharing practice panel and its gated Eye reading."""

import argparse
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
from math import comb, factorial, log2
import json
import resource
import time
from unittest.mock import patch

import cc1886_run
import ce1888_practice
import es1884_rebuild
import nr1897_run
from ce1888_practice import make_key, project, split_found
from ce1888_score import charts_for
from el1774_model import proposal, universal_no_double
from es1884_load import LENGTHS, ROOT, digest, pin, read
from es1884_practice import merged, source_books
from fm1577_common import decrypt, encrypt, legal
from fs1883_geometry import forks
from fs1883_sources import make_pair, rng
from nj1775_model import bank
from nr1897_score import BAND, CUTOFF, chart_mask, relabel, score, shared_key
import rs1899_score as scores

OUT = ROOT / "results/rowshare_1899_20261127"
WORK = OUT / "generated"
START = read(OUT / "rs1899_START.json")
LOG = OUT / "rs1899_CLOCK.jsonl"
SEED = "rs1899/v1"
LANGUAGES = ("English", "Finnish")
CARDS = 83
ALPHABET = " abcdefghijklmnopqrstuvwxyz"
FOLD = str.maketrans("åäö", "aao")
DIAGNOSTIC_DECKS = 10
PILOT_DECKS = 10
CALIBRATION_DECKS = 16
DISTINCT = ("L1249", "W4", "free")
COMPARATORS = (*DISTINCT, scores.MATCHED)
PROTOCOL = OUT / "rs1899_PROTOCOL.md"
KEY_ATTEMPTS = 96
SOURCE_ATTEMPTS = 6


def cpu():
    stats = (resource.getrusage(kind) for kind in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))
    return sum(s.ru_utime + s.ru_stime for s in stats)


def past_cpu():
    if LOG.exists():
        return sum(json.loads(line).get("command_cpu_seconds", 0) for line in LOG.read_text().splitlines())
    return 0


PREVIOUS_CPU = past_cpu()
ANCHOR_GAP = (datetime.fromisoformat(START["anchor_utc"]) - datetime.fromisoformat(START["utc"])).total_seconds()
AWAKE_ORIGIN = START["anchor_uptime"] - ANCHOR_GAP
STAGE_START = time.clock_gettime(time.CLOCK_UPTIME_RAW)
STAGE_LIMITS = {"stage0": 1200, "stage1": 1800}


def clock():
    now = time.clock_gettime(time.CLOCK_UPTIME_RAW)
    return dict(utc=datetime.now(timezone.utc).isoformat(),
                awake_seconds=round(now - AWAKE_ORIGIN, 3),
                stage_awake_seconds=round(now - STAGE_START, 3),
                cpu_seconds=round(PREVIOUS_CPU + cpu(), 4))


def check():
    stamp = clock()
    if stamp["awake_seconds"] >= START["awake_cap_seconds"]:
        raise TimeoutError("Three-hour awake cap reached")
    if stamp["cpu_seconds"] >= START["cpu_cap_seconds"]:
        raise TimeoutError("3,000 CPU-second cap reached")
    return stamp


def checkpoint(event, complete=False, **details):
    row = dict(event=event, **check(), **details)
    if complete:
        row["command_cpu_seconds"] = round(cpu(), 5)
    with LOG.open("a") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(row, sort_keys=True), flush=True)


def artifact(name):
    return OUT / f"rs1899_{name}.json"


def write(name, obj):
    temporary = WORK / f"rs1899_{name}.json.tmp"
    temporary.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(artifact(name))


def stage0():
    checkpoint("stage0_start")
    with patch.multiple(nr1897_run, check=check, write=write,
                        checkpoint=lambda *args, **kwargs: None):
        nr1897_run.stage1()
    artifact("STAGE1").replace(artifact("STAGE0"))
    previous = nr1897_run.OUT / "nr1897_STAGE1.json"
    replay = read(artifact("STAGE0"))
    assert replay == read(previous)
    replay.update(historical_replay=pin(previous), ledger=pin(OUT / "rs1899_LEDGER.md"))
    write("STAGE0", replay)
    checkpoint("stage0_complete", complete=True, messages=12, exhaustive_pairs=92448, chart_cases=64)


def bit_budgets():
    choices = 1 + comb(CARDS, 2) + 2 * comb(CARDS, 3) + 9 * comb(CARDS, 4)
    bounds = {}
    for a in (27, 30):
        bounds[a] = {}
        for r in (4, 6, 8):
            onto = sum((-1) ** (r - j) * comb(r, j) * j ** a for j in range(r + 1))
            move_bits = log2(comb(choices, r) * onto)
            supplied = move_bits + log2(factorial(CARDS))
            withheld = supplied + log2(comb(CARDS - a - 1, a - 1) * factorial(a - 1))
            bounds[a][r] = dict(onto=onto, width_at_most_four=choices, move_bits=move_bits,
                                 supplied=supplied, withheld=withheld, fits=withheld <= 767)
    return bounds


def draw_key(family, label):
    if family in DISTINCT:
        key = make_key(family, label)
        return key, list(range(len(ALPHABET))), 1
    r = int(family.removeprefix("R"))
    if r == 4:
        return shared_key(label, len(ALPHABET))
    generator = rng(f"{label}/shared")
    reset = generator.sample(range(CARDS), CARDS)
    readers = bank("no-adjacent", generator.getrandbits(64), k=len(ALPHABET))
    for attempt in range(1, 257):
        assignment = [0, *generator.choices(range(r), k=len(ALPHABET) - 1)]
        if len(set(assignment)) != r:
            continue
        palette = [list(range(CARDS)), *(proposal("W4", 1, generator) for _ in range(r - 1))]
        if len({tuple(row) for row in palette}) != r:
            continue
        moves = [palette[k] for k in assignment]
        if all(universal_no_double(row, a, readers) for a, row in enumerate(moves)):
            return (reset, moves, readers), assignment, attempt
    raise RuntimeError(f"{family} move proposal exhausted")


def select_key(family, label, plain, pairs, windows, released, native):
    counts = Counter()
    for k in range(KEY_ATTEMPTS):
        check()
        key, assignment, proposals = draw_key(family, f"{label}/{family}/key/{k}")
        reset, moves, readers = key
        counts["key_draws"] += 1
        counts["move_proposals"] += proposals
        if len({tuple(row) for row in moves}) != len(set(assignment)):
            counts["row_collision"] += 1
            continue
        assert sorted(reset) == list(range(CARDS))
        assert len(set(readers)) == len(ALPHABET)
        assert all((r + 1) % CARDS not in readers for r in readers)
        law = family if family in DISTINCT else "W4"
        assert all(legal(row, a, readers, law, CARDS) and universal_no_double(row, a, readers)
                   for a, row in enumerate(moves))
        rows = encrypt(plain, *key)
        assert forks(rows) == pairs
        if charts_for(rows, windows, released) is None:
            counts["nonbijective_trim"] += 1
            continue
        if not split_found(native, rows):
            counts["missing_blind_split"] += 1
            continue
        decoded = decrypt(rows, *key)
        assert decoded == plain and encrypt(decoded, *key) == rows
        assert all(a != b for row in rows for a, b in zip(row, row[1:]))
        return (rows, assignment), dict(counts), k
    return None, dict(counts), None


def practice(phase, deck_count, arms, geometry, reserved, discarded):
    pairs, raw, windows, released = geometry
    with patch.object(es1884_rebuild, "WORK", WORK):
        native = es1884_rebuild.Detectors()
    with (patch.object(ce1888_practice, "ALPHABET", ALPHABET),
          patch.object(cc1886_run, "ALPHABET", ALPHABET)):
        for book, audit, _ in source_books(pairs):
            lang = audit["language"]
            book = replace(book, text=book.text.translate(FOLD),
                           forbidden=tuple(merged([*book.forbidden, *reserved[lang]])))
            for i in range(deck_count):
                for attempt in range(SOURCE_ATTEMPTS):
                    check()
                    label = f"{SEED}/{phase}/{lang}/{i}/source/{attempt}"
                    draws, used = make_pair(book, label, pairs)
                    passage = book.draw(rng(f"{label}/split-passage"), cc1886_run.LAST - cc1886_run.FIRST, used)
                    reserved[lang].extend(used)
                    book = replace(book, forbidden=tuple(merged([*book.forbidden, *used])))
                    form = ("FORM", "QUOTE")[i % 2]
                    text, _, edits, changed = project(draws[form][0], passage, label, raw)
                    assert forks(text) == pairs and tuple(map(len, text)) == LENGTHS
                    plain = [[ALPHABET.index(x) for x in row] for row in text]
                    selections = {}
                    metadata = {}
                    for family in arms:
                        selected, counts, key_index = select_key(family, label, plain, pairs, windows,
                                                                  released, native)
                        if selected is None:
                            discarded.append(dict(seed=label, arm=family, counts=counts, prior_arms=metadata))
                            break
                        rows, assignment = selected
                        metadata[family] = dict(counts=counts, key_index=key_index, glyph_sha256=digest(rows),
                                                row_class_sizes=sorted(Counter(assignment).values()))
                        selections[family] = selected
                    else:
                        yield (plain, selections, dict(language=lang, index=i, seed=label, edition=audit["book"],
                               form=form, source_ranges_sha256=digest(used), edited_clocks=edits,
                               projection_changes=changed, arms=metadata))
                        break
                else:
                    raise RuntimeError(f"Practice geometry exhausted for {phase} {lang} deck {i}")


def run_width(left, right, i, j, start, end, mask=()):
    seen = set()
    best = 0
    for p in range(start, end):
        if (i, p) in mask or (j, p) in mask or left[p] != right[p]:
            seen.clear()
            continue
        seen.add(left[p])
        best = max(best, len(seen))
    return best


def diagnose(plain, rows, classes, pairs, windows, released):
    """Separate equal updates, equal reads, and the 1897 masking cascade."""
    mask = chart_mask(rows, windows, released)
    records = []
    for i, j, fork in pairs:
        x, y = plain[i], plain[j]
        a, b = rows[i], rows[j]
        end = min(len(x), len(y))
        start = fork + 1
        same = classes[x[fork]] == classes[y[fork]]
        stop = start
        while stop < end and classes[x[stop]] == classes[y[stop]]:
            stop += 1
        band_end = min(start + BAND, end)
        record = dict(pair=[i, j, fork], same_row=same, following_class_run=stop - start,
                      following_class_run_24=min(stop, band_end) - start,
                      following_class_run_unmasked_24=sum((i, p) not in mask and (j, p) not in mask
                                                          for p in range(start, min(stop, band_end))))
        if same:
            synced_end = min(stop + 1, end)
            assert all((x[p] == y[p]) == (a[p] == b[p]) for p in range(start, synced_end))
            record.update(synced_clocks=synced_end - start,
                          synced_equal_reads=sum(a[p] == b[p] for p in range(start, synced_end)),
                          synced_width=run_width(a, b, i, j, start, synced_end),
                          synced_width_24=run_width(a, b, i, j, start, min(synced_end, band_end)),
                          synced_width_mask=run_width(a, b, i, j, start, min(synced_end, band_end), mask))
        record.update(body_width=run_width(a, b, i, j, start, end),
                      width_24=run_width(a, b, i, j, start, band_end),
                      width_mask=run_width(a, b, i, j, start, band_end, mask))
        records.append(record)
    old_value, _ = score(rows, pairs, windows, released)
    assert old_value == max(r["width_mask"] for r in records)
    return records


def diagnostic_totals(cases):
    totals = {}
    for lang in LANGUAGES:
        selected = [c for c in cases if c["language"] == lang]
        records = [r for c in selected for r in c["forks"]]
        same = [r for r in records if r["same_row"]]
        totals[lang] = dict(
            comparisons=len(records), same_row=len(same),
            following_class_run=dict(Counter(r["following_class_run"] for r in same)),
            class_clock_totals={k: sum(r[k] for r in same) for k in
                                ("following_class_run", "following_class_run_24", "following_class_run_unmasked_24")},
            synced_clocks=sum(r["synced_clocks"] for r in same),
            synced_equal_reads=sum(r["synced_equal_reads"] for r in same),
            synced_forks_ge4={k: sum(r[k] >= CUTOFF for r in same) for k in
                             ("synced_width", "synced_width_24", "synced_width_mask")},
            all_forks_ge4={k: sum(r[k] >= CUTOFF for r in records) for k in
                           ("body_width", "width_24", "width_mask")},
            all_decks_ge4={k: sum(max(r[k] for r in c["forks"]) >= CUTOFF for c in selected)
                           for k in ("body_width", "width_24", "width_mask")})
    return totals


def stage1():
    checkpoint("stage1_start")
    geometry = nr1897_run.geometry()
    pairs, _, windows, released = geometry
    reserved = {lang: [] for lang in LANGUAGES}
    discarded = []
    cases = []
    for plain, selections, metadata in practice("diagnostic", DIAGNOSTIC_DECKS, ("R4",),
                                                geometry, reserved, discarded):
        rows, classes = selections["R4"]
        cases.append(dict(metadata, forks=diagnose(plain, rows, classes, pairs, windows, released)))
    totals = diagnostic_totals(cases)
    write("STAGE1", dict(cases=cases, totals=totals, discarded=discarded,
                         reserved={k: merged(v) for k, v in reserved.items()}, eye_reads=0))
    checkpoint("stage1_complete", complete=True, totals=totals)


def matched_relabel(rows, pairs, windows, released, generator):
    null, _ = relabel(rows, pairs, generator, n=CARDS)
    for line, permuted in zip(rows, null, strict=True):
        rename = dict(zip(line, permuted, strict=True))
        assert len(set(rename.values())) == len(rename)
        assert all(rename[a] == b for a, b in zip(line, permuted, strict=True))
        assert all(a != b for a, b in zip(permuted, permuted[1:]))
    assert charts_for(null, windows, released) is not None
    return null


def panel(phase, count, shared, prior_reserved):
    geometry = nr1897_run.geometry()
    pairs, _, windows, released = geometry
    exposure = scores.Exposures(LENGTHS, pairs, windows, released)
    reserved = {k: list(map(tuple, v)) for k, v in prior_reserved.items()}
    discarded = []
    cases = []
    for _, selections, meta in practice(phase, count, (*shared, *DISTINCT), geometry, reserved, discarded):
        check()
        for arm, (rows, _) in selections.items():
            meta["arms"][arm]["counts_for_score"] = exposure.counts(rows)
        null = matched_relabel(selections["R4"][0], pairs, windows, released,
                               rng(f'{meta["seed"]}/row-relabel'))
        null_count = exposure.counts(null)
        assert null_count[2] == meta["arms"]["R4"]["counts_for_score"][2]
        meta["arms"][scores.MATCHED] = dict(counts_for_score=null_count, glyph_sha256=digest(null))
        cases.append(meta)
    return cases, {k: merged(v) for k, v in reserved.items()}, discarded


def practice_scores(cases, model):
    for case in cases:
        for result in case["arms"].values():
            result["scores"] = {name: scores.score(name, result["counts_for_score"], model)
                                for name in scores.SCORES}


def stage2():
    checkpoint("stage2_start")
    assert pin(PROTOCOL)["sha256"] == "1e85427e7987343a7d42ffc2e548417300c9a86d284d44462f616c3ac780b948"
    limits = bit_budgets()
    shared = [f"R{r}" for r, record in limits[len(ALPHABET)].items() if record["fits"]]
    assert shared == ["R4", "R6"]
    toy_checks = scores.toys()
    cases, reserved, discarded = panel("calibration", CALIBRATION_DECKS, shared,
                                       read(artifact("STAGE1"))["reserved"])
    arms = (*shared, *COMPARATORS)
    model = scores.fit({arm: [scores.features(case["arms"][arm]["counts_for_score"]) for case in cases]
                        for arm in arms})
    practice_scores(cases, model)
    cutoffs = {name: max(sorted(case["arms"][arm]["scores"][name] for case in cases)[-4]
                         for arm in COMPARATORS) for name in scores.SCORES}
    write("CALIBRATION", dict(cases=cases, discarded=discarded, reserved=reserved, eye_reads=0))
    write("STAGE2", dict(protocol=pin(PROTOCOL), score_code=pin(ROOT / "scripts/rs1899_score.py"),
                         calibration=pin(artifact("CALIBRATION")), score_order=scores.SCORES,
                         model=model, cutoff=cutoffs, shared=shared, bit_budgets=limits, toys=toy_checks,
                         calibration_decks_per_cell=CALIBRATION_DECKS, eye_reads=0))
    checkpoint("stage2_complete", complete=True, cutoffs=cutoffs, toy_checks=sum(toy_checks.values()),
               known_key_messages=len(cases) * (len(shared) + len(DISTINCT)) * len(LENGTHS))


def qualification(totals, shared):
    eligible = []
    for order, name in enumerate(scores.SCORES):
        rates = totals[name]
        if any(rates[lang][arm] > 1 for lang in LANGUAGES for arm in COMPARATORS):
            continue
        for r, arm in enumerate(shared):
            hits = [rates[lang][arm] for lang in LANGUAGES]
            powered = min(hits) >= 8
            if powered or max(hits) >= 5:
                priority = powered, min(hits), sum(hits), -order, -r
                eligible.append((priority, dict(statistic=name, arm=arm,
                                                qualification="powered" if powered else "exploratory")))
    eligible.sort(reverse=True)
    return [item for _, item in eligible]


def stage3():
    checkpoint("stage3_start")
    pre = read(artifact("STAGE2"))
    assert all(pin(pre[k]["path"]) == pre[k] for k in ("protocol", "score_code", "calibration"))
    cases, reserved, discarded = panel("pilot", PILOT_DECKS, pre["shared"],
                                       read(artifact("CALIBRATION"))["reserved"])
    practice_scores(cases, pre["model"])
    arms = (*pre["shared"], *COMPARATORS)
    totals = {name: {lang: {arm: sum(c["arms"][arm]["scores"][name] > pre["cutoff"][name]
                                    for c in cases if c["language"] == lang)
                            for arm in arms}
                     for lang in LANGUAGES} for name in scores.SCORES}
    candidates = qualification(totals, pre["shared"])
    assert len(cases) == len(LANGUAGES) * PILOT_DECKS
    write("PILOT", dict(cases=cases, discarded=discarded, reserved=reserved, totals=totals,
                        stage2=pin(artifact("STAGE2")), decks_per_cell=PILOT_DECKS, candidates=candidates,
                        eye_reads=0))
    checkpoint("stage3_complete", complete=True, totals=totals, candidates=candidates)


def closeout():
    checkpoint("closeout_start")
    pre, calibration, pilot = (read(artifact(name)) for name in ("STAGE2", "CALIBRATION", "PILOT"))
    assert pilot["stage2"] == pin(artifact("STAGE2"))
    assert pre["calibration"] == pin(artifact("CALIBRATION"))
    assert not pilot["candidates"] and not pilot["eye_reads"]
    for name in scores.SCORES:
        comparator_limits = []
        for arm in COMPARATORS:
            values = sorted((c["arms"][arm]["scores"][name] for c in calibration["cases"]), reverse=True)
            assert len(values) == CALIBRATION_DECKS * len(LANGUAGES)
            comparator_limits.append(values[3])
        assert max(comparator_limits) == pre["cutoff"][name]
        recount = {lang: Counter() for lang in LANGUAGES}
        for case in pilot["cases"]:
            for arm, evidence in case["arms"].items():
                value = scores.score(name, evidence["counts_for_score"], pre["model"])
                assert value == evidence["scores"][name]
                recount[case["language"]][arm] += int(value > pre["cutoff"][name])
        assert recount == pilot["totals"][name]
    assert qualification(pilot["totals"], pre["shared"]) == []

    # Check the long clock bands against the direct oracle, beyond the short toy windows.
    long_replays = 0
    for n in range(6, 11):
        plain = [[a, *[(b // 3 + a + (b % 7)) % 3 for b in range(81)]] for a in range(3)]
        reset = list(range(n))
        moves = [reset, reset, [1, 0, *range(2, n)]]
        sites = [0, 2, 4]
        rows = encrypt(plain, reset, moves, sites)
        assert decrypt(rows, reset, moves, sites) == plain
        pairs = forks(rows)
        windows = [dict(i=0, j=1, s=3, t=5, n=16), dict(i=0, j=1, s=32, t=34, n=15)]
        release = {(0, 41), (2, 63)}
        exposure = scores.Exposures((82, 82, 82), pairs, windows, release)
        actual = exposure.counts(rows)
        assert all(exposures > 0 for _, exposures in actual[0])
        assert actual == scores.brute_counts(rows, pairs, windows, release)
        long_replays += 1

    checkpoint("stage4_gated", reason="No score qualified in the practice pilot", eye_reads=0)
    removed = {}
    for name in ("eg1279_detect.dylib", "oc1251_fast.dylib"):
        build = WORK / name
        if build.exists():
            removed[name] = build.stat().st_size
            build.unlink()
    write("CLOSEOUT", dict(eye_reads=0, readable_eye_text=False, keys_fitted=0,
                           reported_scores=pilot["totals"], independent_long_toys=long_replays,
                           calibrated_cutoffs_recounted=True, pilot_recounted=True,
                           kept_ignored_bytes=sum(p.stat().st_size for p in WORK.iterdir() if p.is_file()),
                           deleted_helper_bytes=removed, clock=clock(), pilot=pin(artifact("PILOT"))))
    checkpoint("closeout_complete", complete=True, independent_long_toys=long_replays, removed=removed)


def main():
    stages = {"stage0": stage0, "stage1": stage1, "stage2": stage2, "stage3": stage3, "closeout": closeout}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=stages)
    stage = parser.parse_args().stage
    if stage == "stage0" and check()["awake_seconds"] >= STAGE_LIMITS[stage]:
        raise TimeoutError("Intake exceeded its 20-minute allocation")
    stages[stage]()
    if stage in STAGE_LIMITS and clock()["stage_awake_seconds"] >= STAGE_LIMITS[stage]:
        raise TimeoutError(f"{stage} exceeded its allocation")


if __name__ == "__main__":
    main()
