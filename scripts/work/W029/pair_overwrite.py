"""W029 calibration and fixed-passage role transfer, using public corpus values."""

import argparse
import csv
import hashlib
import json
import random
import subprocess
import sys
import time
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from tier1_keyword_chaocipher import decipher, direct_update_oracle, encipher

RESULTS = ROOT / "results/work/W029"
NOTE = ROOT / "notes/work/WORK_W029.md"
EYE_CSV = ROOT / "data/derived/trigrams.csv"
RADIX = 13
SEEDS = range(290000, 290008)
MIN_CALIBRATION_PREDICTIONS = 12


@dataclass(frozen=True)
class Window:
    id: int
    left: int
    right: int
    size: int = 28


EYE_WINDOWS = (
    (Window(6, 62, 74), "west4"),
    (Window(7, 62, 72), "east5"),
)
SYNTHETIC_WINDOWS = tuple(Window(j, 8 + 33 * j, 10 + 33 * j) for j in range(8))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pins():
    protocol = NOTE.read_bytes().split(b"## Test as fixed before running\n", 1)[1]
    protocol = protocol.split(b"\n## What was run\n", 1)[0].strip()
    files = ("scripts/corpus.py", "scripts/tier1_keyword_chaocipher.py")
    return {
        "protocol_sha256": digest(protocol),
        "script_sha256": digest(Path(__file__).read_bytes()),
        "dependencies": {name: digest((ROOT / name).read_bytes()) for name in files},
    }


def score_role(train, test, left, right, shift, include_predictions):
    # Store witnesses as well as support, so ambiguous training endpoints never vote.
    forward, inverse = defaultdict(dict), defaultdict(dict)
    for clock in train:
        x, y = left[clock], right[clock + shift]
        forward[x][y] = clock
        inverse[y][x] = clock
    mapping = {
        x: y for x, partners in forward.items() for y in partners
        if len(partners) == len(inverse[y]) == 1
    }
    reverse = {y: x for x, y in mapping.items()}
    predictions = []
    conflicts = []
    source_repeats, target_repeats = set(), set()
    for clock in test:
        x, y = left[clock], right[clock + shift]
        expected_y, expected_x = mapping.get(x), reverse.get(y)
        if expected_y is None and expected_x is None:
            continue
        witnesses = {}
        if expected_y is not None:
            source_repeats.add(x)
            witnesses["forward"] = forward[x][expected_y]
        if expected_x is not None:
            target_repeats.add(y)
            witnesses["inverse"] = inverse[y][expected_x]
        mismatch = ((expected_y is not None and expected_y != y)
                    or (expected_x is not None and expected_x != x))
        prediction = dict(
            clocks=[clock, clock + shift], observed=[x, y],
            predicted_target=expected_y, predicted_source=expected_x,
            training_witness_left_clocks=witnesses, conflict=mismatch,
        )
        predictions.append(prediction)
        if mismatch:
            conflicts.append(prediction)
    result = dict(
        training_cells=len(train), heldout_cells=len(test),
        definite_training_edges=len(mapping),
        ambiguous_source_labels=sum(len(ys) > 1 for ys in forward.values()),
        ambiguous_target_labels=sum(len(xs) > 1 for xs in inverse.values()),
        predictions=len(predictions), correct=len(predictions) - len(conflicts),
        conflicts=len(conflicts), forward_predictions=sum(
            p["predicted_target"] is not None for p in predictions),
        inverse_predictions=sum(p["predicted_source"] is not None for p in predictions),
        distinct_source_repeats=len(source_repeats), distinct_target_repeats=len(target_repeats),
    )
    if conflicts:
        result["first_conflict"] = conflicts[0]
    if include_predictions:
        result["prediction_rows"] = predictions
    return result


def score_window(window, left, right, include_predictions=False):
    a, b, size = window.left, window.right, window.size
    left_span, right_span = left[a:a + size], right[b:b + size]
    assert len(left_span) == len(right_span) == size and (b - a) % 2 == 0
    pairs = list(range(a + a % 2, a + size - 1, 2))
    train, test = pairs[1::2], pairs[2::2]
    roles = [
        score_role([c + r for c in train], [c + r for c in test],
                   left, right, b - a, include_predictions)
        for r in range(2)
    ]
    # Check the selection premise directly with equality of every pair of cells.
    isomorph = all(
        (left_span[i] == left_span[j]) == (right_span[i] == right_span[j])
        for i in range(size) for j in range(i)
    )
    predicted = sum(role["predictions"] for role in roles)
    conflicts = sum(role["conflicts"] for role in roles)
    assert not isomorph or conflicts == 0
    return dict(
        window=window.id, slices=[[a, a + size], [b, b + size]],
        pair_count=len(pairs), dropped_first_pair=[pairs[0], pairs[0] + b - a],
        train_pair_left_clocks=train, test_pair_left_clocks=test,
        roles=roles, predictions=predicted, conflicts=conflicts, whole_window_isomorph=isomorph,
    )


