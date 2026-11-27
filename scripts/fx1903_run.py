"""Run the frozen paired-column practice gate and single Eye comparison."""

import argparse
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
import json
from pathlib import Path
import resource
import shutil
import subprocess
import time
from unittest.mock import patch

import cc1886_run
import ce1888_practice
from ce1888_score import charts_for, release_cells, trimmed_windows
from es1884_build import committed_rows
from es1884_load import LENGTHS, ROOT, digest, pin, read
from es1884_practice import AvailableBook, merged, source_books
from fm1577_common import decrypt, encrypt
from fs1883_geometry import forks
from fs1883_sources import make_pair, rng
from nr1897_score import checked_encode, relabel
from ts1875_sources import normalize

import fx1903_columns as column


OUT = ROOT / "results/freshangle_1903_20261127"
WORK = OUT / "generated"
PROTOCOL = OUT / "fx1903_PROTOCOL.md"
LOG = OUT / "fx1903_CLOCK.jsonl"
START = read(OUT / "fx1903_START.json")
PREVIOUS = [json.loads(line) for line in LOG.read_text().splitlines()]
PRIOR_CPU = sum(row.get("command_cpu_seconds", 0) for row in PREVIOUS)
UNMETERED_CPU_BOUND = sum(row.get("unmetered_cpu_upper_bound_seconds", 0) for row in PREVIOUS)
BUNDLE = ROOT / "results/chartcheck_1886_20261127/EYE_SUPPLY_R.json"
RECIPE = BUNDLE.with_name("RECIPE_R.json")
PARENT_1897 = ROOT / "results/narrowrule_1897_20261127/nr1897_PILOT.json"
PARENT_1899 = ROOT / "results/rowshare_1899_20261127/rs1899_PILOT.json"
PARENT_1888 = ROOT / "results/chartedge_1888_20261127/PILOT_CASES.json"
GLYPHS = ROOT / "data/derived/trigrams.csv"
SEED = "fx1903/v1"
PILOT_SEED = f"{SEED}/revised-source"
FINNISH_SOURCE = WORK / "fx1903_pg51673.txt"
FINNISH_SOURCE_URL = "https://gutenberg.pglaf.org/5/1/6/7/51673/51673-0.txt"
FINNISH_SHA256 = "4afa5809174729792d772ba2572528f32ac06be74f61240182790dc00f0ef879"
LANGUAGES = ("English", "Finnish")
ALPHABET = " abcdefghijklmnopqrstuvwxyz"
FOLD = str.maketrans("åäö", "aao")
PLANT = "Paired columns"
PHYSICAL = (PLANT, "L1249", "W4")
ARMS = (*PHYSICAL, "Row relabel")
PANEL = 10
SOURCE_ATTEMPTS = 10
KEY_ATTEMPTS = 128
EYE_DRAWS = 1999


def cpu():
    usage = (resource.getrusage(scope) for scope in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))
    return sum(u.ru_utime + u.ru_stime for u in usage)


def elapsed():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW) - START["awake_origin"]


def check(stage=None):
    now = elapsed()
    if (now >= START["awake_cap_seconds"]
            or PRIOR_CPU + UNMETERED_CPU_BOUND + cpu() >= START["cpu_cap_seconds"]):
        raise TimeoutError("Step 1903 reached its awake or CPU limit")
    if stage == 1:
        began = next(row["awake_seconds"] for row in PREVIOUS if row["event"] == "stage1_start")
        if now - began >= 2700:
            raise TimeoutError("Stage 1 reached its 45-minute limit")
    if shutil.disk_usage(ROOT).free < START["min_free_bytes"]:
        raise RuntimeError("Free disk fell below 6 GiB")


def event(name, complete=False, **details):
    row = dict(event=name, utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(elapsed(), 3),
               cpu_seconds=round(PRIOR_CPU + cpu(), 5), **details)
    if UNMETERED_CPU_BOUND:
        row["cpu_upper_bound_seconds"] = round(row["cpu_seconds"] + UNMETERED_CPU_BOUND, 5)
    if complete:
        row["command_cpu_seconds"] = round(cpu(), 5)
    with LOG.open("a") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(row, sort_keys=True), flush=True)


