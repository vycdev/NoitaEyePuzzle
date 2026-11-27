"""Execute the six-slot arc practice and the gated single Eye comparison."""

import argparse
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
import json
from pathlib import Path
import resource
import subprocess
import time
from unittest.mock import patch

import numpy as np

import ab1904_model as arc
from ab1904_score import BANDS, DRAWS, Band, cuts_for
import cc1886_run
import ce1888_practice
from es1884_build import committed_rows
from es1884_load import LENGTHS, ROOT, digest, pin, read
from es1884_practice import AvailableBook, merged
from fm1577_common import decrypt, encrypt
from fs1883_geometry import forks
from fs1883_sources import rng
from nj1775_model import separated
from ts1875_sources import normalize

import fx1903_run as prior


OUT = ROOT / "results/arcband_1904_20261127"
WORK = OUT / "generated"
START = read(OUT / "ab1904_START.json")
PROTOCOL = OUT / "ab1904_PROTOCOL.md"
CLOCK = OUT / "ab1904_CLOCK.jsonl"
GUARD = WORK / "ab1904_RESERVATIONS.json"
PILOT_GUARD = WORK / "ab1904_PILOT_RESERVATIONS.json"
ENGLISH = WORK / "ab1904_pg4917.txt"
ENGLISH_MIRROR = "https://gutenberg.pglaf.org/4/9/1/4917/4917-0.txt"
ENGLISH_SHA = "ec99b2dcd7591e169e845e51db9be88fde9d9be35a5fca2c58a78265159fbfbe"
ALPHABET = prior.ALPHABET
LANGUAGES = prior.LANGUAGES
SEED = "ab1904/v1"
PLANT = "Arc"
PHYSICAL = (PLANT, "L1249", "W4")
RELABEL = "Row relabel"
ARMS = (*PHYSICAL, RELABEL)
PANEL = prior.PANEL
STAGE_CAPS = {"stage0": 1500, "stage1": 2700, "stage2": 3600}
PAST_CPU = (sum(json.loads(line).get("command_cpu_seconds", 0)
                for line in CLOCK.read_text().splitlines()) if CLOCK.exists() else 0.0)
STAGE = None
STAGE_ORIGIN = None


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def cpu():
    usage = (resource.getrusage(kind) for kind in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))
    return sum(u.ru_utime + u.ru_stime for u in usage)


def check():
    now = awake()
    if now - START["awake_origin"] >= START["awake_cap_seconds"]:
        raise TimeoutError("Overall three-hour awake cap")
    if PAST_CPU + START["pre_meter_cpu_bound_seconds"] + cpu() >= START["cpu_cap_seconds"]:
        raise TimeoutError("Overall CPU cap")
    if STAGE in STAGE_CAPS and now - STAGE_ORIGIN >= STAGE_CAPS[STAGE]:
        raise TimeoutError(f"{STAGE} awake cap")


def event(name, complete=False, **items):
    row = dict(event=name, utc=datetime.now(timezone.utc).isoformat(),
               awake_seconds=round(awake() - START["awake_origin"], 3),
               cumulative_metered_cpu_seconds=round(PAST_CPU + cpu(), 6), **items)
    if complete:
        row["command_cpu_seconds"] = round(cpu(), 6)
    with CLOCK.open("a") as stream:
        print(json.dumps(row, sort_keys=True), file=stream)
    print(json.dumps(row, sort_keys=True), flush=True)


def artifact(name):
    return OUT / f"ab1904_{name}.json"


def write(path, value):
    tmp = WORK / f"ab1904_{path.stem.removeprefix('ab1904_')}.tmp"
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    tmp.replace(path)


def old_reservations(pairs):
    """Replay every step 1903 source in order, including unsuccessful attempts."""
    pilot = read(prior.artifact("PILOT"))
    cases = {item["seed"]: item for item in pilot["cases"]}
    discarded = {item["seed"]: item for item in pilot["rejected"]}
    historical = prior.practice_books(pairs)
    historical["Finnish"] = prior.fresh_finnish()
    results = {}
    for lang, (book, audit) in historical.items():
        assert audit == pilot["sources"][lang]
        labels = (*cases, *discarded)
        ordered = sorted((label for label in labels if f"/{lang}/" in label),
                         key=lambda label: tuple(int(x) for x in label.split("/")[-3::2]))
        previously_used = []
        for label in ordered:
            check()
            _, used, _ = prior.source_with_split(book, label, pairs)
            if label in cases:
                assert digest(used) == cases[label]["ranges_sha256"]
            previously_used.extend(used)
            book = replace(book, forbidden=tuple(merged([*book.forbidden, *used])))
        results[lang] = dict(book=book, audit=audit, replayed_draws=len(ordered),
                             replayed_intervals=previously_used)
    return results


