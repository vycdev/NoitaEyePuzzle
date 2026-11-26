"""Measure the frozen gap profile once, with no Eye bank or key search."""

import argparse
from itertools import product

from ft1578_runtime import ROOT, environment, pin, read, verify
from gl1799_runtime import OUT, WORK, check_time, checkpoint, deadline, git

environment(WORK / "tmp")
import numpy as np

from el1774_model import Practice
from gl1799_pilot import FRAME, LANGUAGES, LAWS, N, OLD_PROFILE, ready_protocol, seed, serialize_profile
from gl1799_profile import count_profile
from gl1799_sources import load_book
from nj1775_model import bank, practice_draw

EYE = ROOT / "data/derived/messages.json"
BODIES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
COUNT = 200
ALPHA = 0.05
LOCK = WORK / "B4_eye_read_started"


def control_profile(practice, book, law, lang, index, limit):
    draw = ("B4", law, lang, index)
    text, _ = practice.source(book, seed(*draw, "source"))
    for attempt in range(64):
        check_time(limit)
        readers = bank("no-adjacent", seed(*draw, attempt, "bank"))
        stats, ciphertext = practice_draw(practice, text, law, readers, seed(*draw, attempt, "key"))
        if stats["doubles"] == 0:
            return count_profile(ciphertext, N), attempt + 1
    raise RuntimeError(f"No zero-double draw within 64 paired keys for {draw}")


def stage_controls(protocol, limit):
    book_specs = protocol["books"]["selected"]
    bodies = {s["plant"]["id"]: load_book(s["plant"]) for s in book_specs.values()}
    practice = Practice(read(FRAME)["framing"], bodies)
    old = read(OLD_PROFILE)["eye"]
    possible = None
    cells = []
    for law, lang in product(LAWS, LANGUAGES):
        book = book_specs[lang]["plant"]
        returned, attempts = [], []
        for i in range(COUNT):
            profile, tries = control_profile(practice, book, law, lang, i, limit)
            if possible is None:
                possible = profile["possible"].tolist()
            assert profile["possible"].tolist() == possible and profile["cuts"] == old["cuts"]
            returned.append(profile["equal"].tolist())
            attempts.append(tries)
        cells.append(dict(law=law, language=lang, book=book["id"], profiles=returned, attempts=attempts))
    return dict(count=COUNT, possible=possible, cells=cells)


def freeze():
    assert read(OUT / "B2.json")["status"] == "PASS"
    limit = deadline("B4")
    pilot = ready_protocol()
    assert not (OUT / "B4_PROTOCOL.json").exists() and not LOCK.exists()
    controls = stage_controls(pilot, limit)
    synthetic = checkpoint("B4_CONTROLS", status="SEALED_SYNTHETIC", **controls)
    check_time(limit)
    checkpoint(
        "B4_PROTOCOL", status="FROZEN_BEFORE_EYE", deadline_awake=limit,
        eye_path=str(EYE.relative_to(ROOT)), bodies=BODIES, skip_values_per_message=1,
        prior_exposure=("All nine lengths and shared openings, no adjacent equalities, previously published "
                        "1319 per-gap counts at gaps 4,7,...,40, and the aggregate facts 79,80."),
        new_prediction=("Locate the full 83-residue within-body profile against 200 fresh matched decks "
                        "per law and language. Neither the historical receipt nor earlier floors evaluated this profile."),
        controls=pin(OUT / "B4_CONTROLS.json"), cells=len(synthetic["cells"]),
        control_population=("1775 random non-adjacent banks and raw L1249 or W4 move rows from B2 plant "
                            "books, new seeds, keep the first natural no-double draw per text, cap 64 keys."),
        residue_statistic=("Two-sided max-T over 83 residues within each law-language cell. Compare 201 "
                           "exchangeable leave-one-out standardized residual vectors. For each vector, center "
                           "and scale each count on the other 200 rows using sample standard deviation with "
                           "a 0.5-count floor. Calibrate each absolute Eye residual against the 200 synthetic "
                           "rowwise maximum absolute residuals. Use ties as extreme and plus-one tails."),
        flatness_statistic=("Pearson dispersion against a constant return rate per opportunity, conditioning "
                            "on each profile's own total returns. Use empirical upper tail with plus one."),
        threshold=ALPHA, interpretation=("Flag a signed residue at adjusted p <= .05 per cell. Also report "
                                        "signs consistent in all four comparisons. The measurement has no bank fit."),
        score_use="Count-only comparison. The B3 likelihood, bank ranks and weight are excluded.",
        code=[pin(ROOT / "scripts/gl1799_eye.py"), pin(ROOT / "scripts/gl1799_profile.py")],
        power=pin(OUT / "B2.json"), pilot=pin(OUT / "PILOT_PROTOCOL.json"),
        legacy_receipt=pin(OLD_PROFILE), eye_raw_reads=0,
    )
    print("B4 controls ready for pushed freeze", flush=True)


