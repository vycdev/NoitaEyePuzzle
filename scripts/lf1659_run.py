"""Reproduce and test late-band glyph counts in nine-message Noita practice draws."""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import random
import re
from statistics import median
import subprocess
import sys
from time import process_time
import unicodedata

from ge1658_core import (
    CARDS, FAMILIES, READERS, Measurements, Practice, awake, digest, eye_cipher,
    flatness, glyph_digest, read, source_corpus,
)

OUT = Path("results/lateflat_1659_20261123")
PRIOR = Path("results/glypheven_1658_20261123")
LANGUAGES = ("en", "fi")
OPENED = Path("results/singleton770_1652_20261123/DEV_SOURCES.json")
START = read(OUT / "START.json")
DEADLINE = START["awake_start"] + START["awake_cap_seconds"]


def save(name, value):
    path = OUT / (name + ".json")
    temp = OUT / "generated" / (name + ".tmp")
    temp.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    temp.replace(path)


def clock():
    now = awake()
    if now >= DEADLINE:
        raise TimeoutError("Two-hour measured awake cap")
    return dict(utc=datetime.now(timezone.utc).isoformat(),
                awake_seconds=now - START["awake_start"])


def stage(name, work):
    start = clock()
    save(name + "_START", start)
    started_cpu = process_time()
    try:
        result = work()
    except Exception as exc:
        save(name, dict(status="STOP", reason=f"{type(exc).__name__}: {exc}", **start,
                        stage_cpu_seconds=process_time() - started_cpu))
        raise
    save(name, result | clock() | dict(
        started_utc=start["utc"], stage_awake_seconds=awake() - START["awake_start"] - start["awake_seconds"],
        stage_cpu_seconds=process_time() - started_cpu))
    print(name, result["status"], flush=True)


def verify(pins):
    for path, expected in pins.items():
        assert digest(path) == expected, f"Changed pinned input: {path}"


def load_body(book):
    path = Path(book["body"]["path"])
    assert path.stat().st_size == book["body"]["bytes"]
    assert digest(path) == book["body"]["sha256"]
    return source_corpus(book)


def load_prose(book):
    path = Path(book["raw"]["path"])
    raw = path.read_bytes()
    assert len(raw) == book["raw"]["bytes"] and sha256(raw).hexdigest() == book["raw"]["sha256"]
    try:
        original = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        original = raw.decode("iso8859-1")
    start = re.search(r"^\*\*\* *START OF .*?\*\*\*", original, re.M | re.S).end()
    end = re.search(r"^\*\*\* *END OF ", original, re.M).start()
    folded = unicodedata.normalize("NFKD", original[start:end].lower())
    unaccented = "".join(c for c in folded if not unicodedata.combining(c))
    normalized = re.sub("[^a-z]+", " ", unaccented).strip()
    letters = bytes(26 if c == " " else ord(c) - 97 for c in normalized)
    assert len(letters) == book["letters"] and sha256(letters).hexdigest() == book["normalized_sha256"]
    return letters


def title_key(title):
    folded = unicodedata.normalize("NFKD", title.lower())
    return re.sub("[^a-z0-9]+", "", "".join(c for c in folded if not unicodedata.combining(c)))


def bands(measure, cipher):
    return dict(
        late=flatness(measure.count(cipher, measure.late)),
        overall=flatness(measure.count(cipher, measure.positions)),
        opening_removed=flatness(measure.count(cipher, set(measure.positions) - measure.opening)),
        deduplicated=flatness(measure.count(cipher, measure.dedup)),
    )