def english_source():
    raw = ENGLISH.read_bytes()
    raw_pin = pin(ENGLISH, raw)
    assert raw_pin["sha256"] == ENGLISH_SHA
    lines = raw.decode("utf-8-sig").splitlines()
    begin = lines.index("*** START OF THE PROJECT GUTENBERG EBOOK 4917 ***")
    end = lines.index("*** END OF THE PROJECT GUTENBERG EBOOK 4917 ***")
    text = normalize("\n".join(lines[begin + 1:end]), "spaces").translate(prior.FOLD)
    assert len(text) > 500_000 and set(text).issubset(ALPHABET)
    audit = dict(book="PG4917", language="English", source=raw_pin, mirror=ENGLISH_MIRROR,
                 publication="https://www.gutenberg.org/ebooks/4917",
                 normalized_chars=len(text), normalized_sha256=digest(text))
    return AvailableBook(4917, text, (), audit), audit


def stage0():
    event("stage0_start")
    pairs, raw, windows, released, glyph_pin = prior.geometry()
    historical = old_reservations(pairs)
    english, english_audit = english_source()
    finnish = historical["Finnish"]
    source_audit = {"English": english_audit, "Finnish": finnish["audit"]}
    reservations = dict(sources=source_audit,
                        inherited={lang: dict(book=item["audit"]["book"],
                                             replayed_draws=item["replayed_draws"],
                                             replayed_intervals=item["replayed_intervals"],
                                             blocked_union=item["book"].forbidden)
                                   for lang, item in historical.items()},
                        selected={"English": english.forbidden, "Finnish": finnish["book"].forbidden},
                        attempts=[])
    write(GUARD, reservations)
    toys = arc.toy_dwell(check)
    band = Band(LENGTHS, cuts_for(pairs, len(LENGTHS)))
    report = dict(prediction="conditional near-83 return excess across reset bodies",
                  exact_prior_test_match=False, eye_reads=0, geometry=pin(prior.BUNDLE),
                  body_cuts=band.cuts, bands=BANDS, opportunities=band.opportunities,
                  preexisting_glyph_pin=glyph_pin, raw_windows=len(raw),
                  trimmed_windows=len(windows), released_cells=len(released),
                  sources=source_audit, reservations=pin(GUARD), key_budget=arc.key_budget(),
                  prior_replayed_draws={lang: item["replayed_draws"]
                                        for lang, item in historical.items()},
                  prior_replayed_intervals={lang: len(item["replayed_intervals"])
                                            for lang, item in historical.items()},
                  toy_checks=toys)
    write(artifact("STAGE0"), report)
    event("stage0_complete", complete=True, checks=toys, eye_reads=0)


def assert_roundtrip(source, rows, key):
    decoded = decrypt(rows, *key)
    assert decoded == source and encrypt(decoded, *key) == rows
    return len(rows)


def assert_counts(band, rows, bands=BANDS):
    checked = band.reference(rows, bands)
    assert tuple(band.counts(band.flatten(rows))[0]) == tuple(n for n, _ in checked)
    assert band.opportunities == tuple(m for _, m in checked)