def overwrite(source):
    latent = []
    a, b = 0, 0
    for p0, p1 in zip(source[::2], source[1::2]):
        latent.extend(((p0 + 2 * a + b) % RADIX, (p1 + a + 2 * b) % RADIX))
        a, b = p0, p1
    return latent


def deck_oracle(plaintext, left, right):
    ciphertext = []
    for p in plaintext:
        index = right.index(p)
        ciphertext.append(left[index])
        left, right = direct_update_oracle(left, right, index, 6)
    return ciphertext


def synthetic_packet(seed):
    rng = random.Random(seed)
    sources = [[rng.randrange(RADIX) for _ in range(272)] for _ in range(2)]
    for window in SYNTHETIC_WINDOWS:
        motif = [value for pair in rng.sample(range(RADIX ** 2), 3)
                 for value in divmod(pair, RADIX)]
        copy = [motif[i % len(motif)] for i in range(window.size)]
        for source, start in zip(sources, (window.left, window.right)):
            source[start:start + window.size] = copy
    charts = [rng.sample(range(83), 2 * RADIX) for _ in range(2)]
    left_deck, right_deck = (rng.sample(range(RADIX), RADIX) for _ in range(2))
    latents = {
        "overwrite": [overwrite(source) for source in sources],
        "persistent": [encipher(source, left_deck, right_deck, 6) for source in sources],
    }
    for source, latent in zip(sources, latents["persistent"]):
        assert decipher(latent, left_deck, right_deck, 6) == source
        assert deck_oracle(source, left_deck, right_deck) == latent
    for window in SYNTHETIC_WINDOWS:
        a, b, n = window.left, window.right, window.size
        assert sources[0][a:a + n] == sources[1][b:b + n]
        offset = a % 2
        synced = latents["overwrite"]
        end = n - ((a + n) % 2)
        assert synced[0][a + offset + 2:a + end] == synced[1][b + offset + 2:b + end]
    return {
        arm: [[chart[glyph + (clock % 2) * RADIX] for clock, glyph in enumerate(latent)]
              for chart, latent in zip(charts, bodies)]
        for arm, bodies in latents.items()
    }


def calibrate():
    packets = []
    for seed in SEEDS:
        for arm, bodies in synthetic_packet(seed).items():
            assert all(x != y for body in bodies for x, y in zip(body, body[1:]))
            windows = [score_window(w, *bodies) for w in SYNTHETIC_WINDOWS]
            predictions = sum(w["predictions"] for w in windows)
            conflicts = sum(w["conflicts"] for w in windows)
            passes = predictions >= MIN_CALIBRATION_PREDICTIONS and (
                conflicts == 0 if arm == "overwrite" else conflicts > 0
            )
            packets.append(dict(
                seed=seed, arm=arm, predictions=predictions,
                conflicts=conflicts, passes=passes, windows=windows,
            ))
    passed = {arm: sum(p["passes"] for p in packets if p["arm"] == arm)
              for arm in ("overwrite", "persistent")}
    return dict(qualified=passed["overwrite"] == 8 and passed["persistent"] >= 7,
                passes=passed, packets=packets)


def read_eye():
    raw = {name: [] for name in NAMES}
    with EYE_CSV.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            body = raw[row["message"]]
            glyph = int(row["value"])
            assert int(row["index"]) == len(body) and 0 <= glyph < 125
            body.append(glyph)
    bodies = {name: body[1:] for name, body in raw.items()}
    assert all(body[0] == 66 for body in bodies.values())
    assert list(map(len, bodies.values())) == [98, 102, 117, 101, 136, 123, 118, 119, 113]
    assert len({g for body in bodies.values() for g in body}) == 83
    return bodies


def eye(calibration):
    if not calibration["qualified"]:
        raise SystemExit("Synthetic calibration failed. Eye CSV remains unopened.")
    bodies = read_eye()
    windows = []
    for window, target in EYE_WINDOWS:
        stats = score_window(window, bodies["east3"], bodies[target], include_predictions=True)
        stats.update(
            messages=["east3", target],
            reaches_coverage=stats["predictions"] >= 4
            and all(role["predictions"] >= 1 for role in stats["roles"]),
        )
        windows.append(stats)
    covered = [w for w in windows if w["reaches_coverage"]]
    decision = "CONDITIONAL_CONTRADICTION" if any(w["conflicts"] for w in covered) else (
        "NO_CONTRADICTION" if covered else "UNCLEAR"
    )
    return dict(decision=decision, windows=windows, input=str(EYE_CSV.relative_to(ROOT)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibrate", "eye"))
    stage = parser.parse_args().stage
    started = time.perf_counter()
    fingerprint = pins()
    path = RESULTS / f"{stage}.json"
    if path.exists():
        raise FileExistsError(path)
    if stage == "calibrate":
        result = calibrate()
    else:
        calibration = json.loads((RESULTS / "calibrate.json").read_text())
        assert calibration["pins"] == fingerprint
        result = eye(calibration)
    result.update(pins=fingerprint, seconds=time.perf_counter() - started,
                  utc=subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip())
    with path.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("packets", "windows", "pins")}))


if __name__ == "__main__":
    main()