def replay():
    prior_protocol = read(PRIOR / "PILOT_PROTOCOL.json")
    verify(prior_protocol["pins"])
    verify(prior_protocol["manifests"])
    practice = Practice()
    measure = Measurements(practice.geometry)
    eye = bands(measure, eye_cipher())
    past_eye = read(PRIOR / "STAGE1.json")["eye"]
    assert eye["late"] == past_eye["details"]["late_flatness"]
    assert eye["overall"] == past_eye["values"]["overall"]
    assert eye["deduplicated"] == past_eye["values"]["deduplicated"]
    assert f'{eye["late"]:.8f}' == "0.99824286"
    draw_path = PRIOR / "PILOT_DRAWS.jsonl"
    past = read(PRIOR / "PILOT.json")
    assert digest(draw_path) == past["draws_sha256"]
    books = {b["id"]: b for arm in prior_protocol["books"].values() for b in arm}
    corpora = {book_id: load_body(book) for book_id, book in books.items()}
    lower, totals, replays = Counter(), Counter(), Counter()
    known = []
    for line in draw_path.read_text().splitlines():
        clock()
        row = json.loads(line)
        language, family = row["language"], row["law"]
        assert books[row["book"]]["language"] == language
        assert random.Random(row["text_seed"] + 1).randrange(len(practice.branches)) == row["branch"]
        plaintext, _ = practice.text(corpora[row["book"]], row["text_seed"], row["branch"])
        cipher, key, trace = practice.key_and_cipher(family, plaintext, row["key_seed"], DEADLINE)
        assert glyph_digest(cipher) == row["sha256"], f'Glyph digest mismatch: {language}/{family}/{row["draw"]}'
        assert trace.get("key_attempt", 1) == row["key_attempt"]
        observed = measure.measure(cipher)
        assert all(row[name] == value for name, value in observed["values"].items())
        cell = language, family
        totals[cell] += 1
        lower[cell] += observed["details"]["late_flatness"] <= eye["late"]
        if not replays[cell]:
            practice.replay(family, plaintext, cipher, key)
            replays[cell] += 1
            known.append(dict(language=language, law=family, draw=row["draw"],
                              ciphertext_sha256=row["sha256"], exact_bodies=9))
    counts = {}
    for language in LANGUAGES:
        counts[language] = {}
        for family in FAMILIES:
            cell = language, family
            target = past["spatial_diagnostics"][language][family]["late_flatness"]
            assert totals[cell] == target["n"] == 20
            assert lower[cell] == target["below_or_equal"], f"Late count mismatch: {cell}"
            counts[language][family] = lower[cell]
    assert sum(totals.values()) == 160 and len(known) == 8
    return dict(status="PASS", eye=eye, late_cells=len(measure.late), sizes=measure.sizes,
                exact_draws=sum(totals.values()), draws_sha256=digest(draw_path),
                late_at_or_below_eye=counts, known_key_replays=known)


def seal_pins(paths):
    return {str(path): digest(path) for path in paths}


def committed(name):
    path = OUT / (name + ".json")
    frozen = subprocess.check_output(["git", "show", f"HEAD:{path}"], timeout=20)
    assert frozen == path.read_bytes(), f"Commit {path} before draws"
    protocol = json.loads(frozen)
    verify(protocol["pins"])
    return protocol


def freeze_confirmation():
    assert not (OUT / "PROTOCOL.json").exists()
    prior = read(PRIOR / "PILOT_PROTOCOL.json")
    assert digest(OPENED) == prior["manifests"][str(OPENED)]
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    previous = [book for language in LANGUAGES for book in prior["books"][language]]
    source_rows = read(OPENED)["sources"]
    books = {language: [] for language in LANGUAGES}
    for language in LANGUAGES:
        for index in range(2):
            label = f"dev-{language}{index}"
            book = source_rows[label]
            book_id = f'PG:{book["work"]}'
            assert all(book_id != p["id"] and title_key(book["title"]) != title_key(p["title"])
                       for p in previous)
            load_prose(book)
            books[language].append(dict(label=label, id=book_id, **book))
    pins = prior["pins"] | seal_pins([
        "scripts/lf1659_run.py", OPENED, PRIOR / "PILOT_PROTOCOL.json", OUT / "STAGE1.json", OUT / "START.json",
    ])
    return dict(
        status="FROZEN", cards=CARDS, readers=READERS, language_order=LANGUAGES, law_order=FAMILIES,
        laws=prior["laws"], draws_per_language_law=100, root=165920000000,
        source_manifest=str(OPENED), books=books,
        work_selection="The 1554 and 1558 reservations contain only the eight pilot works. Use the four "
                       "opened development books from the step 1652 DEV_SOURCES manifest, itself named "
                       "and pinned by the 1658 pilot. Check catalog IDs and NFKD alphanumeric titles.",
        source="1558 S3 P, exactly as 1658, uniformly select one of 940 two-edit repairs. "
               "Strip catalog boilerplate, fold to the same 27 symbols, retain spaces; alternate two works per language.",
        seeds="base = root + 100000*language_index + 100*draw; text=base; branch=base+1; "
              "key=base+10+law_index. Pair source draws across laws.",
        statistic="Normalized Simpson flatness (1 - sum(n_g^2)/N^2)/(1-1/83), "
                  "where n_g counts glyph g in positions 31 onward in each of nine bodies (N=757).",
        rank="Inclusive plus-one lower percentile: (1 + count(control <= Eye)) / (1 + n). "
             "The pooled rank is over the balanced collection of 800 draws.",
        pass_rule=dict(group_max=.05, min_groups=7, pooled_max=.02),
        descriptive_metrics=dict(overall="All 1027 cells",
            opening_removed="Drop every position in the shared openings, 151 cells",
            deduplicated="1658 comparison, drop only directed duplicate openings and second-window cells"),
        clock="One worker; combined 7200 seconds of CLOCK_UPTIME_RAW from START.json.",
        pins=pins,
    )