def stage1():
    event("stage1_start")
    assert artifact("STAGE0").is_file()
    pairs, *_ = prior.geometry()
    roundtrips = 0
    toy_checks = 0
    for n in range(6, 13):
        bands = ((n - 1, n + 1), (n - 4, n - 2), (n + 2, n + 4))
        for char_arc in (2, 3):
            for index in range(24):
                check()
                g = rng(f"{SEED}/toy/{n}/{char_arc}/{index}")
                local = arc.sites(n, g.randrange(n), char_arc)
                moves = [arc.lift_row(n, local, row)
                         for row in g.sample(arc.local_menu(char_arc), 2)]
                key = (g.sample(range(n), n), moves, g.sample(range(n), 2))
                lengths = [2 * n + g.randrange(8) for _ in range(3)]
                source = [g.choices(range(2), k=length) for length in lengths]
                rows = encrypt(source, *key)
                roundtrips += assert_roundtrip(source, rows, key)
                band = Band(lengths, [g.randrange(4) for _ in lengths], bands)
                assert_counts(band, rows, bands)
                rename = g.sample(range(n), n)
                renamed = [[rename[c] for c in row] for row in rows]
                assert_counts(band, renamed, bands)
                assert np.array_equal(band.counts(band.flatten(rows)),
                                      band.counts(band.flatten(renamed)))
                toy_checks += 2

    band = Band(LENGTHS, cuts_for(pairs, len(LENGTHS)))
    for index in range(12):
        check()
        g = rng(f"{SEED}/stage1/{index}")
        for law in PHYSICAL:
            source = [g.choices(range(len(ALPHABET)), k=length) for length in LENGTHS]
            with patch.object(ce1888_practice, "ALPHABET", ALPHABET):
                key = candidate_key(law, f"{SEED}/self-test/{index}/{law}")
            reset, moves, readers = key
            assert sorted(reset) == list(range(arc.CARDS))
            assert len({tuple(row) for row in moves}) == len(ALPHABET)
            assert separated(readers, arc.CARDS)
            assert all(arc.universal_no_double(row, x, readers) for x, row in enumerate(moves))
            rows = encrypt(source, *key)
            roundtrips += assert_roundtrip(source, rows, key)
            assert_counts(band, rows)
    code = run_code()
    write(artifact("STAGE1"), dict(toy_score_agreements=toy_checks, full_size_score_agreements=36,
                                  roundtrip_messages=roundtrips, eye_reads=0,
                                  protocol=pin(PROTOCOL), code=[pin(path) for path in code],
                                  bands=BANDS, null_draws=DRAWS, numpy=np.__version__))
    event("stage1_complete", complete=True, roundtrip_messages=roundtrips,
          toy_score_agreements=toy_checks, full_size_score_agreements=36, eye_reads=0)


def candidate_key(law, label):
    if law != PLANT:
        return ce1888_practice.make_key(law, label)
    key, anchor = arc.arc_key(rng(label), len(ALPHABET))
    local = set(arc.sites(arc.CARDS, anchor, arc.ARC))
    _, moves, _ = key
    for row in moves:
        support = {i for i, old in enumerate(row) if i != old}
        assert support <= local and len(support) <= arc.WIDTH
    return key


def physical(law, text, label, shape):
    checked_messages = 0
    for attempt in range(prior.KEY_ATTEMPTS):
        check()
        key = candidate_key(law, f"{label}/{law}/key/{attempt}")
        _, moves, _ = key
        if len({tuple(row) for row in moves}) != len(moves):
            continue
        rows = encrypt(text, *key)
        # Check every generated physical message, including rejected packets.
        checked_messages += assert_roundtrip(text, rows, key)
        if prior.matches_geometry(rows, *shape):
            return rows, attempt + 1, checked_messages
    return None, prior.KEY_ATTEMPTS, checked_messages


def matched(rows, label, shape):
    generator = rng(label)
    while True:
        check()
        control, moved = prior.matched(rows, shape, generator)
        if prior.matches_geometry(control, *shape):
            return control, moved


def run_code():
    names = "ab1904_run ab1904_model ab1904_score fx1903_run fx1903_columns cc1886_run ce1888_practice ce1888_score es1884_build es1884_load es1884_practice es1884_rebuild fm1577_common fs1883_geometry fs1883_sources nr1897_score nj1775_model el1774_model ts1875_sources ts1875_tree"
    return [ROOT / "scripts" / f"{name}.py" for name in names.split()]


def auc(cases, control):
    left = [case["arms"][PLANT]["score_units"] for case in cases]
    right = [case["arms"][control]["score_units"] for case in cases]
    return sum(1 if a > b else 0.5 if a == b else 0 for a in left for b in right) / (len(left) * len(right))


