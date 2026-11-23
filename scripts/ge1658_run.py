"""Check, freeze and run the one-worker Noita glyph-frequency comparison."""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json
import random
import re
from shutil import disk_usage
from statistics import median
import subprocess
import sys
from time import process_time
import unicodedata

from ge1658_core import (
    CARDS, DIRECTIONS, FAMILIES, METRICS, READERS, Measurements, Practice, awake,
    digest, eye_cipher, glyph_digest, read, source_corpus,
)

OUT = Path("results/glypheven_1658_20261123")
HISTORICAL = Path("results/easyplant360_1561_20261121")
SOURCE_MANIFESTS = [
    Path("results/tietrim360_1554_20261121/SOURCE_RESERVATION.json"),
    Path("results/tiecorrob360_1558_20261121/SOURCE_RESERVATION.json"),
]
AVOID_MANIFESTS = [Path("results") / name for name in (
    "poolselect_1648_20261123/SOURCES.json",
    "select770_1650_20261123/FRESH_FREEZE.json",
    "freshgate960_1605_20261122/SOURCES.json",  # 1650's already-opened arm
    "singleton770_1652_20261123/DEV_SOURCES.json",
    "singleton770_1652_20261123/TRIAL_SOURCES.json",
)]
PINS = [
    "scripts/ge1658_core.py", "scripts/ge1658_run.py", "scripts/cr1413_common.py",
    "scripts/cr1413_prepare.py", "scripts/cr1558_rules.py", "scripts/eg1279_common.py",
    "scripts/eg1279_priors.py", "scripts/eg1279_generator.py", "scripts/tq1283_common.py",
    "scripts/fm1577_common.py", "scripts/fm1577_plants.py", "scripts/gp1581_pack.py",
    "scripts/gp1581_runtime.py", "scripts/fg1605_pack.py", "scripts/wf1635_inputs.py",
    "results/eyegeom_1279_20261110/EYE_GEOMETRY.json",
    "results/editcells_1267_20261110/REPAIRED_CONTRACT.json",
    "results/tiecore_1310_20261111/EYE_S3.json", "results/readvote_1454_20261119/PROTOCOL.json",
]
LANGUAGES = ("en", "fi")
DISK_FLOOR = 6 * (1 << 30)
START = read(OUT / "START.json")
DEADLINE = START["awake_start"] + START["awake_cap_seconds"]


def save(name, data):
    path = OUT / f"{name}.json"
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    temp.replace(path)


def event(**fields):
    return dict(utc=datetime.now(timezone.utc).isoformat(),
                awake_seconds=awake() - START["awake_start"],
                free_bytes=disk_usage(OUT).free, **fields)


def guard(deadline=DEADLINE):
    if awake() >= deadline:
        raise TimeoutError("Measured awake deadline reached")
    if disk_usage(OUT).free < DISK_FLOOR:
        raise OSError("Less than 6 GiB free before stage or child")


def stage(label, work):
    guard()
    started, cpu = awake(), process_time()
    launch = event(status="RUNNING")
    save(label + "_START", launch)
    try:
        data = work(started)
    except Exception as exc:
        save(label, event(status="FAILED", problem=f"{type(exc).__name__}: {exc}",
                          stage_awake_seconds=awake() - started, cpu_seconds=process_time() - cpu))
        raise
    save(label, event(**data, stage_awake_seconds=awake() - started, cpu_seconds=process_time() - cpu))
    print(label, data["status"], flush=True)


def normalized(text):
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "", text)


def title_keys(node):
    if isinstance(node, list):
        return {title for row in node for title in title_keys(row)}
    if not isinstance(node, dict):
        return set()
    titles = [node.get("title"), *node.get("title_aliases", [])]
    return {normalized(title) for title in titles if isinstance(title, str)} | {
        title for child in node.values() for title in title_keys(child)}


