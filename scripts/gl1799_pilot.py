"""Run and reproduce the frozen full-profile practice pilot."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
from random import Random

from ft1578_runtime import ROOT, environment, pin, read, verify
from gl1799_runtime import OUT, WORK, check_time, checkpoint, deadline, git

environment(WORK / "tmp")
import numpy as np

from el1774_model import Practice, THREE_CYCLES, TWO_SWAPS
from el1774_run import FRAME
from gl1799_profile import conservative_rank, count_profile, difference_distribution, score_maps
from gl1799_sources import audit_books, load_book
from ls1748_data import encode
from nj1775_model import N, SITES, bank, practice_draw, separated
from nj1775_run import setup_practice
from rr1769_measure import rotation

LAWS = ("L1249", "W4")
LANGUAGES = ("en", "fi")
PILOT_COUNT = 10
DECOYS = 1000
TOP_RANK = 10
WIDTH = {"L1249": (3 * THREE_CYCLES + 4 * TWO_SWAPS) / (1 + THREE_CYCLES + TWO_SWAPS), "W4": 4}
PROFILE_INPUTS = ("equal_by_gap", "possible_by_gap", "equal", "possible", "cuts")
NOADJ = ROOT / "results/noadj_1775_20261125/PROTOCOL.json"
OLD_PROFILE = ROOT / "results/idprior_1319_20261111/POWER.json"
PINS = (
    FRAME, NOADJ, OLD_PROFILE, *(ROOT / "scripts" / name for name in (
        "gl1799_pilot.py", "gl1799_profile.py", "gl1799_sources.py", "gl1799_runtime.py",
        "el1774_model.py", "fm1577_common.py", "nj1775_model.py", "nj1775_run.py",
        "cz1759_packets.py", "cz1759_sources.py", "rr1769_measure.py",
        "cz1760_packets.py", "ls1748_data.py",
    )),
)


def seed(*parts):
    label = "/".join(("GAPLAYOUT1799", *map(str, parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "big")


def lower_index_sets(cipher):
    """Slow independent prefix-history oracle for one practice ciphertext."""
    seen = set()
    equal = Counter()
    possible = Counter()
    for row in cipher:
        for end in range(1, len(row)):
            prefix = tuple(row[:end + 1])
            for start in range(end):
                gap = end - start
                sig = prefix, start
                if sig not in seen:
                    seen.add(sig)
                    possible[gap] += 1
                    equal[gap] += row[start] == row[end]
    return equal, possible


def b1():
    limit = deadline("B1")
    archived = read(OLD_PROFILE)["eye"]
    older_sum = sum(archived["by_gap"].values())
    assert older_sum == archived["forbidden_returns"] == -archived["score"] == 138
    protocol = read(NOADJ)
    practice = setup_practice(protocol["books"], allow_restore=False)
    _, index_step = rotation()
    # With glyph=reset[site + step*t], card motion is -step in reader coordinates.
    card_advance = -index_step
    controls = []
    for lang, index in product(LANGUAGES, range(4)):
        check_time(limit)
        book = protocol["books"][f"{lang}{index % 2}"]
        text, _ = practice.source(book, seed("B1", lang, index, "source"))
        sites = bank("no-adjacent", seed("B1", lang, index, "bank"))
        assert separated(sites, N)
        stats, cipher = practice_draw(practice, text, "identity", sites,
                                      seed("B1", lang, index, "key"))
        assert stats["doubles"] == 0
        profile = count_profile(cipher, N)
        assert profile["equal"][0] > 0 and profile["equal"][1] == profile["equal"][N - 1] == 0
        assert np.count_nonzero(profile["possible"]) == N
        equal, opportunities = lower_index_sets(cipher)
        assert np.array_equal(profile["equal_by_gap"], [equal[i] for i in range(max(map(len, cipher)))])
        assert np.array_equal(profile["possible_by_gap"],
                              [opportunities[i] for i in range(max(map(len, cipher)))])
        differences = {(b - a) % N for a in sites for b in sites}
        assert all((card_advance * int(r)) % N in differences for r in np.flatnonzero(profile["equal"]))
        checked = 0
        for tokens, glyphs in zip(text, cipher, strict=True):
            for j, y in enumerate(tokens):
                for i, x in enumerate(tokens[:j]):
                    assert (glyphs[i] == glyphs[j]) == (
                        (sites[y] - sites[x] - card_advance * (j-i)) % N == 0)
                    checked += 1
        perm = Random(seed("B1", lang, index, "relabel")).sample(range(N), N)
        renamed = count_profile([[perm[g] for g in row] for row in cipher], N)
        assert all(np.array_equal(profile[key], renamed[key]) for key in PROFILE_INPUTS)
        weights = np.arange(1, len(sites) + 1, dtype=float)
        weights /= weights.sum()
        direct = np.zeros(N)
        for a, pa in zip(sites, weights, strict=True):
            for b, pb in zip(sites, weights, strict=True):
                direct[(b-a) % N] += pa * pb
        transformed = tuple((13 - s) % N for s in sites)
        assert np.allclose(difference_distribution([sites, transformed], weights, N), direct,
                           rtol=0, atol=1e-15)
        controls.append(dict(language=lang, index=index, pure_returns=int(profile["equal"].sum()),
                             opportunities=int(profile["possible"].sum()),
                             all_directed_pair_checks=checked, difference_set_size=len(differences),
                             glyph_relabelling_and_history_oracle="PASS"))
    checkpoint("B1", status="PASS", historical_1319_expected=138,
               historical_1319_per_gap_sum=older_sum, historical_1319_read_scope="committed receipt only",
               reset_index_step=index_step, card_advance=card_advance,
               synthetic_characters=len(controls) * 1027, practice=controls, eye_raw_reads=0)


def freeze():
    limit = deadline("B2")
    revision = git("rev-parse", "origin/main").decode().strip()
    books = audit_books(revision, limit)
    freq = {}
    for lang, records in books["selected"].items():
        counts = np.bincount(list(encode(load_book(records["reference"]), len(SITES))), minlength=len(SITES))
        assert len(counts) == len(SITES) and counts.sum() > counts[0]
        freq[lang] = counts.tolist()
    assert not (OUT / "PILOT.json").exists()
    checkpoint(
        "PILOT_PROTOCOL", status="FROZEN_BEFORE_DRAWS", stage_deadline_awake=limit,
        families=LAWS, languages=LANGUAGES, sample_per_cell=PILOT_COUNT, decoys=DECOYS,
        assigned_bank="Uniform ordered non-adjacent 27-site maps from step 1775",
        length_openings="Step 1775 unconditioned decks with step 1761 length, opening and copy-window framing",
        p="Empirical held-out book frequencies in the step 1775 alphabet order", frequency_counts=freq,
        books=books, seed_rule="64 high bits SHA-256 of slash-joined GAPLAYOUT1799 and purpose labels",
        score=("Multinomial log likelihood conditional on the total return count. Per gap g, weight "
               "p(x)p(y) masses at cyclic reader differences by (1-(1-p(row 0))*width/83)^g. "
               "Row 0 has its move pinned to identity. Use phase probability "
               "1/83 for the complement. Sum opportunity-weighted contributions by residue and normalize."),
        width=WIDTH, candidate_pool="Planted map plus 1000 independently drawn decoys",
        independent_control="New independently drawn candidate ranked against same 1000 decoys on plant ciphertext",
        free_control="Same source, ordered bank and reset seed under raw step 1775 C0nd, scored as the small-move law",
        ties="Conservative ranks with tolerance 1e-10 natural log units",
        gate=("A family needs planted rank <= 10 in >= 8/10 cases in each language and "
              "each control needs rank <= 10 in <= 1/10 cases in each language. Stop B3 and B4 on failure."),
        pinned=[pin(path) for path in PINS], eye_raw_reads=0,
    )


def ready_protocol():
    protocol = read(OUT / "PILOT_PROTOCOL.json")
    for spec in protocol["pinned"]:
        verify(spec)
    return protocol


def serialize_profile(profile):
    return {k: list(map(int, profile[k])) for k in PROFILE_INPUTS}


def pilot_rows(protocol, limit):
    books = protocol["books"]["selected"]
    sources = {entry["plant"]["id"]: load_book(entry["plant"]) for entry in books.values()}
    practice = Practice(read(FRAME)["framing"], sources)
    rows = []
    for law, lang, i in product(LAWS, LANGUAGES, range(PILOT_COUNT)):
        check_time(limit)
        freq = np.array(protocol["frequency_counts"][lang], dtype=float)
        freq /= freq.sum()
        draw = ("B2", law, lang, i)
        book = books[lang]["plant"]
        text, offsets = practice.source(book, seed(*draw, "source"))
        planted = bank("no-adjacent", seed(*draw, "planted"))
        alternative = bank("no-adjacent", seed(*draw, "independent"))
        decoys = [bank("no-adjacent", seed(*draw, "decoy", j)) for j in range(DECOYS)]
        key_seed = seed(*draw, "key")
        plant_stats, glyphs = practice_draw(practice, text, law, planted, key_seed)
        free_stats, free_glyphs = practice_draw(practice, text, "C0nd", planted, key_seed)
        profile = count_profile(glyphs, N)
        free_profile = count_profile(free_glyphs, N)
        assert np.array_equal(profile["possible_by_gap"], free_profile["possible_by_gap"])
        maps = [planted, alternative, *decoys]
        scores = score_maps(profile, maps, freq, N, WIDTH[law])
        free = score_maps(free_profile, [planted, *decoys], freq, N, WIDTH[law])
        ranks = dict(planted=conservative_rank(np.r_[scores[0], scores[2:]]),
                     independent=conservative_rank(scores[1:]), free=conservative_rank(free))
        rows.append(dict(law=law, language=lang, index=i, book=book["id"], offsets=offsets,
                         ranks=ranks, scores=dict(planted=float(scores[0]), independent=float(scores[1]),
                                                 free=float(free[0])),
                         zero_doubles=dict(planted=plant_stats["doubles"] == 0, free=free_stats["doubles"] == 0),
                         planted_profile=serialize_profile(profile), free_profile=serialize_profile(free_profile)))
    return rows


def summarize(rows):
    counts = {}
    for law in LAWS:
        counts[law] = {}
        for lang in LANGUAGES:
            here = [row for row in rows if (row["law"], row["language"]) == (law, lang)]
            assert len(here) == PILOT_COUNT
            counts[law][lang] = {name: sum(r["ranks"][name] <= TOP_RANK for r in here)
                                 for name in ("planted", "independent", "free")}
    passing = [law for law, cells in counts.items() if all(
        arm["planted"] >= 8 and arm["independent"] <= 1 and arm["free"] <= 1 for arm in cells.values())]
    return counts, passing


def pilot():
    protocol = ready_protocol()
    rows = pilot_rows(protocol, protocol["stage_deadline_awake"])
    counts, passing = summarize(rows)
    result = checkpoint("PILOT", status="PASS" if passing else "POWER_STOP", counts=counts,
                        passing_families=passing, rows=rows, eye_raw_reads=0)
    checkpoint("B2", status=result["status"], top_1_percent=counts, cards=N,
               cases=len(rows), prompt_controls_per_case=2, passing_families=passing,
               pilot_protocol=pin(OUT / "PILOT_PROTOCOL.json"), pilot=pin(OUT / "PILOT.json"))
    print(counts, passing, flush=True)


def replay():
    from ft1578_runtime import awake

    rows = pilot_rows(ready_protocol(), awake() + 600)
    expected = read(OUT / "PILOT.json")
    assert rows == expected["rows"]
    assert summarize(rows) == (expected["counts"], expected["passing_families"])
    checkpoint("PILOT_REPLAY", status="PASS", rows=len(rows), exact_serialized_row_match=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("b1", "freeze", "pilot", "replay"))
    {"b1": b1, "freeze": freeze, "pilot": pilot, "replay": replay}[parser.parse_args().stage]()
