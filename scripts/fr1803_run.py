"""Step 1803 staged first-return hazard study for the Noita deck puzzle."""

import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import product
import json
from math import ceil, fsum
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
from time import process_time
from unittest.mock import patch

from ft1578_runtime import environment, pin, verify
from gl1799_runtime import ROOT, awake, check_time, free_disk, git, read, utc, write

WORK = ROOT / "generated/firstreturn_1803"
OUT = ROOT / "results/firstreturn_1803_20261126"
environment(WORK / "tmp")

from cz1759_model import prefix_lengths
from el1774_model import IDENTITY, LANGUAGES, N, Practice, proposal
from el1774_run import FRAME
from fm1577_common import decrypt, encrypt
from fr1803_hazard import MAX_GAP, coefficients, contribution, counts, mix, oracle, pooled, rates, score
from gl1799_profile import by_residue, count_profile
from nj1775_model import bank, practice_draw
from sa1800_model import brute_update, check_move, full_moves
import sa1800_sources
from sa1800_sources import read_book, select
from sa1800_stat import placement

GL = ROOT / "results/gaplayout_1799_20261126"
ARCHIVE = GL / "EYE_PROFILE.json"
LEGACY = ROOT / "results/idprior_1319_20261111/POWER.json"
EYE = ROOT / "data/derived/messages.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LEDGERS = ("notes/IDEAS.md", "notes/EYE_FACTS.md", "data/research-map.json")
MODES = ("front", "hop2")
CONTROLS = ("advance", "W4")
TRAINING = 160
PILOT = 10
EYE_REFERENCE = 200
DRAW_CAP = 128
CALIBRATION_QUANTILE = .95
EYE_ALPHA = .01
CANDIDATES = {
    "en": ((55696, "Rose of the World"), (10727, "A Set of Rogues"),
           (2309, "The Freelands"), (44828, "Wild Margaret"),
           (50440, "Leslie's loyalty"), (13567, "Clementina")),
    "fi": ((77649, "Aamusta iltaan"), (72357, "Ampiaispesä"),
           (74722, "Ankarat tähdet"), (71265, "Aunolan perhe"),
           (75187, "Elämän kasvot"), (52922, "Elämän loppuessa")),
}
PINS = (
    FRAME, ARCHIVE, LEGACY, GL / "B4_CONTROLS.json", GL / "B4_PROTOCOL.json", GL / "PILOT_PROTOCOL.json",
    *(ROOT / "scripts" / name for name in (
        "fr1803_run.py", "fr1803_hazard.py", "sa1800_model.py", "sa1800_stat.py",
        "sa1800_sources.py", "gl1799_profile.py", "gl1799_runtime.py", "gl1799_pilot.py",
        "gl1799_eye.py", "nj1775_model.py", "nj1775_run.py", "el1774_model.py",
        "el1774_run.py", "fm1577_common.py", "ft1578_runtime.py", "cz1759_model.py",
        "cz1759_packets.py", "cz1759_sources.py", "cz1760_packets.py", "cr1413_common.py",
        "eg1279_generator.py", "jp1746_model.py", "ls1748_data.py", "zr1750_data.py",
        "rn1770_audit.py", "rn1770_measure.py", "rr1769_measure.py")),
)


@cache
def start():
    return read(OUT / "START.json")


def check():
    check_time(start()["start_awake"] + start()["hard_awake_seconds"])


def elapsed():
    return round(awake() - start()["start_awake"], 3)


def cpu_seconds():
    children = getrusage(RUSAGE_CHILDREN)
    return round(process_time() + children.ru_utime + children.ru_stime, 6)


def checkpoint(name, status, **fields):
    check()
    target = OUT / f"{name}.json"
    if target.exists():
        raise FileExistsError(target)
    write(target, dict(status=status, utc=utc(), awake_seconds=elapsed(),
                       cpu_seconds_process_including_children=cpu_seconds(), **fields))
    print(name, status, "at", elapsed(), "awake seconds", flush=True)


def begin(stage):
    check()
    checkpoint(f"STAGE{stage}_START", "RUNNING", free_disk_bytes=free_disk(),
               remaining_awake_seconds=round(start()["hard_awake_seconds"] - elapsed(), 3))