def approved_books():
    blocked = set.union(*(title_keys(read(path)) for path in AVOID_MANIFESTS))
    books = {language: [] for language in LANGUAGES}
    for path in SOURCE_MANIFESTS:
        for book in read(path)["books"].values():
            spec = {name: book[name] for name in ("id", "title", "author", "language", "body")}
            if title_keys(book) & blocked:
                raise AssertionError(f"Work overlaps a blocked source manifest: {book['id']}")
            books[spec["language"]].append(spec)
    assert len({normalized(b["title"]) for arm in books.values() for b in arm}) == 8
    assert all(len(arm) == 4 for arm in books.values())
    return books


def controls(_started):
    practice = Practice()
    measurements = Measurements(practice.geometry)
    eye = eye_cipher()
    assert list(map(len, eye)) == practice.geometry["lengths"]
    assert set(x for row in eye for x in row) == set(range(CARDS))
    public = measurements.measure(eye)
    assert public["values"]["overall"] == read(HISTORICAL / "STAGE4.json")["eye"]["features"]["glyph_flatness"]

    def relabel(cipher, seed):
        before = measurements.measure(cipher)
        labels = random.Random(seed).sample(range(CARDS), CARDS)
        after = measurements.measure([[labels[g] for g in row] for row in cipher])
        assert before["values"] == after["values"] and before["details"] == after["details"]
        for row, alternate in zip(before["glyphs"],
                                  [after["glyphs"][labels[g]] for g in range(CARDS)], strict=True):
            assert row | {"glyph": labels[row["glyph"]]} == alternate

    for seed in range(16):
        relabel(eye, 1658010000 + seed)

    history = read(HISTORICAL / "STAGE4_CONTROLS_83.json")["rows"]
    books = {row["book"]["id"]: row["book"] for row in
             read(HISTORICAL / "STAGE0_INVENTORY.json")["plants"]}
    archived = {case["source"]: source_corpus(books[case["source"]]) for case in history}
    replays = []
    for case in history:
        guard()
        branch = random.Random(15610300000 + case["draw"]).randrange(len(practice.branches))
        assert branch == case["branch"]
        text, _ = practice.text(archived[case["source"]], case["seeds"]["text"], branch)
        cipher, key, _ = practice.key_and_cipher("L1249", text, case["seeds"]["key"], DEADLINE)
        practice.replay("L1249", text, cipher, key)
        value = measurements.measure(cipher)["values"]["overall"]
        cipher_hash = glyph_digest(cipher)
        assert value == case["features"]["glyph_flatness"]
        assert cipher_hash == case["ciphertext_sha256"]
        replays.append(dict(draw=case["draw"], flatness=value, ciphertext_sha256=cipher_hash))
    assert len(replays) == 40

    approved = approved_books()
    known = []
    for j, language in enumerate(LANGUAGES):
        book = approved[language][0]
        text, _ = practice.text(source_corpus(book), 1658010100 + j, 10 + j)
        for i, family in enumerate(FAMILIES):
            key_seed = 1658010200 + 10 * j + i
            cipher, key, trace = practice.key_and_cipher(family, text, key_seed, DEADLINE)
            practice.replay(family, text, cipher, key)
            relabel(cipher, key_seed)
            known.append(dict(family=family, language=language, source=book["id"],
                              text_seed=1658010100 + j, branch=10 + j, key_seed=key_seed,
                              ciphertext_sha256=glyph_digest(cipher), exact_bodies=9, **trace))
    return dict(status="PASS", cards=CARDS, readers=READERS, sizes=measurements.sizes, eye=public,
                exact_1561_replays=replays, known_key_replays=known, relabel_checks=16 + len(known))