def artifact(name):
    return OUT / f"fx1903_{name}.json"


def write(name, value):
    tmp = WORK / f"fx1903_{name}.tmp"
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    tmp.replace(artifact(name))


def geometry():
    bundle = read(BUNDLE)
    assert read(RECIPE)["repaired_bundle"] == pin(BUNDLE)
    header = bundle["header"]
    assert tuple(header["lengths"]) == LENGTHS
    pairs = [tuple(p) for p in header["opening_pairs"]]
    raw = bundle["windows"]
    windows = trimmed_windows(bundle)
    assert len(pairs) == 36 and len(raw) == len(windows) == 18
    return pairs, raw, windows, release_cells(bundle), header["receipts"]["glyphs"]


def stage1():
    check(1)
    tiny = {}
    for n in range(6, 11):
        check(1)
        period = n // 2
        # Exhaust every occupancy mask for each of two labels across two bodies.
        for first in range(1 << period):
            for second in range(1 << period):
                rows = [[label if mask & (1 << i) else 2 + (i + label * period) % (n - 2)
                         for i in range(period)] for label, mask in enumerate((first, second))]
                assert column.score(column.clashes(rows, period)) == column.brute_score(rows, period)
        for k in range(100):
            generator = rng(f"{SEED}/toy/{n}/{k}")
            rows = [generator.choices(range(n), k=generator.randint(0, 4 * n)) for _ in range(3)]
            assert column.score(column.clashes(rows, period)) == column.brute_score(rows, period)
            assert (len(column.witness(rows, period)) == 2) == (column.brute_score(rows, period) > 0)
        tiny[n] = (1 << (2 * period)) + 100

    counts = Counter()
    for n in (7, 9, 83):
        period = n // 2
        alphabet = min(27, period // 2 * 2 + 1)
        lengths = LENGTHS if n == 83 else (18, 21, 30)
        for k in range(12):
            generator = rng(f"{SEED}/roundtrip/{n}/{k}")
            plain = [generator.choices(range(alphabet), k=width) for width in lengths]
            known = column.key(generator, alphabet - 1, period, alphabet)
            rows = column.encode(plain, *known)
            column.verify(plain, rows, *known)
            assert column.score(column.clashes(rows, period)) == 0
            if n == 83:
                for law in PHYSICAL[1:]:
                    with patch.object(ce1888_practice, "ALPHABET", ALPHABET):
                        known = ce1888_practice.make_key(law, f"{SEED}/roundtrip/{law}/{k}")
                    rows = checked_encode(plain, known, law)
                    assert column.score(column.clashes(rows)) == column.brute_score(rows, period)
            counts[n] += len(plain)
    stats = dict(toy_checks=tiny, column_roundtrip_messages=counts, distinct_roundtrip_messages=216,
                 bit_bound=column.key_bits(), geometry=pin(BUNDLE), recipe=pin(RECIPE), eye_reads=0)
    check(1)
    write("STAGE1", stats)
    event("stage1_complete", complete=True, toy_checks=sum(tiny.values()),
          roundtrip_messages=sum(counts.values()) + 216)


def source_with_split(book, label, pairs):
    forms, used = make_pair(book, label, pairs)
    passage = book.draw(rng(f"{label}/split-passage"), cc1886_run.LAST - cc1886_run.FIRST, used)
    return forms, used, passage


def practice_books(pairs):
    """Reserve known earlier draw intervals using only public source recipes."""
    _, earlier_1884, replayed_pairs = cc1886_run.decks()
    assert replayed_pairs == pairs
    recent = read(PARENT_1899)["reserved"]
    parent_1897 = read(PARENT_1897)
    allocations = [*parent_1897["cases"], *parent_1897["discarded_sources"]]
    chart_pilot = read(PARENT_1888)
    books = {}
    for book, audit, _ in source_books(pairs):
        language = audit["language"]
        if language != "English":
            continue
        reserved = list(earlier_1884[language].forbidden)
        sequence = sorted((item for item in allocations if f"/{language}/" in item["seed"]),
                          key=lambda item: tuple(int(x) for x in item["seed"].split("/")[-3::2]))
        old = book
        for item in sequence:
            _, used, _ = source_with_split(old, item["seed"], pairs)
            if "source_ranges_sha256" in item:
                assert digest(used) == item["source_ranges_sha256"]
            reserved.extend(used)
            old = replace(old, forbidden=tuple(merged([*old.forbidden, *used])))
        # The flank pilot used the first 30% of the book and reserved no earlier draws within that pilot.
        end = 3 * len(book.text) // 10
        chart_book = replace(book, forbidden=tuple(merged([*book.forbidden, (end, len(book.text))])))
        chart_attempts = 0
        for arm, deck_records in chart_pilot.items():
            if not arm.startswith(f"{language}/"):
                continue
            for item in deck_records:
                for attempt in range(item["source"] + 1):
                    label = f'{item["seed"]}/source/{attempt}'
                    _, used, _ = source_with_split(chart_book, label, pairs)
                    reserved.extend(used)
                    chart_attempts += 1
                assert digest(used) == item["source_ranges"]
        reserved = merged([*reserved, *recent[language]])
        audit.update(blocked_1897_attempts=len(sequence), blocked_1888_attempts=chart_attempts,
                     blocked_1899_intervals=len(recent[language]), blocked_union_hash=digest(reserved))
        books[language] = replace(book, text=book.text.translate(FOLD), forbidden=tuple(reserved)), audit
    return books


def fresh_finnish():
    raw = FINNISH_SOURCE.read_bytes()
    source_pin = pin(FINNISH_SOURCE, raw)
    assert source_pin["sha256"] == FINNISH_SHA256
    lines = raw.decode("utf-8-sig").splitlines()
    begin = lines.index("*** START OF THE PROJECT GUTENBERG EBOOK 51673 ***")
    end = next(i for i in range(begin + 1, len(lines)) if lines[i].startswith("End of the Project Gutenberg"))
    text = normalize("\n".join(lines[begin + 1:end]), "spaces").translate(FOLD)
    assert len(text) > 150_000 and set(text).issubset(ALPHABET)
    audit = dict(book="PG51673", language="Finnish", source=source_pin, mirror=FINNISH_SOURCE_URL,
                 publication="https://www.gutenberg.org/ebooks/51673", normalized_chars=len(text),
                 normalized_sha256=digest(text), previous_edition_matches=0)
    return AvailableBook(51673, text, (), audit), audit


def matches_geometry(rows, pairs, raw, windows, released):
    return (len({g for row in rows for g in row}) == column.CARDS
            and forks(rows) == pairs
            and all(a != b for row in rows for a, b in zip(row, row[1:]))
            and charts_for(rows, raw, frozenset()) is not None
            and charts_for(rows, windows, released) is not None)


def physical(law, plain, label, spare_letters, shape):
    for attempt in range(KEY_ATTEMPTS):
        check()
        key_seed = f"{label}/{law}/key/{attempt}"
        if law == PLANT:
            generator = rng(key_seed)
            known = column.key(generator, generator.choice(spare_letters))
            rows = column.encode(plain, *known)
        else:
            known = ce1888_practice.make_key(law, key_seed)
            reset, moves, readers = known
            if len({tuple(move) for move in moves}) != len(moves):
                continue
            rows = encrypt(plain, reset, moves, readers)
        if not matches_geometry(rows, *shape):
            continue
        if law == PLANT:
            column.verify(plain, rows, *known)
        else:
            decoded = decrypt(rows, *known)
            assert decoded == plain and encrypt(decoded, *known) == rows
        return rows, attempt + 1
    return None, KEY_ATTEMPTS


def matched(rows, shape, generator):
    pairs, raw, windows, released = shape
    null, moved = relabel(rows, pairs, generator)
    for line, permuted in zip(rows, null, strict=True):
        rename = dict(zip(line, permuted, strict=True))
        assert len(set(rename.values())) == len(rename)
        assert all(rename[a] == b for a, b in zip(line, permuted, strict=True))
    assert charts_for(null, raw, frozenset()) is not None
    assert charts_for(null, windows, released) is not None
    return null, moved


def hit_record(rows):
    counts = column.clashes(rows)
    value = column.score(counts)
    assert value == column.brute_score(rows, column.PERIOD)
    return dict(score=value, hit=(value == 0), glyph_sha256=digest(rows))


def stage2():
    check()
    event("stage2_start")
    assert artifact("STAGE1").is_file() and not artifact("PILOT").exists()
    pairs, raw, windows, released, _ = geometry()
    shape = (pairs, raw, windows, released)
    books = practice_books(pairs)
    books["Finnish"] = fresh_finnish()
    cases, rejected = [], []
    with (patch.object(ce1888_practice, "ALPHABET", ALPHABET),
          patch.object(cc1886_run, "ALPHABET", ALPHABET)):
        for language in LANGUAGES:
            book, audit = books[language]
            for index in range(PANEL):
                for source_index in range(SOURCE_ATTEMPTS):
                    check()
                    label = f"{PILOT_SEED}/pilot/{language}/{index}/source/{source_index}"
                    forms, used, passage = source_with_split(book, label, pairs)
                    book = replace(book, forbidden=tuple(merged([*book.forbidden, *used])))
                    form = ("FORM", "QUOTE")[index % 2]
                    text, _, edits, changed = ce1888_practice.project(forms[form][0], passage, label, raw)
                    assert forks(text) == pairs and tuple(map(len, text)) == LENGTHS
                    plain = [[ALPHABET.index(letter) for letter in row] for row in text]
                    spare_letters = column.eligible_spares(plain)
                    if not spare_letters:
                        rejected.append(dict(seed=label, reason="no eligible spare letter"))
                        continue
                    selected, attempts = {}, {}
                    for law in PHYSICAL:
                        rows, attempts[law] = physical(law, plain, label, spare_letters, shape)
                        if rows is None:
                            rejected.append(dict(seed=label, exhausted=law, attempts=attempts))
                            break
                        selected[law] = rows
                    else:
                        null, moved = matched(selected[PLANT], shape, rng(f"{label}/relabel"))
                        selected[ARMS[-1]] = null
                        cases.append(dict(language=language, index=index, seed=label, form=form,
                                          edition=audit["book"], ranges_sha256=digest(used), edits=edits,
                                          projection_changes=changed, key_attempts=attempts,
                                          relabel_moves=moved, arms={law: hit_record(packet)
                                                                    for law, packet in selected.items()}))
                        break
                else:
                    write("PILOT_PARTIAL", dict(cases=cases, rejected=rejected, eye_reads=0))
                    event("stage2_geometry_exhausted", language=language, index=index)
                    raise RuntimeError(f"Geometry admission exhausted for {language} deck {index}")

    totals = {language: {law: sum(case["arms"][law]["hit"] for case in cases
                                  if case["language"] == language) for law in ARMS}
              for language in LANGUAGES}
    minimum_hits = min(total[PLANT] for total in totals.values())
    maximum_hits = max(total[PLANT] for total in totals.values())
    low_false_alarms = all(total[law] <= 1 for total in totals.values() for law in ARMS[1:])
    gate = "unpowered"
    if low_false_alarms and minimum_hits >= 8:
        gate = "powered"
    elif low_false_alarms and maximum_hits >= 5:
        gate = "EXPLORATORY"
    assert len(cases) == PANEL * len(LANGUAGES)
    write("PILOT", dict(cases=cases, false_alarm_cap=1, flags=totals, gate=gate, rejected=rejected,
                       sources={lang: audit for lang, (_, audit) in books.items()}, eye_reads=0,
                       decks_per_cell=PANEL, threshold=0, protocol=pin(PROTOCOL)))
    event("stage2_complete", complete=True, flags=totals, gate=gate, accepted=len(cases),
          rejected=len(rejected), physical_roundtrip_messages=len(cases) * 3 * len(LENGTHS))


def freeze():
    check()
    pilot = read(artifact("PILOT"))
    assert pilot["gate"] in ("powered", "EXPLORATORY") and pilot["protocol"] == pin(PROTOCOL)
    assert not artifact("FREEZE").exists()
    *_, glyph_pin = geometry()
    assert glyph_pin["path"] == str(GLYPHS.relative_to(ROOT))
    code = ("fx1903_run", "fx1903_columns", "es1884_build", "es1884_load", "es1884_rebuild",
            "fs1883_geometry", "es1884_practice", "cc1886_run", "ce1888_practice", "ce1888_score",
            "nr1897_score", "fm1577_common", "fs1883_sources", "nj1775_model", "el1774_model")
    inputs = [PROTOCOL, artifact("STAGE1"), artifact("PILOT"), BUNDLE, RECIPE,
              PARENT_1897, PARENT_1899, PARENT_1888]
    inputs.extend(ROOT / "scripts" / f"{name}.py" for name in code)
    write("FREEZE", dict(inputs=[pin(path) for path in inputs], glyph_pin_without_opening=glyph_pin,
                         score="cyclic neighbor clashes less largest single glyph contribution",
                         period=column.PERIOD, threshold=0, gate=pilot["gate"], draws=EYE_DRAWS,
                         seed=f"{SEED}/eye/relabel", eye_reads=0))
    event("freeze_complete", complete=True, eye_reads=0)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=45).strip()


