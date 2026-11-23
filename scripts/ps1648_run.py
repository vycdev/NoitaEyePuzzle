"""Build and score synthetic one-row practice pools with a sealed holdout."""

from collections import Counter
from hashlib import sha256
import itertools
import json
import os
from pathlib import Path
from random import Random
import re
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
import sys
from time import process_time
import unicodedata

from fm1577_common import LENGTHS, ROOT, awake, decrypt, draw_row, encrypt, read, utc, write
from ore1638_checks import legal_witness
import ore1638_run as recipe
from ore1638_search import CUTS, constraints, model_for, text_hash
from ps1648_selector import Profile, decide, train

WORK = ROOT / "generated/poolselect1648"
OUT = ROOT / "results/poolselect_1648_20261123"
HIST = ROOT / "results/cachedrowrepair_1642_20261122"
GIB = 1 << 30
CAP = 300
CLOCK = read(OUT / "START.json")
STOP = CLOCK["anchored_awake"] + CLOCK["cap_seconds"] - CLOCK["anchor_elapsed_seconds"]
MODELS = {lang: OUT / f"model_{lang}.ngram.gz" for lang in ("en", "fi")}
STOCK = recipe.ASSETS
ENV = dict(os.environ, TMPDIR=str(WORK), XDG_CACHE_HOME=str(WORK / "cache"),
           PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
           VECLIB_MAXIMUM_THREADS="1", MKL_NUM_THREADS="1")
TRAIN = {"en": (394, 4537, 7308), "fi": (11879, 13733, 47199, 13976)}
DEVELOP = {"en": ("en0", "en1", 74786, 74792), "fi": ("fi0", "fi1", 10480, 18704)}
TEST = {"en": (2524, 11371, 25876, 44587), "fi": (18393, 43564, 43322, 41626)}
MIRROR = {
    10480: "-8", 18704: "-8", 2524: "", 11371: "-0", 25876: "-8",
    44587: "-0", 18393: "-8", 43564: "-8", 43322: "-8", 41626: "-8",
    394: "-0", 4537: "", 7308: "-8", 11879: "-8", 13733: "-8", 47199: "-8", 13976: "-8",
}
CPU_START = process_time()


def stage(label):
    now = awake()
    stamp = dict(stage=label, utc=utc(), awake_seconds=CLOCK["cap_seconds"] - (STOP-now),
                 remaining_awake_seconds=STOP-now, controller_cpu_seconds=process_time()-CPU_START)
    with (OUT / "STAGES.jsonl").open("a") as stream:
        stream.write(json.dumps(stamp) + "\n")
    print(label, round(stamp["awake_seconds"], 3), flush=True)
    if now >= STOP:
        raise TimeoutError("Step 1648 hard awake cap")


def checked_free():
    free = disk_usage(WORK).free
    if free < 6 * GIB:
        raise RuntimeError(f"Launch requires 6 GiB free, saw {free} bytes")
    return free