def pin_protocol(main):
    guard()
    result = read(OUT / "STAGE1.json")
    assert result["status"] == "PASS"
    if main:
        pilot = read(OUT / "PILOT.json")
        assert pilot["status"] == "PASS"
        protocol = read(OUT / "PILOT_PROTOCOL.json")
        verify(protocol)
        protocol.update(stage="main", n_per_language_and_law=100, root=165830000000,
                        random_relabelling=dict(draws=9999, seed=165839999999),
                        pilot_sha256=digest(OUT / "PILOT.json"),
                        rejection="Same statistic Bonferroni p < .01 in both languages")
        name = "PROTOCOL"
    else:
        protocol = dict(
            stage="pilot", n_per_language_and_law=20, root=165820000000, cards=CARDS,
            reader_sites=READERS, laws=dict(
                L1249="1561 floor-reader sampler; identity row 0; even defect <= 2; no double for any reader successor",
                W4="1605 root_key with n=83; uniform <=4 moved sites conditioned on occurring successors",
                W5="1635 as replayed by 1641/1655, generalized to n=83; uniform <=5 sites conditioned on occurring successors and both width-five shapes exercised",
                free="1577 uniform independent per-letter perturbations after common advance; unconditioned"),
            source="1558 S3 P source and a uniform branch among the pinned 940 two-edit repairs",
            work_order="Four previously opened works per language, round-robin. Identical text and repair draws across laws per language and index, distinct key seeds.",
            seeds="base = root + 100000*language_index + 100*draw; text=base; branch=base+1; key=base+10+law_index",
            languages=LANGUAGES, law_order=FAMILIES, books=approved_books(),
            manifest_disjoint_check="Normalized title and title aliases against all listed manifests; canonical IDs use separate catalogs.",
            manifests={str(p): digest(p) for p in SOURCE_MANIFESTS + AVOID_MANIFESTS},
            primary=dict(
                overall="Normalized Simpson flatness, fixed denominator 1-1/83 over all 1,027 symbols",
                deduplicated="Same flatness after dropping shared opening duplicates (keep first body occurrence) and the directed second end of each nominal copy pair, taking the exclusion union",
                early_minus_late_collision="Early unbiased within-band same-glyph pair rate minus late; positions 1–30 vs 31-end",
                early_excess="Fraction of positive above-uniform count excess held by glyphs first appearing by position 30 in any body, minus their fraction of the 83 labels",
            ),
            tails=DIRECTIONS,
            pilot_rule="Same statistic and pair of laws in both languages: disjoint central 95% ranges in both languages or >=32/40 correct leave-one-paired-draw-out nearest-median predictions in both. Exact distance ties are misses.",
            rank_rule="Inclusive plus-one lower CDF; testing uses corresponding frozen inclusive one-sided tail with plus-one. Bonferroni over 4 laws x 4 statistics x 2 languages.",
            range_rule="Linear-interpolated central 95% (n-1 interpolation).",
            band_diagnostics="Descriptive only: opening then either copy-window end then remainder; rate of same-glyph ordered pairs anchored in band minus 1/83. Also raw early and late flatness.",
            pins={path: digest(path) for path in PINS},
            checks_sha256=digest(OUT / "STAGE1.json"),
            smallest_possible_main_bonferroni_p=32 / 101,
        )
        name = "PILOT_PROTOCOL"
    target = OUT / f"{name}.json"
    assert not target.exists(), target
    save(name, protocol)


def verify(protocol):
    assert all(digest(path) == sha for path, sha in protocol["pins"].items())
    assert all(digest(path) == sha for path, sha in protocol["manifests"].items())
    assert digest(OUT / "STAGE1.json") == protocol["checks_sha256"]
    assert protocol["cards"] == CARDS and protocol["reader_sites"] == READERS
    assert protocol["law_order"] == list(FAMILIES) and protocol["languages"] == list(LANGUAGES)
    assert tuple(protocol["primary"]) == METRICS and protocol["tails"] == DIRECTIONS


def quantile(values, probability):
    ordered = sorted(values)
    index = probability * (len(ordered) - 1)
    start = int(index)
    return ordered[start] + (ordered[min(start + 1, len(ordered) - 1)] - ordered[start]) * (index - start)


def interval(values):
    return [quantile(values, probability) for probability in (.025, .975)]


