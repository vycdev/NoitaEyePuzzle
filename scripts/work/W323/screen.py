"""Frozen W323 full-span balance census and matched controls."""
import hashlib
import itertools
import json
import math
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from random import Random

from conditional import ConditionalShuffle

ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
RESULTS = ROOT / "results/work/W323"
sys.path.insert(0, str(ROOT / "scripts"))
from fa2101_glyphs import CSV_PATH, published_sheet  # noqa: E402

BAG_COUNTS = (
    (1,) * 5,
    (2,) + (1,) * 5,
    (2, 2) + (1,) * 8,
    (3, 2, 2) + (1,) * 12,
)
BLOCK_COUNTS = (2, 3, 4, 5, 6, 8)
DRAWS = 399
ATTEMPT_CAP = 100_000


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def no_doubles(word):
    return all(left != right for left, right in zip(word, word[1:]))


def circular_no_doubles(word):
    return word[0] != word[-1] and no_doubles(word)


def census(word):
    total = Counter(word)
    g = math.gcd(*total.values())
    n = len(word)
    menu = []
    for k in range(2, n + 1):
        if n % k:
            continue
        w = n // k
        row = {"k": k, "width": w, "status": "gcd"}
        if g % k == 0:
            target = {label: count // k for label, count in total.items()}
            blocks = [word[lo:lo + w] for lo in range(0, n, w)]
            disagree = [i for i, block in enumerate(blocks) if Counter(block) != target]
            if disagree:
                row.update(status="block_mismatch", mismatching_blocks=disagree)
            else:
                status = "literal" if all(block == blocks[0] for block in blocks) else "reordered"
                row.update(status=status, blocks=blocks)
        menu.append(row)
    return g, sorted(total.items()), menu


def hits(menu):
    return [[row["width"], row["status"]] for row in menu
            if row["status"] in ("literal", "reordered")]


def metric(menu):
    literal = sum(row["status"] == "literal" for row in menu)
    reordered = sum(row["status"] == "reordered" for row in menu)
    return literal, reordered


def draw_null(word, seed, conditioned=False):
    original = sorted(word)
    expected = Counter(word)
    rng = Random(seed)
    scores = Counter()
    width_frequency = Counter()
    proposals = 0
    identities = 0
    sampler = ConditionalShuffle(word) if conditioned else None
    for _ in range(DRAWS):
        if sampler is not None:
            sample, attempts = sampler.draw(rng, ATTEMPT_CAP)
            proposals += attempts
        else:
            for _ in range(ATTEMPT_CAP):
                sample = original.copy()
                rng.shuffle(sample)
                proposals += 1
                if no_doubles(sample):
                    break
            else:
                raise TimeoutError(f"no accepted shuffle: {seed}")
        assert Counter(sample) == expected and no_doubles(sample)
        identities += sample == word
        _, _, rows = census(sample)
        scores[metric(rows)] += 1
        width_frequency.update(map(tuple, hits(rows)))
    return {
        "seed": seed, "draws": DRAWS, "proposals": proposals, "identity_draws": identities,
        "sampler": "conditioned" if conditioned else "shuffle_rejection",
        "scores": [[*score, count] for score, count in sorted(scores.items())],
        "width_frequencies": [[*key, count] for key, count in sorted(width_frequency.items())],
    }


def rotations(word):
    return [hits(census(word[offset:] + word[:offset])[2]) for offset in range(len(word))]


def make_pair(k, counts):
    w = sum(counts)
    rng = Random(f"W323|plant|{k}|{w}")
    labels = rng.sample(range(83), len(counts))
    sentinel = labels[-1]
    rest = [label for label, count in zip(labels[:-1], counts[:-1]) for _ in range(count)]
    blocks = []
    for _ in range(k):
        for _ in range(ATTEMPT_CAP):
            rng.shuffle(rest)
            candidate = [sentinel, *rest]
            if no_doubles(candidate) and candidate not in blocks:
                blocks.append(candidate)
                break
        else:
            raise TimeoutError(f"no distinct block: {k}, {w}")

    positive = sum(blocks, [])
    swaps = []
    for i, j in itertools.product(range(1, w), range((k - 1) * w + 1, k * w)):
        if positive[i] == positive[j]:
            continue
        near = positive.copy()
        near[i], near[j] = near[j], near[i]
        if circular_no_doubles(near):
            swaps.append((i, j))
    i, j = rng.choice(swaps)
    near = positive.copy()
    near[i], near[j] = near[j], near[i]
    assert circular_no_doubles(positive) and circular_no_doubles(near)
    assert Counter(positive) == Counter(near)
    return positive, near, [i, j]


def plant_controls():
    output = []
    for k, counts in itertools.product(BLOCK_COUNTS, BAG_COUNTS):
        w = sum(counts)
        positive, near, exchange = make_pair(k, counts)
        pos_menu = census(positive)[2]
        neg_menu = census(near)[2]
        expected = [[w * d, "reordered"] for d in range(k - 1, 0, -1) if k % d == 0]
        assert hits(pos_menu) == expected and not hits(neg_menu)
        bank = draw_null(positive, f"W323|plant-null|{k}|{w}", conditioned=True)
        output.append({
            "k": k, "width": w, "bag_counts": counts, "exchange": exchange,
            "positive": positive, "near": near,
            "positive_menu": pos_menu, "near_menu": neg_menu,
            "positive_offsets": rotations(positive), "near_offsets": rotations(near),
            "null": bank,
        })
    return output


def load_eye():
    bodies = {key[0].upper() + key[-1]: word[1:] for key, word in published_sheet().items()}
    assert len(bodies) == 9
    assert all(word[0] == 66 and no_doubles(word) for word in bodies.values())
    spans = {}
    for family, start in (("body", 0), ("suffix24", 24)):
        for panel, word in bodies.items():
            spans[f"{panel}:{family}"] = (panel, start, len(word))
    lines = re.findall(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|",
        ATLAS.read_text(), re.M,
    )
    assert [row[0] for row in lines] == [f"P{i:02d}" for i in range(1, 19)]
    for name, a, lo, hi, b, left, right in lines:
        spans[name + "a"] = (a, int(lo), int(hi))
        spans[name + "b"] = (b, int(left), int(right))
    return bodies, spans


def common_widths(panels, eye_rows):
    menus = [eye_rows[f"{panel}:body"]["menu"] for panel in panels]
    rules = {
        "length": {"gcd", "block_mismatch", "literal", "reordered"},
        "gcd": {"block_mismatch", "literal", "reordered"},
        "balanced": {"literal", "reordered"},
        "reordered": {"reordered"},
    }
    return {
        name: sorted(set.intersection(*(
            {r["width"] for r in menu if r["status"] in allowed} for menu in menus
        )))
        for name, allowed in rules.items()
    }


def eye_census():
    bodies, spans = load_eye()
    eye_rows = {}
    for name, (panel, lo, hi) in spans.items():
        assert 0 <= lo < hi <= len(bodies[panel])
        span = bodies[panel][lo:hi]
        gcd, histogram, menu = census(span)
        bank = draw_null(span, f"W323|eye-null|{name}")
        observed = metric(menu)[1]
        exceedances = sum(count for _, reordered, count in bank["scores"] if reordered >= observed)
        eye_rows[name] = {
            "panel": panel, "lo": lo, "hi": hi, "gcd": gcd,
            "histogram": histogram, "menu": menu, "null": bank,
            "null_ge_observed": exceedances, "tail_numerator": exceedances + 1,
            "bonferroni_numerator": min(DRAWS + 1, len(spans) * (exceedances + 1)),
            "offsets": rotations(span) if hits(menu) else None,
        }
    groups = {}
    for panel, word in bodies.items():
        groups.setdefault(tuple(word[:9]), []).append(panel)
    assert list(groups.values()) == [["E1", "W1", "E2"], ["W2"], ["E3", "E4", "W4", "E5"], ["W3"]]
    widths = [{"panels": panels, **common_widths(panels, eye_rows)}
              for panels in [list(bodies), *groups.values()]]
    return eye_rows, widths


def write_json(name, data):
    path = RESULTS / name
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n")


def main():
    start = utc()
    t0 = time.perf_counter()
    plants = plant_controls()
    t1 = time.perf_counter()
    eye, intersections = eye_census()
    t2 = time.perf_counter()
    write_json("plants.json", plants)
    write_json("eye.json", {
        "utc_start": start, "utc_end": utc(), "plant_seconds": t1 - t0, "eye_seconds": t2 - t1,
        "sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in (CSV_PATH, ATLAS)},
        "spans": eye, "body_intersections": intersections,
    })
    for name, rows in itertools.groupby(eye, key=lambda x: x.split(":")[-1] if ":" in x else "atlas"):
        selected = [eye[row] for row in rows]
        counts = Counter(r["status"] for span in selected for r in span["menu"])
        print(name, len(selected), dict(counts))
    print("body intersections", intersections)
    print(f"plants {t1 - t0:.3f}s; eyes {t2 - t1:.3f}s")


if __name__ == "__main__":
    main()