def stage2():
    event("stage2_start")
    assert not artifact("PILOT").exists()
    stage1 = read(artifact("STAGE1"))
    assert stage1["protocol"] == pin(PROTOCOL)
    assert stage1["code"] == [pin(path) for path in run_code()]
    pairs, raw, windows, released, _ = prior.geometry()
    shape = (pairs, raw, windows, released)
    band = Band(LENGTHS, cuts_for(pairs, len(LENGTHS)))
    assert read(artifact("STAGE0"))["reservations"] == pin(GUARD)
    reservations = read(GUARD)
    english, _ = english_source()
    finnish, _ = prior.fresh_finnish()
    books = dict(zip(LANGUAGES, (english, finnish), strict=True))
    cases, rejected = [], []
    roundtrip_messages = 0
    with (patch.object(ce1888_practice, "ALPHABET", ALPHABET),
          patch.object(cc1886_run, "ALPHABET", ALPHABET)):
        for lang in LANGUAGES:
            book = replace(books[lang], forbidden=tuple(map(tuple, reservations["selected"][lang])))
            for index in range(PANEL):
                for source_index in range(prior.SOURCE_ATTEMPTS):
                    check()
                    label = f"{SEED}/pilot/{lang}/{index}/source/{source_index}"
                    forms, used, passage = prior.source_with_split(book, label, pairs)
                    assert all(b <= c or d <= a for a, b in used for c, d in book.forbidden)
                    book = replace(book, forbidden=tuple(merged([*book.forbidden, *used])))
                    reservations["attempts"].append(dict(seed=label, ranges=used))
                    write(PILOT_GUARD, reservations)

                    form = ("FORM", "QUOTE")[index % 2]
                    text, _, edits, changed = ce1888_practice.project(forms[form][0], passage, label, raw)
                    assert forks(text) == pairs and tuple(map(len, text)) == LENGTHS
                    plain = [[ALPHABET.index(letter) for letter in row] for row in text]
                    selected, attempts = {}, {}
                    for law in PHYSICAL:
                        packet, attempts[law], checked_messages = physical(law, plain, label, shape)
                        roundtrip_messages += checked_messages
                        if packet is None:
                            rejected.append(dict(seed=label, exhausted=law, attempts=attempts))
                            break
                        selected[law] = packet
                    else:
                        break
                else:
                    write(artifact("PILOT_PARTIAL"), dict(cases=cases, rejected=rejected, eye_reads=0))
                    raise RuntimeError(f"Admission budget exhausted for {lang} deck {index}")

                selected[RELABEL], moved = matched(selected[PLANT], f"{label}/relabel", shape)
                arms = {}
                for law, packet in selected.items():
                    assert_counts(band, packet)
                    result, _ = band.measure(packet, f"{label}/{law}/null", check)
                    arms[law] = dict(**result, glyph_sha256=digest(packet))
                cases.append(dict(language=lang, index=index, seed=label, form=form,
                                  edition=f"PG{book.number}", ranges_sha256=digest(used), edits=edits,
                                  projection_changes=changed, key_attempts=attempts,
                                  relabel_moves=moved, arms=arms))
                event("pilot_deck", language=lang, index=index, sources_tried=source_index + 1,
                      key_attempts=attempts)

    by_language = {lang: [case for case in cases if case["language"] == lang] for lang in LANGUAGES}
    assert all(len(cell) == PANEL for cell in by_language.values())
    flags = {lang: {law: sum(case["arms"][law]["flag"] for case in subset) for law in ARMS}
             for lang, subset in by_language.items()}
    aucs = {lang: {law: auc(subset, law) for law in ARMS[1:]}
            for lang, subset in dict(**by_language, Pooled=cases).items()}
    hits = [cell[PLANT] for cell in flags.values()]
    controls_pass = all(cell[law] <= 1 for cell in flags.values() for law in ARMS[1:])
    gate = ("powered" if controls_pass and min(hits) >= 8 else
            "EXPLORATORY" if controls_pass and max(hits) >= 5 else "unpowered")
    write(artifact("PILOT"), dict(flags=flags, auc=aucs, gate=gate, cases=cases, rejected=rejected,
                                 eye_reads=0, rounds_per_cell=PANEL, draws_per_packet=DRAWS,
                                 score_units_denominator=band.unit, opportunities=band.opportunities,
                                 admitted_physical_roundtrip_messages=len(cases) * 3 * len(LENGTHS),
                                 physical_roundtrip_messages=roundtrip_messages,
                                 protocol=pin(PROTOCOL), reservation_guard=pin(PILOT_GUARD),
                                 sources=reservations["sources"]))
    event("stage2_complete", complete=True, flags=flags, auc=aucs, gate=gate, eye_reads=0,
          admitted=len(cases), rejected=len(rejected))


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=45).strip()