def grade(values, eye, tail, main):
    n = len(values)
    below = sum(v <= eye for v in values)
    above = sum(v >= eye for v in values)
    p = ((below if tail == "lower" else above) + 1) / (n + 1)
    result = dict(n=n, eye=eye, min=min(values), max=max(values), central95=interval(values),
                  median=median(values), below_or_equal=below, above_or_equal=above,
                  plus_one_percentile=(below + 1) / (n + 1))
    if main:
        result.update(tail=tail, p=p, corrected_p=min(1, 32 * p))
    return result


def compare(samples, summary):
    pairs = {}
    for a, b in combinations(FAMILIES, 2):
        for metric in METRICS:
            arms = {}
            for lang in LANGUAGES:
                left, right = ([d["values"][metric] for d in samples[lang][f]] for f in (a, b))
                a_interval, b_interval = (summary[lang][f][metric]["central95"] for f in (a, b))
                disjoint = a_interval[1] < b_interval[0] or b_interval[1] < a_interval[0]
                correct = 0
                for i, (x, y) in enumerate(zip(left, right, strict=True)):
                    m1 = median(left[:i] + left[i+1:])
                    m2 = median(right[:i] + right[i+1:])
                    correct += int(abs(x - m1) < abs(x - m2)) + int(abs(y - m2) < abs(y - m1))
                arms[lang] = dict(disjoint=disjoint, nearest_median_correct=correct, total=2 * len(left))
            passes = (all(row["disjoint"] for row in arms.values()) or
                      all(5 * row["nearest_median_correct"] >= 4 * row["total"] for row in arms.values()))
            pairs[f"{a}/{b}/{metric}"] = dict(arms, pass_both=passes)
    return pairs


def glyph_analysis(samples, public, settings):
    eye = [row["count"] for row in public["glyphs"]]
    early = [row["first"] < 30 for row in public["glyphs"]]
    observed = public["values"]["early_excess"]
    weights = sorted(max(0, c * CARDS - sum(eye)) for c in eye)
    k, total = sum(early), sum(weights)
    rng = random.Random(settings["seed"])
    null = [sum(rng.sample(weights, k)) / total - k / CARDS for _ in range(settings["draws"])]
    rows = []
    for glyph, row in enumerate(public["glyphs"]):
        comparisons = {}
        for lang, families in samples.items():
            for family, cell in families.items():
                counts = [g["count"] for sample in cell for g in sample["glyphs"]]
                conditional = [g["count"] for sample in cell for g in sample["glyphs"]
                               if (g["first"] < 30) == early[glyph]]
                comparisons[f"{family}/{lang}"] = dict(
                    marginal_glyph_upper_fraction=sum(c >= eye[glyph] for c in counts) / len(counts),
                    same_early_status_upper_fraction=sum(c >= eye[glyph] for c in conditional) / len(conditional),
                    plus_one_packet_max_p=(1 + sum(max(g["count"] for g in sample["glyphs"]) >= eye[glyph]
                                                   for sample in cell)) / (1 + len(cell)))
        rows.append(row | dict(compared_to=comparisons))
    return dict(eye_glyphs=rows, random_labelling=dict(
        early_threshold_one_based=30, early_labels=k, observed=observed,
        permuted_central95=interval(null), draws=len(null),
        upper_plus_one_p=(1 + sum(v >= observed for v in null)) / (1 + len(null)),
        note="Conditional random-label diagnostic; frequency itself affects first appearance. "
             "Compare early_excess against practice plants as well. No named glyph mapping."))