def cpu_children():
    usage = getrusage(RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def own_child(tag, command, cap):
    stage(f"{tag} start")
    free = checked_free()
    start, cpu = awake(), cpu_children()
    deadline = min(start+cap, STOP-180)
    if deadline <= start:
        raise TimeoutError("Step 1648 closeout reserve reached")
    with (WORK / f"{tag}.log").open("wb") as log:
        try:
            run = subprocess.run(command(deadline), cwd=ROOT, env=ENV, stdout=log,
                                 stderr=subprocess.STDOUT, timeout=max(0.01, deadline-awake()))
        except subprocess.TimeoutExpired:
            reason = "watchdog"
        else:
            reason = None if run.returncode == 0 else f"exit {run.returncode}"
    receipt = dict(label=tag, cap_seconds=cap, free_disk_bytes=free, reaped=True,
                   awake_seconds=awake()-start, cpu_seconds=cpu_children()-cpu, error=reason)
    with (OUT / "CHILDREN.jsonl").open("a") as stream:
        stream.write(json.dumps(receipt) + "\n")
    stage(f"{tag} checkpoint")
    if reason:
        raise RuntimeError(f"{tag}: {reason}; see {tag}.log")
    return receipt


def source(work):
    if isinstance(work, str) or work >= 74786:
        name = work if isinstance(work, str) else f"PG{work}"
        ident = { "en0": 74791, "en1": 74793 }.get(work, work)
        titles = {"en0": "Round Robin", "en1": "What Happened to Tad",
                  "fi0": "Italialaisen tytär", "fi1": "Japanilainen kummitusjuttu",
                  74786: "Historic buildings", 74792: "Cuming's tour to the western country"}
        provider = {"fi0": "https://fi.wikisource.org/wiki/Italialaisen_tyt%C3%A4r",
                    "fi1": "https://fi.wikisource.org/wiki/Japanilainen_kummitusjuttu"}
        url = provider.get(work, f"https://www.gutenberg.org/ebooks/{ident}")
        return ROOT / f"generated/eg1279/books/{name}.txt", url, None, titles[work]
    digits = "/".join(str(work)[:-1])
    mirror = f"https://ftp.gwdg.de/pub/misc/gutenberg/{digits}/{work}/{work}{MIRROR[work]}.txt"
    return WORK / f"books/pg{work}.txt", f"https://www.gutenberg.org/ebooks/{work}", mirror, None


def work_text(work):
    path, url, mirror, title = source(work)
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("iso8859-1")
    author, declared = None, None
    if not isinstance(work, str):
        title = re.search(r"^Title:[ \t]*(.+)$", text, re.M)[1].strip()
        contributor = re.search(r"^(?:Author|Editor):[ \t]*(.+)$", text, re.M)
        author = contributor[1].strip() if contributor else None
        declared = re.search(r"^Language:[ \t]*(.+)$", text, re.M)[1].strip()
        start = re.search(r"^\*\*\* *START OF .*?\*\*\*", text, re.M | re.S).end()
        end = re.search(r"^\*\*\* *END OF ", text, re.M).start()
        text = text[start:end]
    normalized = unicodedata.normalize("NFKD", text.lower())
    unaccented = "".join(x for x in normalized if not unicodedata.combining(x))
    letters = bytes(26 if x == " " else ord(x)-97
                    for x in re.sub("[^a-z]+", " ", unaccented).strip())
    return letters, dict(work=work, title=title, author=author, language=declared,
                         catalog=url, fetch_url=mirror, raw=recipe.pin(path),
                         letters=len(letters), normalized_sha256=sha256(letters).hexdigest())


def train_models():
    stage("source provenance and model build start")
    registry = {}
    for name, works in (("training", TRAIN), ("development", DEVELOP), ("test", TEST)):
        registry[name] = {}
        for language, ids in works.items():
            items = [work_text(work) for work in ids]
            registry[name][language] = [meta for _, meta in items]
            expected = {"en": "english", "fi": "finnish"}[language]
            assert all((meta["language"] or expected).lower() == expected for _, meta in items)
            if name == "training":
                train([corpus for corpus, _ in items], MODELS[language])
    all_sources = [meta for group in registry.values() for lang in group.values() for meta in lang]
    for key in ("catalog", "normalized_sha256"):
        assert len({meta[key] for meta in all_sources}) == len(all_sources)
    write(OUT / "SOURCES.json", registry)
    stage("source provenance and model build checkpoint")


def prepare():
    stage("precheck start")
    for pin in read(HIST / "FREEZE.json")["language_assets"]:
        recipe.checked(pin, pin["path"], recipe.LANE1)
    train_models()
    for name, source_name in (("sweep", "ore1638_search"), ("replay", "ps1648_replay")):
        own_child(f"build-{name}", lambda _: ["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                  "-pedantic", "-dynamiclib", str(ROOT / f"scripts/{source_name}.cpp"),
                  "-o", str(WORK / f"{name}.dylib")], 45)
    stage("precheck checkpoint")


def make_pair(label, language, packet, seed, weak, null_seed, cohort):
    recipe.CONTROL_SEEDS = {label: null_seed}
    control, evidence = recipe.make_control(packet, weak, label)
    known_same = packet["crib"] == control["crib"]
    hist_same = [Counter(body[cut:]) for body, cut in zip(packet["ciphertext"], CUTS, strict=True)] == [
        Counter(body[cut:]) for body, cut in zip(control["ciphertext"], CUTS, strict=True)]
    crops_same = all(x[:cut] == y[:cut] for x, y, cut in zip(
        packet["ciphertext"], control["ciphertext"], CUTS, strict=True))
    assert known_same and hist_same and crops_same and sum(CUTS) == 840
    fixed = constraints(packet, seed["plaintext"], weak)
    shared = dict(language=language, key=recipe.key_only(seed), fixed=fixed, weak=weak)
    requests = {}
    for role, case in (("plant", packet), ("control", control)):
        path = paths(label, role)[0]
        if cohort in {"archive", "parity"}:
            # Step 1642's exact field order makes its request bytes comparable.
            write(path, dict(packet=case, key=shared["key"], fixed=fixed, weak=weak, language=language))
        else:
            write(path, dict(packet=case, **shared))
        requests[role] = dict(request=recipe.pin(path), ciphertext_sha256=recipe.json_sha(case["ciphertext"]))
    return dict(label=label, language=language, requests=requests, shuffle_seed=null_seed,
                shuffle=evidence, all_body_crop_and_multiset_verified=True)


def paths(label, role):
    return tuple(WORK / f"{label}-{role}-{tail}.json" for tail in ("input", "output"))


def parity():
    stage("1642 parity rebuild start")
    pins = read(HIST / "FREEZE.json")
    for spec in pins["sources"].values():
        recipe.checked(spec, spec["path"])
    recipe.SEEDS = {"en": pins["source_seed_attempts"]["en"][0]}
    packet, seed, _, weak, construction = recipe.pilot_plant("en", min(STOP-180, awake()+120))
    manifest = make_pair("parity-en", "en", packet, seed, weak, pins["control_seeds"]["en"], "parity")
    published = read(HIST / "PILOT_INPUTS.json")[0]
    assert construction == published["construction"]
    for role in ("plant", "control"):
        assert manifest["requests"][role]["request"]["sha256"] == published["inputs"][role]["packet"]["sha256"]
    run_pool("parity-en", "plant", "en")
    new = read(paths("parity-en", "plant")[1])
    compare = parity_pool("en_plant", new)
    write(OUT / "PARITY.json", dict(construction=construction, inputs=manifest, matching_pool=compare,
                                   replayed_bodies=new["independent_body_replays"],
                                   shuffled_order_invariant=new["pool_order_invariant"]))
    stage("1642 parity rebuild checkpoint")


def parity_pool(name, new):
    prior = read(HIST / f"SEAL_{name}.json")
    assert new["status"] == prior["status"] == "COMPLETE"
    assert new["sweep"] == prior["sweep"]
    for left, right in zip(new["native_streams"], prior["native_streams"], strict=True):
        assert (left["bytes"], left["sha256"]) == (right["bytes"], right["sha256"])
    assert new["stock_rule"] == prior["rule"]
    assert new["stock_sha256"] == prior["selected_text_sha256"]
    assert new["stock_top20"] == prior["pool"]
    return dict(matched_native_streams_and_counts=True, matched_stock_top20=True,
                distinct_texts=new["sweep"]["distinct_texts"], legal_keys=new["sweep"]["legal_keys"],
                hits_sha256=new["native_streams"][0]["sha256"])


def fresh_plant(language, work, seeds, deadline):
    corpus, meta = work_text(work)
    weak = recipe.PILOT_WEAK[language]
    cut = CUTS[weak]
    for seed in seeds:
        rng = Random(seed)
        for draw in range(1, 257):
            assert awake() < deadline
            windows = [rng.randrange(len(corpus)*j//9, len(corpus)*(j+1)//9-length)
                       for j, length in enumerate(LENGTHS)]
            text = [list(corpus[start:start + length]) for start, length in zip(windows, LENGTHS, strict=True)]
            used = set(itertools.chain.from_iterable(text))
            marker = next((x for x in recipe.MARKERS if x not in used), None)
            if marker is None:
                continue
            text[weak][cut-1] = marker
            packet = recipe.shape(text)
            try:
                truth = recipe.plant_key(text, packet["sites"], rng, deadline)
            except ValueError:
                continue
            packet["ciphertext"] = encrypt(text, truth["q"], truth["T"], packet["sites"])
            assert legal_witness(packet, truth) == 9
            for row_draw in range(1, 257):
                assert awake() < deadline
                row = draw_row(rng, 29, "W4")
                if row == truth["T"][marker]:
                    continue
                rows = truth["T"].copy()
                rows[marker] = row
                decoded = decrypt(packet["ciphertext"], truth["q"], rows, packet["sites"])
                if decoded is None or constraints(packet, decoded, weak) != constraints(packet, text, weak):
                    continue
                if decoded[weak][:cut] != text[weak][:cut]:
                    continue
                damage = sum(a != b for a, b in zip(decoded[weak], text[weak], strict=True))
                if damage < 18:
                    continue
                starting = dict(q=truth["q"], T=rows, plaintext=decoded)
                assert legal_witness(packet, starting) == 9
                return packet, truth, starting, weak, dict(
                    source_id=work, source_sha256=meta["raw"]["sha256"], seed=seed, source_draw=draw,
                    windows=windows, marker=marker, repair_row_draw=row_draw, seed_residuals=damage)
    raise ValueError(f"No eligible starting key for {language}, work {work}, with any declared seed")


def schedule(cohort):
    base, works = (16481000, DEVELOP) if cohort == "dev" else (16482000, TEST)
    return [dict(label=f"{cohort}-{language}{i}", language=language, work=work,
                 seeds=list(range(base + 100*j + 10*i, base + 100*j + 10*i + 8)),
                 shuffle_seed=base+500+100*j+i)
            for j, (language, ids) in enumerate(works.items()) for i, work in enumerate(ids)]


def generate(cohort):
    stage(f"{cohort} generation start")
    receipts = []
    for item in schedule(cohort):
        stage(f"{item['label']} generate")
        lang, label = item["language"], item["label"]
        packet, truth, key, weak, build = fresh_plant(lang, item["work"], item["seeds"], min(STOP-180, awake()+90))
        manifest = make_pair(label, lang, packet, key, weak, item["shuffle_seed"], cohort)
        path = WORK / "checker" / f"{label}.json"
        write(path, truth)
        receipts.append(manifest | dict(construction=build, checker=recipe.pin(path)))
        write(OUT / f"{cohort.upper()}_INPUTS.json", receipts)
    stage(f"{cohort} generation checkpoint")
    return receipts


def run_pool(label, role, language):
    request, output = paths(label, role)
    if output.exists():
        if read(output)["status"] != "COMPLETE":
            raise RuntimeError(f"Previously incomplete output {output.name}")
        return
    own_child(f"{label}-{role}", lambda deadline: [
        sys.executable, "-B", str(ROOT / "scripts/ps1648_worker.py"), str(request), str(output),
        str(STOCK), str(MODELS[language]), repr(deadline)
    ], CAP)
    if read(output)["status"] != "COMPLETE":
        raise TimeoutError(f"Pool cap reached for {label}, {role}")


def run_panel(cohort):
    stage(f"{cohort} pool panel start")
    for item in schedule(cohort):
        for role in ("plant", "control"):
            run_pool(item["label"], role, item["language"])
    stage(f"{cohort} pool panel checkpoint")


def panel_data(schedule_rows):
    return {item["label"]: {role: read(paths(item["label"], role)[1])
                            for role in ("plant", "control")} for item in schedule_rows}


def selection(row, order, reference, rule):
    data = row["model_profiles"][str(order)]
    raw = data["evidence"]
    profile = Profile(**raw, winner=0 if data["best"] is not None else None)
    pick, reason = decide(profile, reference, rule)
    return (data["best"] if pick is not None else None), reason


def references(data, label, language, order, additional=()):
    peers = [(name, item["control"]) for name, item in data.items()
             if name != label and name.split("-")[-1][:2] == language]
    peers += list(additional)
    return [(name, row["model_profiles"][str(order)]["evidence"]) for name, row in peers]


def seal_panel(items, data, rule, filename):
    sealed = {}
    order = rule["order"]
    for entry in items:
        label, language = entry["label"], entry["language"]
        refs = references(data, label, language, order)
        sealed[label] = dict(language=language, references=dict(refs), pool={})
        for role, row in data[label].items():
            selected, reason = selection(row, order, [ref for _, ref in refs], rule)
            highest = row["model_profiles"][str(order)]["best"]
            sealed[label]["pool"][role] = dict(
                native_streams=row["native_streams"], sweep=row["sweep"],
                independent_body_replays=row["independent_body_replays"],
                pool_order_invariant=row["pool_order_invariant"], timings=row["seconds"],
                evidence={k: v["evidence"] for k, v in row["model_profiles"].items()},
                highest_sha256=highest["sha256"] if highest else None,
                selected_sha256=selected["sha256"] if selected else None,
                selected_key=recipe.compact(selected["key"] if selected else None),
                reason=reason, stock_rule=row["stock_rule"], stock_sha256=row["stock_sha256"],
                stock_key=recipe.compact(row["stock_selected"]))
    write(OUT / filename, sealed)
    return sealed


def grade_panel(cohort, items, data, sealed):
    grades = {}
    for item in items:
        label = item["label"]
        packet = read(paths(label, "plant")[0])["packet"]
        truth = read(WORK / "checker" / f"{label}.json")
        assert item["checker"] == recipe.pin(WORK / "checker" / f"{label}.json")
        seed = recipe.make_certificate(packet, read(paths(label, "plant")[0])["key"])
        indices = set()
        truth_hash = text_hash(truth["plaintext"])
        fixed, weak = (read(paths(label, "plant")[0])[k] for k in ("fixed", "weak"))
        from ore1638_search import native_records
        for i, (_, _, line) in enumerate(native_records(paths(label, "plant")[1].with_suffix(".hits"), packet["n"])):
            if line == truth["plaintext"][weak]:
                assert text_hash([line if b == weak else body for b, body in enumerate(fixed)]) == truth_hash
                indices.add(i)
        assert len(indices) == 1
        pool = sealed[label]["pool"]
        winner = pool["plant"]["selected_key"]
        selected = recipe.make_certificate(packet, recipe.expand(winner, packet["n"])) if winner else None
        if selected:
            assert text_hash(selected["plaintext"]) == pool["plant"]["selected_sha256"]
        highest_sha = pool["plant"]["highest_sha256"]
        grades[label] = dict(
            language=item["language"], truth_sha256=truth_hash, exact_text_in_pool=True,
            new=recipe.grade(packet, truth, selected), stock=recipe.grade(packet, truth, data[label]["plant"]["stock_selected"]),
            seed=recipe.grade(packet, truth, seed),
            best_was_exact=highest_sha == truth_hash,
            null_pick=pool["control"]["selected_sha256"] is not None,
            stock_null_pick=pool["control"]["stock_sha256"] is not None,
            plant_reason=pool["plant"]["reason"], null_reason=pool["control"]["reason"])
    summary = {}
    for lang in ("en", "fi"):
        group = [row for row in grades.values() if row["language"] == lang]
        counts = dict()
        for name in ("new", "stock"):
            counts[name] = dict(
                picks=sum(row[name]["correct"] is not None for row in group),
                exact=sum(row[name]["correct"] == 1027 for row in group),
                qualified=sum(row[name]["passed"] for row in group),
                wrong=sum(row[name]["correct"] is not None and not row[name]["passed"] for row in group),
                null_picks=sum(row["null_pick" if name == "new" else "stock_null_pick"] for row in group))
        summary[lang] = counts
    passed = all(row["new"]["qualified"] >= 3 and not row["new"]["wrong"] and not row["new"]["null_picks"]
                 for row in summary.values())
    write(OUT / f"{cohort.upper()}_GRADES.json", dict(passed=passed, summary=summary, grades=grades))
    return passed


def inputs_match(receipts):
    for item in receipts:
        for role in ("plant", "control"):
            assert recipe.pin(paths(item["label"], role)[0]) == item["requests"][role]["request"]


def tune():
    stage("development tuning start")
    items = read(OUT / "DEV_INPUTS.json")
    inputs_match(items)
    data = panel_data(items)
    grades = {}
    for entry in items:
        label = entry["label"]
        packet = read(paths(label, "plant")[0])["packet"]
        truth = read(WORK / "checker" / f"{label}.json")
        grades[label] = {order: recipe.grade(packet, truth, item["best"]["key"] if item["best"] else None)
                         for order, item in data[label]["plant"]["model_profiles"].items()}

    grid = []
    for order, null_margin, min_lift, min_lead in itertools.product(
            (3, 4, 5), (0.0, 0.25, 0.50, 0.75, 1.0, 1.25, 1.5, 2.0),
            (0.0, 0.5, 1.0, 2.0, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5),
            (0.0, 0.03, 0.06)):
        rule = dict(order=order, null_margin=null_margin, min_lift=min_lift,
                    min_lead=min_lead, min_nulls=2, min_variable=4)
        counts = {lang: Counter() for lang in ("en", "fi")}
        for item in items:
            label, lang = item["label"], item["language"]
            refs = [ref for _, ref in references(data, label, lang, order)]
            plant = selection(data[label]["plant"], order, refs, rule)[0]
            control = selection(data[label]["control"], order, refs, rule)[0]
            grade = grades[label][str(order)]
            counts[lang].update(qualified=int(plant is not None and grade["passed"]),
                                exact=int(plant is not None and grade["correct"] == 1027),
                                wrong=int(plant is not None and not grade["passed"]),
                                null=int(control is not None))
        quality = (not any(c["wrong"] or c["null"] for c in counts.values()),
                   min(c["qualified"] for c in counts.values()), sum(c["qualified"] for c in counts.values()),
                   sum(c["exact"] for c in counts.values()), order,
                   -abs(null_margin - 1.0), -abs(min_lift - 3.5), -abs(min_lead - 0.03))
        grid.append((quality, rule, counts))
    quality, rule, _ = max(grid, key=lambda item: item[0])
    write(OUT / "TUNING.json", dict(
        grid_count=len(grid), chosen_quality=quality, chosen_rule=rule,
        grid=[dict(rule=r, counts=c) for _, r, c in grid],
        winner_accuracies={label: {order: grade["correct"] for order, grade in values.items()}
                           for label, values in grades.items()}))
    sealed = seal_panel(items, data, rule, "DEV_SEAL.json")
    grade_panel("dev", items, data, sealed)
    stage("development tuning checkpoint")
    return rule


def freeze(rule):
    stage("freeze start")
    names = ("ps1648_selector.py", "ps1648_worker.py", "ps1648_run.py", "ps1648_replay.cpp", "ps1648_checks.py",
             "ore1638_search.cpp", "ore1638_search.py", "ore1638_checks.py", "ore1638_run.py",
             "cr1642_worker.py", "fm1577_common.py", "lr1434_score.py", "pf1474_select.py")
    frozen = dict(utc=utc(), rule=rule, models=[recipe.pin(path) for path in MODELS.values()],
                  code=[recipe.pin(ROOT / "scripts" / name) for name in names],
                  native=[recipe.pin(WORK / f"{name}.dylib") for name in ("sweep", "replay")],
                  sources=recipe.pin(OUT / "SOURCES.json"), protocol=recipe.pin(OUT / "PLAN.md"),
                  stock_commitment=recipe.pin(HIST / "FREEZE.json"), development=recipe.pin(OUT / "DEV_GRADES.json"),
                  checks=recipe.pin(OUT / "CHECKS.json"),
                  test_schedule=schedule("test"), cuts=CUTS, per_pool_awake_cap_seconds=CAP,
                  hard_awake_cap_seconds=9000, workers=1, required_characters=1007,
                  required_per_language=3, allow_wrong_picks=0, allow_null_picks=0)
    write(OUT / "FREEZE.json", frozen)
    stage("freeze checkpoint")


def test():
    stage("frozen test start")
    frozen = read(OUT / "FREEZE.json")
    for spec in [*frozen["models"], *frozen["code"], *frozen["native"],
                 frozen["sources"], frozen["protocol"], frozen["stock_commitment"],
                 frozen["development"], frozen["checks"]]:
        recipe.checked(spec, spec["path"])
    assert frozen["test_schedule"] == schedule("test")
    for lang in TEST:
        for spec in read(OUT / "SOURCES.json")["test"][lang]:
            recipe.checked(spec["raw"], spec["raw"]["path"])
    items = generate("test") if not (OUT / "TEST_INPUTS.json").exists() else read(OUT / "TEST_INPUTS.json")
    assert len(items) == 8
    inputs_match(items)
    run_panel("test")
    data = panel_data(items)
    sealed = seal_panel(items, data, frozen["rule"], "TEST_SEAL.json")
    stage("frozen decisions sealed")
    passed = grade_panel("test", items, data, sealed)
    stage("frozen test checkpoint")
    return passed


def archive():
    stage("archived FI1 diagnostic start")
    assert (OUT / "TEST_GRADES.json").exists()
    pins = read(HIST / "FREEZE.json")
    committed = read(HIST / "FI1_INPUTS.json")
    path = pins["archive_ignored_pins"]["plant"]
    crop_pin = pins["archive_ignored_pins"]["prefix"]
    packet, crop = [read(recipe.checked(spec, spec["path"], recipe.LANE1)) for spec in (path, crop_pin)]
    assert crop["ciphertext"] == [line[:cut] for line, cut in zip(packet["ciphertext"], CUTS, strict=True)]
    assert crop["crib"] == [line[:cut] for line, cut in zip(packet["crib"], CUTS, strict=True)]
    key = recipe.expand(committed["seed_witness"], packet["n"])
    seed = recipe.make_certificate(packet, key)
    assert text_hash(seed["plaintext"]) == committed["seed_score"][0]["text_sha256"]
    weak = committed["control"]["weak_body_one_based"]-1
    manifest = make_pair("archive-fi", "fi", packet, seed, weak, pins["control_seeds"]["FI1"], "archive")
    for role in ("plant", "control"):
        assert manifest["requests"][role]["request"]["sha256"] == committed["inputs"][role]["packet"]["sha256"]
        run_pool("archive-fi", role, "fi")
    rule = read(OUT / "FREEZE.json")["rule"]
    archived = panel_data([dict(label="archive-fi")])["archive-fi"]
    test_controls = panel_data(schedule("test"))
    refs = references(test_controls, "archive-fi", "fi", rule["order"])
    sealed = {}
    for role, row in archived.items():
        parity_row = parity_pool(f"FI1_{role}", row)
        found, reason = selection(row, rule["order"], [ref for _, ref in refs], rule)
        sealed[role] = dict(selected_hash=found["sha256"] if found else None,
                            selected_key=recipe.compact(found["key"] if found else None),
                            highest= row["model_profiles"][str(rule["order"])]["evidence"],
                            reason=reason, stock_rule=row["stock_rule"], parity=parity_row,
                            independent_body_replays=row["independent_body_replays"],
                            order_invariant=row["pool_order_invariant"])
    write(OUT / "ARCHIVE_SEAL.json", dict(manifest=manifest, references=dict(refs), pairs=sealed))
    exact_hash = read(HIST / "SEAL_FI1_plant.json")["pool"][0]["text_sha256"]
    selected = sealed["plant"]["selected_hash"]
    exact = selected == exact_hash
    write(OUT / "ARCHIVE_GRADE.json", dict(
        picked=selected is not None, exact=exact, exact_replay_bodies=9 if exact else None,
        correct=1027 if exact else None, seed_correct_as_published=1007,
        expected_exact_hash=exact_hash, gate_credit=0))
    stage("archived FI1 diagnostic checkpoint")


if __name__ == "__main__":
    phase = sys.argv[1]
    if phase == "development":
        prepare()
        parity()
        (WORK / "checker").mkdir(exist_ok=True)
        generate("dev")
        run_panel("dev")
    elif phase == "tune":
        own_child("correctness-checks", lambda _: [sys.executable, "-B",
                  str(ROOT / "scripts/ps1648_checks.py"), str(OUT / "CHECKS.json")], 60)
        freeze(tune())
    elif phase == "test":
        test()
        archive()
    else:
        raise ValueError("Use development, tune, or test")
    stage(f"{phase} invocation done")