def rank(values, eye):
    count = sum(value <= eye for value in values)
    return dict(n=len(values), at_or_below=count, percentile=(1 + count) / (1 + len(values)),
                median=median(values), minimum=min(values), maximum=max(values))


def draw_seed(root, language, index):
    return root + 100000 * LANGUAGES.index(language) + 100 * index


def emit_draws(name, draws):
    path = OUT / (name + ".jsonl")
    path.write_text("".join(json.dumps(row, separators=(",", ":")) + "\n" for row in draws))
    return digest(path)


def confirmation():
    frozen = committed("PROTOCOL")
    practice = Practice()
    measure = Measurements(practice.geometry)
    eye = read(OUT / "STAGE1.json")["eye"]
    rows = []
    for language in frozen["language_order"]:
        books = frozen["books"][language]
        corpora = [load_prose(book) for book in books]
        for index in range(frozen["draws_per_language_law"]):
            clock()
            slot = index % len(books)
            base = draw_seed(frozen["root"], language, index)
            branch = random.Random(base + 1).randrange(len(practice.branches))
            plaintext, _ = practice.text(corpora[slot], base, branch)
            for k, law in enumerate(frozen["law_order"]):
                key_seed = base + 10 + k
                cipher, key, trace = practice.key_and_cipher(law, plaintext, key_seed, DEADLINE)
                practice.replay(law, plaintext, cipher, key)
                rows.append(dict(language=language, law=law, draw=index, book=books[slot]["id"], branch=branch,
                                 text_seed=base, key_seed=key_seed, key_attempt=trace.get("key_attempt", 1),
                                 ciphertext_sha256=glyph_digest(cipher), **bands(measure, cipher)))
    assert len({row["ciphertext_sha256"] for row in rows}) == len(rows) == 800
    groups = {language: {law: {
        metric: rank([r[metric] for r in rows if (r["language"], r["law"]) == (language, law)], reference)
        for metric, reference in eye.items()
    } for law in FAMILIES} for language in LANGUAGES}
    pooled = {metric: rank([r[metric] for r in rows], reference) for metric, reference in eye.items()}
    rule = frozen["pass_rule"]
    passed_groups = sum(group["late"]["percentile"] <= rule["group_max"]
                        for family in groups.values() for group in family.values())
    passed = passed_groups >= rule["min_groups"] and pooled["late"]["percentile"] <= rule["pooled_max"]
    return dict(status="PASS" if passed else "FAIL", eye=eye, groups=groups, pooled=pooled,
                passed_groups=passed_groups, total_draws=len(rows), exact_nine_body_round_trips=len(rows),
                protocol_sha256=digest(OUT / "PROTOCOL.json"), draws_sha256=emit_draws("STAGE2_DRAWS", rows))


if __name__ == "__main__":
    action, = sys.argv[1:]
    name, work = {"replay": ("STAGE1", replay),
                  "freeze": ("PROTOCOL", freeze_confirmation),
                  "confirm": ("STAGE2", confirmation)}[action]
    stage(name, work)