def assert_pushed():
    rev = git("ls-remote", "origin", "refs/heads/main").decode().split()[0]
    if git("rev-parse", "origin/main").decode().strip() != rev:
        git("fetch", "origin", "main")
    rev = git("rev-parse", "origin/main").decode().strip()
    for name in ("B4_PROTOCOL.json", "B4_CONTROLS.json"):
        path = OUT / name
        assert git("show", f"{rev}:{path.relative_to(ROOT)}") == path.read_bytes()
    return rev


def measure_once(frozen, pushed):
    assert frozen["eye_path"] == str(EYE.relative_to(ROOT)) and frozen["bodies"] == list(BODIES)
    assert frozen["skip_values_per_message"] == 1
    assert not (OUT / "EYE_PROFILE.json").exists(), "Eye profile was already measured"
    check_time(frozen["deadline_awake"])
    with LOCK.open("x") as stream:
        stream.write(pushed + "\n")
    messages = read(EYE)["messages"]
    ciphertext = [messages[name]["values"][frozen["skip_values_per_message"]:] for name in BODIES]
    frame = read(FRAME)["framing"]
    assert list(map(len, ciphertext)) == frame["lengths"]
    profile = serialize_profile(count_profile(ciphertext, N))
    old = read(OLD_PROFILE)["eye"]
    assert profile["cuts"] == old["cuts"]
    assert {k: profile["equal_by_gap"][int(k)] for k in old["by_gap"]} == old["by_gap"]
    assert profile["equal_by_gap"][1] == 0
    checkpoint("EYE_PROFILE", status="MEASURED_ONCE", freeze_origin=pushed, **profile, eye_raw_reads=1)


def compare_cell(values, observed, opportunities):
    counts = np.asarray([observed, *values], dtype=float)
    assert counts.shape == (COUNT + 1, N)
    expected = (counts.sum(axis=0) - counts) / COUNT
    square = ((counts ** 2).sum(axis=0) - counts ** 2 - COUNT * expected ** 2) / (COUNT - 1)
    z = (counts - expected) / np.sqrt(np.maximum(square, .25))
    max_t = np.abs(z[1:]).max(axis=1)
    p = (1 + (max_t[:, None] >= np.abs(z[0])).sum(axis=0)) / (COUNT + 1)
    enriched = np.flatnonzero((p <= ALPHA) & (z[0] > 0)).tolist()
    depleted = np.flatnonzero((p <= ALPHA) & (z[0] < 0)).tolist()
    weights = np.asarray(opportunities, dtype=float)
    assert np.all(weights > 0)
    null = counts.sum(axis=1, keepdims=True) * (weights / weights.sum())
    assert np.all(null > 0)
    dispersion = ((counts - null) ** 2 / null).sum(axis=1)
    synthetic_dispersion = dispersion[1:]
    return dict(enriched=enriched, depleted=depleted,
                max_t_p=(1 + int(np.count_nonzero(max_t >= np.abs(z[0]).max()))) / (COUNT + 1),
                dispersion=dict(eye=float(dispersion[0]),
                                control_central_90=np.quantile(synthetic_dispersion, (.05, .95)).tolist(),
                                upper_p=(1 + int(np.count_nonzero(synthetic_dispersion >= dispersion[0]))) / (COUNT + 1)),
                by_residue=[dict(residue=i, eye=int(counts[0, i]), mean=float(expected[0, i]),
                                 adjusted_p=float(p[i]), z=float(z[0, i])) for i in range(N)])


def analyze(frozen):
    controls = read(OUT / "B4_CONTROLS.json")
    eye = read(OUT / "EYE_PROFILE.json")
    assert controls["possible"] == eye["possible"]
    cells = []
    for entry in controls["cells"]:
        check_time(frozen["deadline_awake"])
        comparison = compare_cell(entry["profiles"], eye["equal"], eye["possible"])
        cells.append(dict(law=entry["law"], language=entry["language"], **comparison))
    consistently_enriched = sorted(set.intersection(*(set(row["enriched"]) for row in cells)))
    consistently_depleted = sorted(set.intersection(*(set(row["depleted"]) for row in cells)))
    checkpoint("B4", status="MEASURED", eye_raw_reads=1, total_returns=sum(eye["equal"]),
               opportunities=sum(eye["possible"]), controls_per_cell=COUNT, cells=cells,
               consistently_enriched=consistently_enriched, consistently_depleted=consistently_depleted,
               reader_or_key_fits=0)
    for row in cells:
        print(row["law"], row["language"], "enriched", row["enriched"], "depleted", row["depleted"],
              "dispersion upper p", row["dispersion"]["upper_p"], flush=True)


def run():
    frozen = read(OUT / "B4_PROTOCOL.json")
    assert frozen["status"] == "FROZEN_BEFORE_EYE"
    assert read(OUT / "B2.json")["status"] == "PASS"
    ready_protocol()
    for pin_spec in (*frozen["code"], frozen["power"], frozen["pilot"], frozen["controls"],
                     frozen["legacy_receipt"]):
        verify(pin_spec)
    pushed = assert_pushed()
    measure_once(frozen, pushed)
    analyze(frozen)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "measure"))
    {"freeze": freeze, "measure": run}[parser.parse_args().stage]()