def seed(*parts, namespace="FIRSTRETURN1803"):
    label = "/".join((namespace, *map(str, parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "big")


def digest(obj):
    return sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


@cache
def frame():
    return read(FRAME)["framing"]


def ledger():
    pattern = r"first[ _-]*return|return[ _-]*hazard|move[ _-]*to[ _-]*(absolute[ _-]*)?front|advance[ _-]*then[ _-]*front|siteanch(or|ored)|swap[ _-]*two[ _-]*sites[ _-]*forward"
    found = subprocess.run(["rg", "-ni", "-e", pattern, *LEDGERS], cwd=ROOT, text=True,
                           capture_output=True, check=True, timeout=60).stdout
    lines = Counter(row.split(":", 1)[0] for row in found.splitlines())
    return dict(paths=LEDGERS, search_pattern=pattern, matching_lines=dict(lines),
                exact_prior_step=None,
                reviewed_neighbours={
                    "1799": "All returns by residue, including second and later returns.",
                    "1800": "Advance-then-front and hop2 tested on the 1799 all-return profile.",
                    "1802": "Opening residues and natural reset. First-return test proposed.",
                    "1248/1262": "Earlier first-return totals on other action/width families.",
                    "437/447/480/490/590/630/655": "Earlier first-return or hazard work on other rules."
                })


def archive_count():
    saved = read(ARCHIVE)
    old = read(LEGACY)["eye"]
    lengths = frame()["lengths"]
    cuts = [0] * len(lengths)
    for left, right, depth in frame()["opening_pairs"]:
        cuts[max(left, right)] = max(cuts[max(left, right)], depth)
    opportunities = [0] * max(lengths)
    for length, cut in zip(lengths, cuts, strict=True):
        for end in range(max(cut, 1), length):
            for start_index in range(end):
                opportunities[end - start_index] += 1
    gap_counts = saved["equal_by_gap"]
    assert saved["cuts"] == old["cuts"] == cuts
    assert saved["possible_by_gap"] == opportunities
    assert all(gap_counts[int(g)] == value for g, value in old["by_gap"].items())
    import numpy as np
    for field, bins in (("equal", gap_counts), ("possible", opportunities)):
        assert by_residue(np.asarray(bins), N).tolist() == saved[field]
    assert (sum(gap_counts), sum(opportunities)) == (678, 57686)
    return dict(returns=sum(gap_counts), opportunities=sum(opportunities), cuts=cuts,
                raw_eye_reads=0, archived_gap_bins=len(gap_counts),
                method="Published count bins and independent pair opportunities from published opening tree")


def archive_controls():
    """Reproduce the retained B4 decks from the pinned stage and seed receipts."""
    receipt = read(GL / "B4_CONTROLS.json")
    specs = read(GL / "PILOT_PROTOCOL.json")["books"]["selected"]
    books = {lang: specs[lang]["plant"] for lang in LANGUAGES}
    practice = Practice(frame(), {b["id"]: read_book(b, WORK) for b in books.values()})
    sets = []
    for cell in receipt["cells"]:
        law, lang = cell["law"], cell["language"]
        assert cell["book"] == books[lang]["id"]
        control_hashes = []
        for index, retained_try in enumerate(cell["attempts"]):
            check()
            draw = ("B4", law, lang, index)
            old_seed = lambda *args: seed(*draw, *args, namespace="GAPLAYOUT1799")
            text, _ = practice.source(books[lang], old_seed("source"))
            for attempt in range(retained_try):
                readers = bank("no-adjacent", old_seed(attempt, "bank"))
                stats, cipher = practice_draw(practice, text, law, readers, old_seed(attempt, "key"))
                assert (stats["doubles"] == 0) == (attempt + 1 == retained_try)
            profile = count_profile(cipher, N)
            assert profile["equal"].tolist() == cell["profiles"][index]
            assert profile["possible"].tolist() == receipt["possible"]
            control_hashes.append(digest(counts(cipher)))
        assert len(control_hashes) == 200
        sets.append(dict(law=law, language=lang, replays=len(control_hashes),
                         attempted_keys=sum(cell["attempts"]), hazard_fingerprint=digest(control_hashes)))
    return sets


def roundtrips():
    checks = {mode: check_move(mode, seed) for mode in MODES}
    for mode in ("front", "advance"):
        histories = []
        for index in range(2):
            rng = Random(seed("full-roundtrip", mode, index))
            readers = bank("no-adjacent", seed("full-readers", mode, index))
            moves = full_moves(mode, readers) if mode == "front" else [IDENTITY] * 27
            reset = rng.sample(IDENTITY, N)
            text = [rng.choices(range(27), k=length) for length in frame()["lengths"]]
            cipher = encrypt(text, reset, moves, readers)
            decoded = decrypt(cipher, reset, moves, readers)
            assert decoded == text and encrypt(decoded, reset, moves, readers) == cipher
            for letters, glyphs in zip(text, cipher, strict=True):
                deck = reset
                for letter, glyph in zip(letters, glyphs, strict=True):
                    reader = readers[letter]
                    assert glyph == deck[reader]
                    deck = (brute_update(deck, reader, mode) if mode == "front"
                            else deck[1:] + deck[:1])
            assert counts(cipher) == oracle(cipher)
            histories.append(digest(counts(cipher)))
        pre = checks.get(mode, {})
        checks[mode] = dict(**pre, nine_body_roundtrips=2, nine_body_characters=2054,
                            independent_hazard_fingerprints=histories)
    return checks


def count_checks():
    row = [1, 2, 1, 0, 1, 3]
    branch = [1, 2, 1, 4, 0, 1]
    for cipher, expected_events, expected_risk in (
        ([row, row], [0, 2, 0], [5, 4, 1]),
        ([row, branch, row[:3]], [0, 2, 1], [8, 7, 3]),
    ):
        result = counts(cipher)
        assert result == oracle(cipher)
        assert result["events"][:3] == expected_events and result["risk"][:3] == expected_risk
    long_row = list(range(61)) + [0, 2]
    assert counts([long_row]) == oracle([long_row])
    assert counts([long_row])["events"][-1] == 1
    assert counts([long_row])["risk"][-1] == 3
    rng = Random(seed("counter-fixtures"))
    for index in range(60):
        root = rng.choices(range(5 + index % 7), k=index % 19)
        cipher = [root + rng.choices(range(5 + index % 7), k=rng.randrange(0, 90))
                  for _ in range(4)]
        assert counts(cipher) == oracle(cipher)
        assert counts(cipher) == counts(cipher[::-1])
        assert counts(cipher) == counts([[123 + glyph for glyph in line] for line in cipher])
    return dict(branch_examples=2, cutoff_example=1, seeded_oracle_cases=60,
                reverse_body_order_and_glyph_relabel_checks=120)


def mechanics_checks():
    updates = 0
    for position, reader in product(range(N), range(1, N)):
        predicted = (0 if position == reader else N - 1 if position == 0
                     else position - 1 if position > reader else position)
        assert brute_update(IDENTITY, reader, "front")[predicted] == position
        updates += 1
    return updates


def stage0():
    begin(0)
    reviewed = ledger()
    checked = roundtrips()
    counter = count_checks()
    archived = archive_count()
    movement_checks = mechanics_checks()
    checkpoint("STAGE0", "PASS", ledger=reviewed, roundtrips=checked, counter=counter,
               all_return_replay=archived, front_card_position_checks=movement_checks,
               control_regeneration=archive_controls(), raw_eye_reads=0,
               revision=git("rev-parse", "HEAD").decode().strip(),
               allowlist=[str(path.relative_to(ROOT)) for path in PINS],
               reserved_eye_input=str(EYE.relative_to(ROOT)), free_disk_bytes=free_disk())


@cache
def corpus(stage):
    from sa1800_sources import split_book
    specs = read(OUT / "SOURCES.json")["selected"]
    bodies = {book["id"]: split_book(read_book(book, WORK), stage)
              for language in LANGUAGES for book in specs[language]}
    return specs, Practice(frame(), bodies)


def shuffle_letters(text, label):
    """Shuffle only the post-branch plaintext suffix under the same physical rule."""
    rng = Random(seed(*label, "letter-order"))
    fixed = [0] * len(text)
    for left, right, depth in frame()["opening_pairs"]:
        fixed[left] = max(fixed[left], depth + 1)
        fixed[right] = max(fixed[right], depth + 1)
    shuffled = []
    for body, length in zip(text, fixed, strict=True):
        tail = body[length:]
        rng.shuffle(tail)
        shuffled.append(body[:length] + tail)
    assert shuffled != text
    assert prefix_lengths(shuffled) == prefix_lengths(text)
    assert all(Counter(a) == Counter(b) for a, b in zip(text, shuffled, strict=True))
    return shuffled


def profile(cipher, audit=False):
    assert prefix_lengths(cipher) == [tuple(row) for row in frame()["opening_pairs"]]
    result = counts(cipher)
    assert result["events"][0] == 0 and result["risk"][0] == 917
    if audit:
        assert result == oracle(cipher)
        renaming = Random(seed("rename")).sample(IDENTITY, N)
        assert result == counts([[renaming[glyph] for glyph in body] for body in cipher])
    return result


def draw(stage, language, index, modes, audit=False):
    check()
    label = (stage, language, index)
    books, practice = corpus(stage)
    book = books[language][index % len(books[language])]
    text, offsets = practice.source(book, seed(*label, "source"))
    reset = Random(seed(*label, "naming")).sample(IDENTITY, N)
    for bank_attempt in range(DRAW_CAP):
        check()
        readers = bank("no-adjacent", seed(*label, bank_attempt, "bank"))
        if 0 not in readers:
            break
    else:
        raise RuntimeError("Origin-free reader bank draw cap")
    transitions = {(a, b) for body in text for a, b in zip(body, body[1:])}
    for w4_attempt in range(DRAW_CAP):
        check()
        rng = Random(seed(*label, w4_attempt, "W4"))
        moves = [proposal("W4", token, rng) for token in range(27)]
        if all((moves[a][readers[b]] + 1) % N != readers[a] for a, b in transitions):
            break
    else:
        raise RuntimeError("Natural zero-double W4 move draw cap for the matched layout")
    rows = {"advance": [IDENTITY] * 27, "W4": moves}
    results = {mode: profile(practice.replay(text, reset, move_rows, readers), audit)
               for mode, move_rows in rows.items()}
    if modes:
        shuffled = shuffle_letters(text, label)
        for mode in modes:
            move_rows = full_moves(mode, readers)
            results[mode] = profile(practice.replay(text, reset, move_rows, readers), audit)
            cipher = encrypt(shuffled, reset, move_rows, readers)
            assert decrypt(cipher, reset, move_rows, readers) == shuffled
            results[f"{mode}_shuffle"] = profile(cipher, audit)
    return dict(language=language, index=index, source=dict(book=book["id"], offsets=offsets),
                bank_attempts=bank_attempt+1, w4_attempts=w4_attempt+1, profiles=results)


def train(primary):
    summaries, fitted, calibration = {}, {}, {}
    for language in LANGUAGES:
        rows = [draw(1, language, index, (primary,), audit=index == 0) for index in range(TRAINING)]
        fitted[language] = {mode: pooled([row["profiles"][mode] for row in rows])
                            for mode in rows[0]["profiles"]}
        summaries[language] = dict(pooled=fitted[language], cases_sha256=digest(rows),
                                   total_bank_draws=sum(r["bank_attempts"] for r in rows),
                                   total_w4_draws=sum(r["w4_attempts"] for r in rows))
        calibration[language] = rows
    hazards = {mode: mix([rates(fitted[lang][mode]) for lang in LANGUAGES])
               for mode in fitted[LANGUAGES[0]]}
    baseline = mix([hazards[mode] for mode in CONTROLS])
    weights = coefficients(hazards[primary], baseline)
    quantiles = {}
    for language, rows in calibration.items():
        quantiles[language] = {}
        calibration_scores = summaries[language]["calibration_scores"] = {}
        for mode in (*CONTROLS, f"{primary}_shuffle"):
            values = sorted(score(row["profiles"][mode], weights) for row in rows)
            calibration_scores[mode] = values
            cutoff = values[ceil(TRAINING * CALIBRATION_QUANTILE) - 1]
            quantiles[language][mode] = cutoff
    threshold = max(cutoff for cell in quantiles.values() for cutoff in cell.values())
    return summaries, hazards, weights, quantiles, threshold


def freeze():
    begin(1)
    previous = read(OUT / "STAGE0.json")
    assert previous["status"] == "PASS"
    primary = "front" if previous["ledger"]["exact_prior_step"] is None else "hop2"
    sources = OUT / "SOURCES.json"
    if not sources.exists():
        with patch.object(sa1800_sources, "CANDIDATES", CANDIDATES):
            checkpoint("SOURCES", "AUDITED", **select(WORK, previous["revision"], check))
    summaries, hazards, weights, quantiles, threshold = train(primary)
    checkpoint("TRAINING", "COMPLETE", draws_per_language=TRAINING, cells=summaries,
               rates=hazards, calibration_quantiles=quantiles, threshold=threshold)
    checkpoint("FREEZE", "FROZEN_BEFORE_PILOT", primary=primary,
               secondary=next(mode for mode in MODES if mode != primary),
               gap_range=[1, MAX_GAP], workers=1, weights=weights, threshold=threshold,
               cohort_sizes=dict(training=TRAINING, pilot=PILOT, eye_reference=EYE_REFERENCE),
               prior_exposure=("All nine published lengths, opening pairs, copy windows, zero doubles and "
                               "1799/1800 all-return counts. Earlier first-return summaries used other "
                               "rules. No Eye first-return hazard or score was computed for this freeze."),
               risk=("At each gap g, count the start once per distinct prefix through its trial endpoint "
                     "t+g when the glyph has not previously recurred. A shared trial before a fork is "
                     "counted once, and each distinct branch contributes its own later trials. Ends censor."),
               mechanism=("With site 0 excluded, the emitted front card is at 0 at g=1 and at 82 at g=2. "
                          "Before the next return it stays put if its site p is below the currently read "
                          "site r, and moves one left when p>r. By g<=60 its support is confined to "
                          "[84-g,82] for g>=2. Thus front suppresses gaps before the first high-site "
                          "reader is reachable and concentrates early returns near that reader, with "
                          "plateaus when its motion stalls. Pure advance instead reads the card at "
                          "(r_initial-g) mod 83 and its g=2 support depends on all two-site spacings. "
                          "Gap 1 is zero in both; beyond it signs vary with the bank and text."),
               score=("Sum across 60 gaps of events*log(h_front/h_null) plus "
                      "(risk-events)*log((1-h_front)/(1-h_null)). Jeffreys smoothing per language "
                      "and rule, then average languages equally and pure/W4 equally in the null. "
                      "The picked primary is the numerator; no independence claim is made for trials."),
               calibration=("Strictly above the largest of the six within-language, within-null "
                            "nearest-rank training 95th percentiles (pure, W4 and same-rule letter shuffle)."),
               pilot_rule=("Each primary case must clear the strict training cutoff and beat its matched "
                           "control to count against that group. Require >=8/10 against each group in "
                           "each language. Independently require <=1/10 threshold crossings in each "
                           "language and each of pure, W4 and same-rule letter shuffle. The secondary "
                           "rule uses the same score and cutoff and cannot authorize Eye access."),
               generation=("Three disjoint book thirds and distinct SHA-256 seed domains. New books "
                           "audited against tracked public provenance. Both model arms and controls "
                           "share source, 27-reader bank and reset naming within each index. Reject "
                           "non-adjacent banks containing site 0 for all arms; at fixed bank/text take "
                           "the first W4 move table with zero doubles anywhere in the nine bodies. "
                           "W4 uses the step 1799 identity row for letter 0 and four-card derangements elsewhere."),
               shuffles=("Shuffle the letter order within each plaintext suffix after the longest "
                         "shared opening and its first divergent letter, then encrypt with the "
                         "same rule, bank and reset. Preserve per-body letter counts and exact openings."),
               eye_rule=("Only after primary passes. Seal 200 new third-fold panels paired across pure "
                         "and W4 in each language, then one read and one scalar score on the Eyes using "
                         "step 1799 framing. Use upper plus-one inclusive tails per cell and report "
                         "their maximum. Require score above the cutoff and all four p <= .01 to draft "
                         "a protocol. Rank gap contributions by absolute Eye-minus-control mean points."),
               eye_input=dict(path=str(EYE.relative_to(ROOT)), message_names=NAMES, skip=1),
               dependencies=[pin(path) for path in (*PINS, sources, OUT / "TRAINING.json", OUT / "STAGE0.json")],
               raw_eye_reads=0)
    checkpoint("STAGE1", "FROZEN", freeze=pin(OUT / "FREEZE.json"), raw_eye_reads=0)


def pushed_freeze():
    frozen = read(OUT / "FREEZE.json")
    assert read(OUT / "STAGE1.json")["status"] == "FROZEN"
    verify(read(OUT / "STAGE1.json")["freeze"])
    remote = git("ls-remote", "origin", "refs/heads/main").decode().split()[0]
    for spec in frozen["dependencies"]:
        verify(spec)
    remote_path = (OUT / "FREEZE.json").relative_to(ROOT)
    # A remote head newer than our latest fetch may already include the freeze.
    git("fetch", "origin", "main")
    latest = git("rev-parse", "FETCH_HEAD").decode().strip()
    assert git("show", f"{latest}:{remote_path}") == (OUT / "FREEZE.json").read_bytes()
    return frozen, latest, remote


def pilots(cases, frozen):
    threshold = frozen["threshold"]
    for row in cases:
        row["scores"] = {mode: score(values, frozen["weights"]) for mode, values in row["profiles"].items()}
        row["alarms"] = {mode: value > threshold for mode, value in row["scores"].items()}
    decisions = {}
    for mode in MODES:
        decisions[mode] = {}
        for language in LANGUAGES:
            available = [r for r in cases if r["language"] == language]
            hits = {law: sum(r["alarms"][mode] and r["scores"][mode] > r["scores"][law]
                             for r in available) for law in CONTROLS}
            alarms = {law: sum(r["alarms"][law] for r in available)
                      for law in (*CONTROLS, f"{mode}_shuffle")}
            paired_wins = {law: sum(r["scores"][mode] > r["scores"][law] for r in available)
                           for law in CONTROLS}
            decisions[mode][language] = dict(
                hits=hits, alarms=alarms, paired_wins_before_cutoff=paired_wins,
                threshold_crossings=sum(r["alarms"][mode] for r in available),
                passes=(len(available) == PILOT and min(hits.values()) >= 8 and max(alarms.values()) <= 1))
    return decisions


def stage2():
    begin(2)
    frozen, pushed, advertised = pushed_freeze()
    assert not (OUT / "STAGE2.json").exists()
    cases = [draw(2, lang, index, MODES, audit=index == 0)
             for lang, index in product(LANGUAGES, range(PILOT))]
    decisions = pilots(cases, frozen)
    powered = all(entry["passes"] for entry in decisions[frozen["primary"]].values())
    checkpoint("STAGE2", "PASS" if powered else "FAIL_NO_POWER",
               verified_origin_commit=pushed, advertised_origin_before_fetch=advertised,
               decisions=decisions, cases=cases, raw_eye_reads=0)


def rank_gaps(eye, reference, weights):
    target = contribution(eye, weights)
    other = [contribution(control, weights) for control in reference]
    ranks = []
    for j, points in enumerate(target):
        mean = fsum(row[j] for row in other) / len(other)
        ranks.append(dict(gap=j+1, contribution=points, null_mean=mean, delta=points-mean))
    return sorted(ranks, key=lambda row: (-abs(row["delta"]), row["gap"]))


def stage3():
    begin(3)
    pilot = read(OUT / "STAGE2.json")
    if pilot["status"] != "PASS":
        checkpoint("STAGE3", "SKIPPED_FAILED_PILOT", raw_eye_reads=0, score_evaluations=0)
        return
    frozen, pushed, _ = pushed_freeze()
    cohorts = {}
    reference = []
    for language in LANGUAGES:
        rows = [draw(3, language, index, (), audit=index == 0)
                for index in range(EYE_REFERENCE)]
        cohorts[language] = rows
        for law in CONTROLS:
            profiles = [row["profiles"][law] for row in rows]
            reference.append(dict(language=language, law=law, count=len(profiles),
                                  pooled=pooled(profiles), profiles_sha256=digest(profiles),
                                  scores=[score(row, frozen["weights"]) for row in profiles]))
    checkpoint("EYE_CONTROLS", "SEALED_BEFORE_EYE", cells=reference, raw_eye_reads=0)
    check()
    with (WORK / "eye_read_started").open("x") as stream:
        stream.write(pushed + "\n")
    messages = read(EYE)["messages"]
    cipher = [messages[name]["values"][1:] for name in frozen["eye_input"]["message_names"]]
    assert list(map(len, cipher)) == frame()["lengths"]
    legacy = count_profile(cipher, N)
    assert (int(legacy["equal"].sum()), int(legacy["possible"].sum())) == (678, 57686)
    eye = profile(cipher, audit=False)
    value = score(eye, frozen["weights"])
    comparisons = []
    for cell in reference:
        lang, law = cell["language"], cell["law"]
        profiles = [row["profiles"][law] for row in cohorts[lang]]
        comparisons.append(dict(language=lang, law=law,
                                **placement(value, cell["scores"]),
                                gaps=rank_gaps(eye, profiles, frozen["weights"])))
    tail = max(row["upper_p"] for row in comparisons)
    checkpoint("STAGE3", "MEASURED_ONCE", eye=eye, score=value, upper_p_max=tail,
               passes=tail <= EYE_ALPHA and value > frozen["threshold"], raw_eye_reads=1,
               score_evaluations=1, comparisons=comparisons, freeze_origin=pushed,
               controls=pin(OUT / "EYE_CONTROLS.json"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("0", "1", "2", "3"))
    {"0": stage0, "1": freeze, "2": stage2, "3": stage3}[p.parse_args().stage]()
