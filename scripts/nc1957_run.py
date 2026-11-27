"""Run and record the frozen Noita field-start alphabet experiment."""

from collections import Counter
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from shutil import disk_usage
from subprocess import check_output
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

from cz1759_model import prefix_lengths, signature_hits
from nc1957_model import CARDS, SEAM_LIMIT, Frame, audit, exact_relabel, frame_code, layout
from nc1957_model import refill, score, select_check

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/newclass_1957_20261127"
FRAME = "results/commtrim_1761_20261125/PROTOCOL.json"
WINDOWS = "results/relabelwidth_1953_20261127/STAGE3.json"
EYE = "data/derived/trigrams.csv"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
PRACTICE_N = 20
NULL_N = 999
NULL_CAP = 200
LAWS = ("W4", "Separator16")
MODES = ("message", "blocks")
EXACT_ARMS = tuple(f"{law}/visible" for law in LAWS)
SOURCE_ARMS = tuple(f"{law}/source" for law in LAWS)
OWN_CODE = ("scripts/nc1957_run.py", "scripts/nc1957_model.py", "scripts/nc1957_geometry.py",
            "scripts/nc1957_decks.py")
PRACTICE_FILES = (*OWN_CODE, "scripts/cz1759_model.py", "scripts/el1774_model.py",
                  "scripts/fm1577_common.py", "scripts/nj1775_model.py", "scripts/ra1941_model.py", FRAME, WINDOWS)


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    assert not path.exists(), f"Receipt already exists: {path}"
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    temp.replace(path)


def git(*args):
    return check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT, text=True, timeout=60).strip()


def on_origin(*paths):
    branch = "refs/remotes/origin/main"
    commit = git("rev-parse", branch)
    for path in paths:
        assert git("rev-parse", f"{branch}:{path}") == git("hash-object", path), path
    return commit


def elapsed():
    start = read(OUT / "START.json")
    return clock_gettime(CLOCK_UPTIME_RAW) - start["start_awake"]


def tick():
    if elapsed() >= 9000:
        raise TimeoutError("9,000 awake seconds exhausted")


def checkpoint(stage, **fields):
    record = dict(utc=utc(), awake_seconds=round(elapsed(), 3),
                  cpu_seconds=round(process_time(), 6), **fields)
    write(OUT / f"{stage}.json", record)
    print(stage, record.get("status", ""), record["awake_seconds"], flush=True)
    return record