def draw(main, started):
    name = "PROTOCOL" if main else "PILOT_PROTOCOL"
    path = OUT / f"{name}.json"
    protocol = read(path)
    verify(protocol)
    if main:
        guard()
        with subprocess.Popen(["git", "show", f"HEAD:{path}"], stdout=subprocess.PIPE) as child:
            try:
                committed, _ = child.communicate(timeout=15)
            except subprocess.TimeoutExpired:
                child.kill()
                child.communicate()
                raise
        assert child.returncode == 0 and committed == path.read_bytes(), "Commit the main freeze first"
        assert protocol["pilot_sha256"] == digest(OUT / "PILOT.json")
    stop = DEADLINE if main else min(DEADLINE, started + 2400)
    practice = Practice()
    measure = Measurements(practice.geometry)
    public = read(OUT / "STAGE1.json")["eye"]
    samples, compact = {}, []
    for j, lang in enumerate(LANGUAGES):
        books = protocol["books"][lang]
        corpora = [source_corpus(book) for book in books]
        samples[lang] = {f: [] for f in FAMILIES}
        for i in range(protocol["n_per_language_and_law"]):
            slot = i % len(books)
            base = protocol["root"] + 100000 * j + 100 * i
            branch = random.Random(base + 1).randrange(len(practice.branches))
            text, _ = practice.text(corpora[slot], base, branch)
            for k, family in enumerate(FAMILIES):
                guard(stop)
                cipher, key, trace = practice.key_and_cipher(family, text, base + 10 + k, stop)
                practice.replay(family, text, cipher, key)
                measurement = measure.measure(cipher)
                samples[lang][family].append(measurement)
                compact.append(dict(language=lang, law=family, draw=i, text_seed=base,
                                    book=books[slot]["id"], branch=branch, key_seed=base + 10 + k,
                                    key_attempt=trace.get("key_attempt", 1), sha256=glyph_digest(cipher),
                                    repeats=sum(x == y for row in cipher for x, y in zip(row, row[1:])),
                                    **measurement["values"]))
    assert len({row["sha256"] for row in compact}) == len(compact)

    sample_file = OUT / ("MAIN_DRAWS.jsonl" if main else "PILOT_DRAWS.jsonl")
    with sample_file.open("w") as stream:
        stream.writelines(json.dumps(row, separators=(",", ":")) + "\n" for row in compact)
    summary, diagnostics = {}, {}
    for lang, families in samples.items():
        summary[lang], diagnostics[lang] = {}, {}
        for family, cell in families.items():
            summary[lang][family] = {m: grade([d["values"][m] for d in cell], public["values"][m],
                                                    DIRECTIONS[m], main) for m in METRICS}
            diagnostics[lang][family] = {
                k: grade([d["details"][k] for d in cell], public["details"][k], "lower", False)
                for k in ("early_flatness", "late_flatness")}
            diagnostics[lang][family]["band_anchor_collision_excess"] = {
                b: grade([d["details"]["band_anchor_collision_excess"][b] for d in cell], eye, "upper", False)
                for b, eye in public["details"]["band_anchor_collision_excess"].items()}
    result = dict(summary=summary, spatial_diagnostics=diagnostics,
                  protocol_sha256=digest(path), draws_sha256=digest(sample_file), draws=len(compact))
    if main:
        save("GLYPHS", glyph_analysis(samples, public, protocol["random_relabelling"]))
        rejected = {family: [m for m in METRICS if all(
            summary[lang][family][m]["corrected_p"] < .01 for lang in LANGUAGES)]
                    for family in FAMILIES}
        return result | dict(status="COMPLETE", rejected_both_languages=rejected)
    separation = compare(samples, summary)
    passed = [key for key, entry in separation.items() if entry["pass_both"]]
    return result | dict(status="PASS" if passed else "POWER_STOP", separates=passed, separation=separation)


if __name__ == "__main__":
    action, = sys.argv[1:]
    if action == "checks":
        stage("STAGE1", controls)
    elif action == "pilot-freeze":
        pin_protocol(main=False)
    elif action == "pilot":
        stage("PILOT", lambda started: draw(False, started))
    elif action == "main-freeze":
        pin_protocol(main=True)
    elif action == "main":
        stage("MAIN", lambda started: draw(True, started))
    else:
        raise ValueError(action)