def stage3():
    check()
    event("stage3_start")
    frozen = read(artifact("FREEZE"))
    pilot = read(artifact("PILOT"))
    assert frozen["gate"] == pilot["gate"] in ("powered", "EXPLORATORY")
    assert all(pin(p["path"]) == p for p in frozen["inputs"])
    path = str(artifact("FREEZE").relative_to(ROOT))
    commit = git("log", "-1", "--format=%H", "--", path)
    assert commit and not artifact("EYE").exists()
    git("merge-base", "--is-ancestor", commit, "origin/main")
    assert git("rev-parse", f"{commit}:{path}") == git("hash-object", path)
    pairs, raw_windows, windows, released, glyph_pin = geometry()
    assert frozen["glyph_pin_without_opening"] == glyph_pin
    check()
    with (WORK / "fx1903_EYE_OPENED").open("x") as guard:
        guard.write(commit + "\n")
    public_bytes = GLYPHS.read_bytes()
    assert pin(GLYPHS, public_bytes) == glyph_pin
    _, rows = committed_rows(public_bytes)
    shape = (pairs, raw_windows, windows, released)
    assert matches_geometry(rows, *shape)
    counts = column.clashes(rows)
    value = column.score(counts)
    assert value == column.brute_score(rows, column.PERIOD)
    generator = rng(frozen["seed"])
    null_values = Counter()
    for _ in range(frozen["draws"]):
        check()
        permutation, _ = matched(rows, shape, generator)
        null_values[column.score(column.clashes(permutation))] += 1
    draw_count = sum(null_values.values())
    lower = sum(count for v, count in null_values.items() if v < value)
    ties = null_values[value]
    hit = value == frozen["threshold"]
    odds = {}
    for lang, flags in pilot["flags"].items():
        rates = {arm: (count + 0.5) / (PANEL + 1) for arm, count in flags.items()}
        odds[lang] = {law: (rates[PLANT] / rates[law] if hit else
                           (1 - rates[PLANT]) / (1 - rates[law])) for law in ARMS[1:]}
    result = dict(score=value, glyphs_with_clashes=sum(bool(n) for n in counts.values()),
                  total_clashes=sum(counts.values()), largest_single_glyph_count=max(counts.values()),
                  witnesses=column.witness(rows), flag=hit, gate=frozen["gate"], freeze_commit=commit,
                  draws=draw_count, lower_scores=lower, ties=ties, null_histogram=dict(null_values),
                  percentile=100 * (lower + 0.5 * ties) / draw_count,
                  lower_tail_p=(1 + lower + ties) / (1 + draw_count),
                  pilot_flags=pilot["flags"], odds_multipliers=odds, eye_reads=1, keys_fitted=0)
    write("EYE", result)
    event("stage3_complete", complete=True, score=value, percentile=result["percentile"],
          flag=hit, eye_reads=1, draws=draw_count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage1", "stage2", "freeze", "stage3"))
    stage = parser.parse_args().stage
    run = {"stage1": stage1, "stage2": stage2, "freeze": freeze, "stage3": stage3}[stage]
    try:
        run()
    except Exception as error:
        event(f"{stage}_failed", complete=True, error=str(error))
        raise