def digest(obj):
    return sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def file_hash(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()


def frame():
    source = read(ROOT / FRAME)["framing"]
    coords = read(ROOT / WINDOWS)["windows"]
    assert coords == sorted(source["planted_windows"])
    return Frame(tuple(source["lengths"]), tuple(map(tuple, source["opening_pairs"])), tuple(map(tuple, coords)))


def seed(label):
    return int.from_bytes(sha256(f"NEWCLASS1957/v1/{label}".encode()).digest()[:8], "big")


def draw_seeds():
    labels = ["plant", *EXACT_ARMS, *SOURCE_ARMS, *MODES]
    return {**{label: [seed(f"{label}/{index}") for index in range(PRACTICE_N)] for label in labels},
            "shared_profile": [19570000, seed("constrained-profile-backup")],
            "eye_nulls": seed("eye-null-stream"),
            "control_profiles": {law: [[19570024 + index, 19570044 + index],
                                        [seed(f"profile-key/{law}"), seed(f"profile/{law}")]]
                                 for index, law in enumerate(LAWS)}}


def freeze_practice():
    tick()
    assert disk_usage(ROOT).free >= 6 * 2**30
    on_origin(str((OUT / "SHORTLIST.md").relative_to(ROOT)))
    f = frame()
    checkpoint("PRACTICE_FREEZE", status="FROZEN_BEFORE_PILOT", seeds=draw_seeds(),
               sources={path: file_hash(path) for path in PRACTICE_FILES},
               lengths=f.lengths, forks=f.forks, windows=f.windows, seam_cells=sorted(f.seams()),
               case_count=PRACTICE_N, plant_pass_minimum=18, control_reject_minimum=10,
               threshold=SEAM_LIMIT, plant_violation_limit=0, eye_tail_count=NULL_N,
               eye_tail_mode="message", eye_null_attempt_cap_per_draw=NULL_CAP,
               eye_flag_max_lower_tail=.01, one_worker=True, raw_eye_reads=0,
               geometry_rule="The plant, visible-law arms and relabel nulls must detect all 18 anchors "
                             "at their published starts and widths. Record incidental extra windows. "
                             "The message relabel also preserves its parent’s complete window list. "
                             "The source-law arms plant all 18 as literal copies with no detector filter.",
               selection_rule="Shared profiles are frozen generators independent of the seam score. "
                              "Use the first feasible profile of the ordered structural seeds. "
                              "Refill and relabel acceptance depends only on framing and adjacent repeats.")


def verified_practice():
    path = OUT / "PRACTICE_FREEZE.json"
    origin = on_origin(str(path.relative_to(ROOT)), *OWN_CODE)
    frozen = read(path)
    assert all(file_hash(name) == pin for name, pin in frozen["sources"].items())
    return origin, frozen


def positive(base, f, random_seed):
    rng = Random(random_seed)
    naming = rng.sample(range(CARDS), CARDS)
    palette = set(naming[:SEAM_LIMIT])
    order = rng.sample(range(CARDS), CARDS)
    cipher = [[naming[g] for g in row] for row in base]
    trial, attempt = refill(cipher, f, rng, lambda i, t: range(CARDS), tick, NULL_CAP)
    source = frame_code(trial, f, order, palette, inverse=True)
    assert source == select_check(trial, f, order, palette)
    assert frame_code(source, f, order, palette, inverse=False) == trial
    return trial, attempt


def deck_control(law, f, random_seed):
    from el1774_model import paired_moves, universal_no_double
    from fm1577_common import decrypt, encrypt
    from nj1775_model import bank
    from ra1941_model import derangement

    rng = Random(random_seed)
    readers = bank("no-adjacent", rng.getrandbits(64))
    if law == "W4":
        reset, _, moves, _, _ = paired_moves(law, readers, readers, rng.getrandbits(64), tick)
        assert all(sum(a != b for a, b in enumerate(move)) == 4 for move in moves[1:])
    else:
        reset = rng.sample(range(CARDS), CARDS)
        while True:
            tick()
            move = derangement(rng, rng.sample(range(CARDS), 16))
            if universal_no_double(move, 26, readers):
                break
        assert sum(a != b for a, b in enumerate(move)) == 16
        moves = [list(range(CARDS))] * 26 + [move]
    assert all(universal_no_double(move, a, readers) for a, move in enumerate(moves))
    text = layout(f, rng)
    assert prefix_lengths(text) == list(f.forks)
    assert all(text[i][s:s + w] == text[j][t:t + w] for i, s, j, t, w in f.windows)
    cipher = encrypt(text, reset, moves, readers)
    decrypted = decrypt(cipher, reset, moves, readers)
    assert decrypted == text and encrypt(decrypted, reset, moves, readers) == cipher
    audit(cipher, f, False)
    return cipher


def pilot():
    from nc1957_decks import domains, exact_deck, exact_key
    from nc1957_geometry import profile

    origin, frozen = verified_practice()
    f = frame()
    checkpoint("PILOT_START", phase="AFTER_FREEZE_PUSH", origin=origin, free_bytes=disk_usage(ROOT).free)
    tick()
    assert disk_usage(ROOT).free >= 6 * 2**30
    def structural(options, law=None):
        failures = []
        for key_seed, profile_seed in options:
            tick()
            key = None if law is None else exact_key(law, key_seed, tick)
            allowed = None if key is None else domains(law, f, key)
            try:
                sheet, stats = profile(f, profile_seed, tick, allowed)
                return sheet, key, dict(stats, key_seed=key_seed, profile_seed=profile_seed,
                                        failed_profiles=failures)
            except TimeoutError as error:
                failures.append(dict(key_seed=key_seed, profile_seed=profile_seed, reason=str(error)))
        raise TimeoutError(f"Structural construction exhausted its recipes for {law}: {failures}")

    base, _, profile_stats = structural([(None, s) for s in frozen["seeds"]["shared_profile"]])
    controls = {law: structural(frozen["seeds"]["control_profiles"][law], law) for law in LAWS}
    rows = []
    for index in range(PRACTICE_N):
        tick()
        planted, attempts = positive(base, f, frozen["seeds"]["plant"][index])
        cohorts = [("plant", planted, attempts)]
        for mode in MODES:
            panel, attempts = exact_relabel(planted, f, Random(frozen["seeds"][mode][index]),
                                           mode, tick, NULL_CAP, full_profile=mode == "message")
            audit(panel, f, "anchors")
            cohorts.append((mode, panel, attempts))
        for law, exact_arm, source_arm in zip(LAWS, EXACT_ARMS, SOURCE_ARMS, strict=True):
            sheet, key, _ = controls[law]
            trial, attempts = exact_deck(sheet, f, key, law, frozen["seeds"][exact_arm][index], tick, NULL_CAP)
            cohorts.append((exact_arm, trial, attempts))
            cohorts.append((source_arm, deck_control(law, f, frozen["seeds"][source_arm][index]), 1))
        for kind, cipher, attempts in cohorts:
            found = set(signature_hits(cipher))
            rows.append(dict(arm=kind, case=index, score=score(cipher, f), sha256=digest(cipher),
                             attempts=attempts, window_hits=len(found & set(f.windows)),
                             detected_windows=len(found)))
    negatives = (*MODES, *EXACT_ARMS, *SOURCE_ARMS)
    counts = {kind: sum(r["score"] > SEAM_LIMIT for r in rows if r["arm"] == kind)
              for kind in ("plant", *negatives)}
    checkpoint("STAGE1", status="PASS" if not counts["plant"] and all(
        counts[control] >= 10 for control in negatives) else "FAIL", reject_counts=counts,
        n=PRACTICE_N, n_seams=len(f.seams()), known_key_message_roundtrips=PRACTICE_N * len(f.lengths) * 5,
        profiles={"plant": dict(profile_stats, sha256=digest(base)),
                  **{law: dict(stats, sha256=digest(sheet), physical_key_sha256=digest(key))
                     for law, (sheet, key, stats) in controls.items()}},
        practice_freeze_origin=origin, rows=rows, raw_eye_reads=0)


def freeze_eye():
    practice = read(OUT / "STAGE1.json")
    assert practice["status"] == "PASS"
    verified_practice()
    checkpoint("EYE_FREEZE", status="PRACTICE_GATE_PASSED", stage1_sha256=file_hash(
        str((OUT / "STAGE1.json").relative_to(ROOT))), eye_path=EYE, raw_eye_reads=0,
        checker={path: file_hash(path) for path in PRACTICE_FILES}, threshold=SEAM_LIMIT,
        null_mode="message", null_seed=draw_seeds()["eye_nulls"], null_draws=NULL_N, cap=NULL_CAP,
        flag_max_lower_tail=.01, can_fit_or_decode=False)


def parse(payload, f):
    groups = {name: {} for name in NAMES}
    for row in csv.DictReader(payload.decode().splitlines()):
        name, index, glyph = row["message"], int(row["index"]), int(row["value"])
        assert index not in groups[name] and 0 <= glyph < CARDS
        assert glyph == int(row["digits_base5"], 5)
        groups[name][index] = glyph
    assert all(set(row) == set(range(n + 1)) for row, n in zip(groups.values(), f.lengths, strict=True))
    return [[row[t] for t in range(1, n + 1)] for row, n in zip(groups.values(), f.lengths, strict=True)]


def eye():
    tick()
    path = (OUT / "EYE_FREEZE.json").relative_to(ROOT)
    pilot_path = (OUT / "STAGE1.json").relative_to(ROOT)
    origin = on_origin(str(path), str(pilot_path), *OWN_CODE)
    frozen = read(ROOT / path)
    assert read(ROOT / pilot_path)["status"] == "PASS"
    assert all(file_hash(name) == pin for name, pin in frozen["checker"].items())
    assert frozen["stage1_sha256"] == file_hash(str(pilot_path))
    assert disk_usage(ROOT).free >= 6 * 2**30
    assert not (OUT / "EYE_ACCESS.json").exists()
    f = frame()
    checkpoint("STAGE2_START", status="BEFORE_FROZEN_READ", freeze_origin=origin)
    checkpoint("EYE_ACCESS", status="SINGLE_FROZEN_READ", path=EYE, body_framing="strip glyph 0")
    body = parse((ROOT / EYE).read_bytes(), f)
    audit(body, f, True)
    observed = score(body, f)
    # Independent cardinality count by equality to earlier seam occurrences.
    values = [body[i][t] for i, t in sorted(f.seams())]
    assert observed == sum(value not in values[:k] for k, value in enumerate(values))
    checkpoint("EYE_SCORE", status="SCORED_ONCE", distinct_seam_glyphs=observed,
               threshold=SEAM_LIMIT, seam_positions=len(values), raw_eye_reads=1)
    rng = Random(frozen["null_seed"])
    scores, attempts = [], []
    for _ in range(frozen["null_draws"]):
        control, tries = exact_relabel(body, f, rng, frozen["null_mode"], tick, frozen["cap"], full_profile=True)
        scores.append(score(control, f))
        attempts.append(tries)
    lower = sum(s <= observed for s in scores)
    upper = sum(s >= observed for s in scores)
    n = len(scores)
    verdict = "EXCLUDED" if observed > SEAM_LIMIT else (
        "FLAGGED" if (lower + 1) / (n + 1) <= frozen["flag_max_lower_tail"] else "COMPATIBLE_UNFLAGGED")
    checkpoint("STAGE2", status=verdict, tier="EXPLORATORY", raw_eye_reads=1, freeze_origin=origin,
               distinct_seam_glyphs=observed, seam_positions=len(values), palette_limit=SEAM_LIMIT,
               glyph_counts=sorted(Counter(values).values(), reverse=True),
               matched_draws=n, null_score_histogram=dict(Counter(scores)), attempts=sum(attempts),
               inclusive_lower_count=lower, inclusive_upper_count=upper,
               lower_tail=(lower + 1) / (n + 1), upper_tail=(upper + 1) / (n + 1), readable_text=False)


if __name__ == "__main__":
    globals()[{"freeze-practice": "freeze_practice", "pilot": "pilot", "freeze-eye": "freeze_eye",
               "eye": "eye"}[sys.argv[1]]]()