def freeze():
    event("freeze_start")
    pilot = read(artifact("PILOT"))
    assert pilot["gate"] in ("powered", "EXPLORATORY")
    assert pilot["protocol"] == pin(PROTOCOL) and pilot["reservation_guard"] == pin(PILOT_GUARD)
    sources = [source["source"] for source in pilot["sources"].values()]
    assert all(pin(p["path"]) == p for p in sources)
    _, _, _, _, glyph_pin = prior.geometry()
    files = [PROTOCOL, artifact("STAGE0"), artifact("STAGE1"), artifact("PILOT"),
             prior.BUNDLE, prior.RECIPE, prior.artifact("PILOT"), *run_code()]
    write(artifact("FREEZE"), dict(inputs=[pin(path) for path in files], sources=sources,
                                  glyph_pin_without_opening=glyph_pin, eye_reads=0, bands=BANDS,
                                  gate=pilot["gate"], draws=DRAWS, seed=f"{SEED}/eye/null"))
    event("freeze_complete", complete=True, eye_reads=0)


def stage3():
    event("stage3_start")
    frozen = read(artifact("FREEZE"))
    pilot = read(artifact("PILOT"))
    assert frozen["gate"] == pilot["gate"] in ("powered", "EXPLORATORY")
    assert all(pin(p["path"]) == p for p in (*frozen["inputs"], *frozen["sources"]))
    path = str(artifact("FREEZE").relative_to(ROOT))
    commit = git("log", "-1", "--format=%H", "--", path)
    assert commit and git("rev-parse", f"{commit}:{path}") == git("hash-object", path)
    git("merge-base", "--is-ancestor", commit, "origin/main")
    assert not artifact("EYE").exists()
    pairs, raw_windows, windows, released, glyph_pin = prior.geometry()
    assert frozen["glyph_pin_without_opening"] == glyph_pin
    assert glyph_pin["path"] == str(prior.GLYPHS.relative_to(ROOT))
    band = Band(LENGTHS, cuts_for(pairs, len(LENGTHS)))
    check()
    with (WORK / "ab1904_EYE_OPENED").open("x") as guard:
        guard.write(commit + "\n")
    raw = prior.GLYPHS.read_bytes()
    assert pin(prior.GLYPHS, raw) == glyph_pin
    _, rows = committed_rows(raw)
    assert prior.matches_geometry(rows, pairs, raw_windows, windows, released)
    assert_counts(band, rows)
    result, null = band.measure(rows, frozen["seed"], check)
    odds = {}
    for lang, flags in pilot["flags"].items():
        rates = {law: (hits + 0.5) / (PANEL + 1) for law, hits in flags.items()}
        odds[lang] = {law: (rates[PLANT] / rates[law] if result["flag"] else
                           (1 - rates[PLANT]) / (1 - rates[law])) for law in ARMS[1:]}
    write(artifact("EYE"), dict(**result, eyes=1, keys_fitted=0, freeze_commit=commit,
                               gate=frozen["gate"], null_histogram=dict(Counter(null.tolist())),
                               pilot_flags=pilot["flags"], odds_multipliers=odds,
                               opportunities=band.opportunities, score_units_denominator=band.unit))
    event("stage3_complete", complete=True, eye_reads=1, p=result["upper_tail_p"],
          percentile=result["percentile"], flag=result["flag"])


def main():
    global STAGE, STAGE_ORIGIN
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1", "stage2", "freeze", "stage3"))
    STAGE = parser.parse_args().stage
    STAGE_ORIGIN = START["awake_origin"] if STAGE == "stage0" else awake()
    # The polling checks account for child CPU too. This process cap is an
    # independent backstop for any unexpectedly long native operation.
    remaining = START["cpu_cap_seconds"] - START["pre_meter_cpu_bound_seconds"] - PAST_CPU
    assert remaining >= 2
    resource.setrlimit(resource.RLIMIT_CPU, (int(remaining) - 1, int(remaining)))
    try:
        check()
        globals()[STAGE]()
    except Exception as error:
        event(f"{STAGE}_failed", complete=True, error=str(error))
        raise


if __name__ == "__main__":
    main()
