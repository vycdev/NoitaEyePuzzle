"""Step 1633: an exact segmentation bound under a shared-reset deck relaxation."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
import random
import re
import sys
import time
import unicodedata
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/forkdifferences83_1633_20261122"
PUBLIC = ROOT / "data/derived/messages.json"
N, A, HORIZON = 83, 27, 16
READERS = tuple(N * a // A for a in range(A))
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
OPENINGS = (
    (2, ((0, 1, 2), (3, 4, 5, 6, 7, 8))),
    (5, ((3,), (4, 6, 7, 8), (5,))),
    (9, ((4,), (6, 7, 8))),
    (20, ((6,), (7,), (8,))),
    (24, ((0,), (1,), (2,))),
)
REPRESENTATIVES = ((0, 3, 2), (3, 4, 5), (4, 6, 9), (6, 7, 20), (0, 1, 24))
BOOKS = {
    "en": (
        ("en0.txt", "PG:74791", 310816, "3e2463487d3b046df1c08d0d2b018b69c0dc0e8e414919ffba260582e4e98ddd"),
        ("en1.txt", "PG:74793", 169218, "bfa1f83eff47af2947538b66e60c92540fa952f40b24799091f5838ae05a83aa"),
    ),
    "fi": (
        ("fi0.txt", "WS:fi:Italialaisen_tytär", 33765, "0bbc488de5eaad1ad16122da33a1a63bd5eba38e77afa04137f0d015fea424a9"),
        ("fi1.txt", "WS:fi:Japanilainen_kummitusjuttu", 36712, "a86d96f59ad6b7c20d893e31162eef4a5fc5a7caa6789d292dce9ce2ac2fc4d2"),
    ),
}
BOOK_DIR = ROOT / "generated/eg1279/books"
STAGES = {"pilot": (1633000000, 4, 0), "confirmation": (1633100000, 8, 2)}
DERANGEMENTS = tuple(p for p in permutations(range(4)) if all(i != v for i, v in enumerate(p)))


def read(name):
    return json.loads((OUT / f"{name}.json").read_text())


def write(name, value, mode="x"):
    with (OUT / f"{name}.json").open(mode) as f:
        json.dump(value, f, indent=2, sort_keys=True)
        f.write("\n")


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(raw), sha256=sha256(raw).hexdigest())


def stamp():
    start = read("START")
    awake = time.clock_gettime(time.CLOCK_UPTIME_RAW) - start["conservative_start_uptime_raw"]
    return dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(awake, 6))


def check_clock(reserve=120):
    now = stamp()
    if now["awake_seconds"] >= read("START")["hard_awake_seconds"] - reserve:
        raise TimeoutError("Awake limit or closeout reserve reached")
    return now


def intervals(left, right):
    """Return the exact support floor of a partial bijection, or None for conflict."""
    h = len(left)
    assert h == len(right) and left[0] != right[0]
    scores = {}
    for start in range(1, h + 1):
        scores[start, start] = 0
        forward, reverse, moved = {}, {}, set()
        for end in range(start, h):
            a, b = left[end], right[end]
            if forward.get(a, b) != b or reverse.get(b, a) != a:
                break
            forward[a], reverse[b] = b, a
            if a != b:
                moved.update((a, b))
            scores[start, end + 1] = len(moved)
    return scores


def allowed(floor, width, earlier):
    return floor is not None and (width is None or floor <= 2 * width * earlier)


def minimum(scores, h, width):
    # Keep every reachable count. A larger earlier count allows a larger later support.
    paths = [{} for _ in range(h + 1)]
    paths[0][1] = (0,)
    for last in range(h):
        for q, prefix in sorted(paths[last].items()):
            for end in range(last + 1, h + 1):
                if not allowed(scores.get((last + 1, end)), width, q):
                    continue
                if end == h:
                    paths[end].setdefault(q, prefix)
                else:
                    paths[end].setdefault(q + 1, prefix + (end,))
    cost = min(paths[h])
    return dict(minimum=cost, witness=paths[h][cost], terminal_counts=sorted(paths[h]))


def truth_runs(scores, h, diffs, width):
    assert diffs[0] == 0 and sorted(set(diffs)) == list(diffs) and diffs[-1] < h
    return [
        dict(start=d + 1, stop=end, earlier=q, floor=scores.get((d + 1, end)),
             allowed=allowed(scores.get((d + 1, end)), width, q))
        for q, (d, end) in enumerate(zip(diffs, (*diffs[1:], h), strict=True), 1)
    ]


def oracle(left, right, width, stop_at_minimum=True):
    """Independent enumeration with conflict pairs and glyph bitsets."""
    arrows = list(zip(left, right, strict=True))
    assert arrows[0][0] != arrows[0][1]
    supports = [(1 << a) | (1 << b) if a != b else 0 for a, b in arrows]
    conflicts = [sum(1 << j for j, (c, d) in enumerate(arrows) if (a == c) != (b == d))
                 for a, b in arrows]
    h = len(arrows)
    rows = []
    for cost in range(1, h + 1):
        counts = dict(legal=0, conflict=0, support=0)
        witness = None
        for later in combinations(range(1, h), cost - 1):
            diffs = (0, *later)
            failed = None
            for q, (start, end) in enumerate(zip(diffs, (*later, h), strict=True), 1):
                seen, moved = 0, 0
                for p in range(start + 1, end):
                    if conflicts[p] & seen:
                        failed = failed or "conflict"
                    seen |= 1 << p
                    moved |= supports[p]
                if width is not None and moved.bit_count() > 2 * width * q:
                    failed = failed or "support"
                if failed:
                    break
            counts[failed or "legal"] += 1
            if failed is None and witness is None:
                witness = diffs
        rows.append(dict(cost=cost, **counts, witness=witness))
        if witness is not None and stop_at_minimum:
            break
    return rows


def encode(words, reset, perturbations, readers):
    glyphs = []
    n = len(reset)
    for word in words:
        deck, row = list(reset), []
        for letter in word:
            row.append(deck[readers[letter]])
            next_deck = [None] * n
            for rotated_site, glyph in enumerate(deck[1:] + deck[:1]):
                next_deck[perturbations[letter][rotated_site]] = glyph
            deck = next_deck
        glyphs.append(row)
    return glyphs


def physical_replay(words, glyphs, reset, perturbations, readers, width):
    """Track each glyph's position independently of the encoder's deck array."""
    n = len(reset)
    assert sorted(reset) == list(range(n))
    assert len(set(readers)) == len(readers) == len(perturbations)
    for read_site, row in zip(readers, perturbations, strict=True):
        assert sorted(row) == list(range(n))
        assert row[(read_site - 1) % n] not in readers
        assert width is None or sum(site != dst for site, dst in enumerate(row)) <= width
    paths = []
    for word, observations in zip(words, glyphs, strict=True):
        positions = tuple(reset.index(g) for g in range(n))
        path = [positions]
        for letter, glyph in zip(word, observations, strict=True):
            assert positions[glyph] == readers[letter]
            positions = tuple(perturbations[letter][(p - 1) % n] for p in positions)
            assert positions[glyph] not in readers
            path.append(positions)
        paths.append(path)
    return paths


def relative(left, right):
    right_glyph = [None] * len(right)
    for glyph, site in enumerate(right):
        right_glyph[site] = glyph
    return tuple(right_glyph[site] for site in left)


def audit_path(words, glyphs, paths, fork, h, physical_width, scores):
    assert words[0][:fork] == words[1][:fork] and paths[0][fork] == paths[1][fork]
    q = 0
    support = []
    diffs = []
    for t in range(fork, fork + h):
        current = relative(paths[0][t], paths[1][t])
        following = relative(paths[0][t + 1], paths[1][t + 1])
        x, y = glyphs[0][t], glyphs[1][t]
        equal = words[0][t] == words[1][t]
        assert (current[x] == y) == equal
        if equal:
            assert following == current
        else:
            diffs.append(t - fork)
            q += 1
        current_support = sum(g != dst for g, dst in enumerate(following))
        assert physical_width is None or current_support <= 2 * physical_width * q
        support.append(current_support)
    assert diffs[0] == 0
    for run in truth_runs(scores, h, diffs, physical_width):
        assert run["allowed"]
        if run["start"] < run["stop"]:
            assert run["floor"] <= support[run["start"] - 1]
    return diffs, support


def prove_window(left, right, width):
    scored = intervals(left, right)
    evidence = {}
    for label, cap in (("uncapped", None), ("capped", width)):
        result = minimum(scored, len(left), cap)
        independent = oracle(left, right, cap)
        assert len(independent) == result["minimum"] and independent[-1]["legal"] > 0
        assert all(r["legal"] == 0 for r in independent[:-1])
        assert all(r["allowed"] for r in truth_runs(scored, len(left), result["witness"], cap))
        evidence[label] = dict(**result, exhaustive=independent)
    return evidence


def precheck():
    rng = random.Random(16330083)
    arbitrary = 0
    for n in (4, 5, 8, 12):
        for _ in range(120):
            left = [rng.randrange(n) for _ in range(8)]
            right = [rng.randrange(n) for _ in range(8)]
            right[0] = (left[0] + 1) % n
            scores = intervals(left, right)
            for width in (None, 1, 2, 4):
                solved = minimum(scores, len(left), width)
                all_counts = oracle(left, right, width, stop_at_minimum=False)
                legal = [row["cost"] for row in all_counts if row["legal"]]
                assert legal == solved["terminal_counts"]
                assert all(r["allowed"] for r in truth_runs(scores, len(left), solved["witness"], width))
                arbitrary += 1

    completion_checks = 0
    for n in (4, 5):
        maps = list(permutations(range(n)))
        for a in maps:
            for mask in range(1 << n):
                chosen = [(i, a[i]) for i in range(n) if mask >> i & 1]
                left, right = [0, *(i for i, _ in chosen)], [1, *(j for _, j in chosen)]
                floor = intervals(left, right)[1, len(left)]
                assert floor == min(sum(i != p[i] for i in range(n)) for p in maps
                                    if all(p[i] == j for i, j in chosen))
                completion_checks += 1

    physical = {}
    for n, readers in ((4, (0, 2)), (5, (0, 2)), (6, (0, 3))):
        for width in (2, n):
            by_letter = [
                [p for p in permutations(range(n)) if p[(r - 1) % n] not in readers
                 and sum(i != p[i] for i in range(n)) <= width]
                for r in readers
            ]
            if n == 4:
                keys = list(product(*by_letter))
                tails = list(product(range(2), repeat=3))
                histories = list(product(tails, repeat=2))
            else:
                keys = [tuple(rng.choice(choices) for choices in by_letter) for _ in range(24)]
                histories = [(tuple(rng.randrange(2) for _ in range(6)),
                              tuple(rng.randrange(2) for _ in range(6))) for _ in range(12)]
            totals = Counter(keys=len(keys))
            for key in keys:
                for tail_left, tail_right in histories:
                    reset = rng.sample(range(n), n)
                    prefix = [rng.randrange(2) for _ in range(2)]
                    words = [prefix + [0, *tail_left], prefix + [1, *tail_right]]
                    glyphs = encode(words, reset, key, readers)
                    paths = physical_replay(words, glyphs, reset, key, readers, width)
                    left, right = [row[2:] for row in glyphs]
                    h = len(left)
                    scores = intervals(left, right)
                    diffs, _ = audit_path(words, glyphs, paths, 2, h, width, scores)
                    for cap in (None, 2, n):
                        dp = minimum(scores, h, cap)
                        independent = oracle(left, right, cap)
                        assert dp["minimum"] == len(independent)
                        totals["oracle_agreements"] += 1
                    totals["physical_paths"] += 1
                    totals["emissions"] += sum(map(len, words))
                    if width == n and not all(r["allowed"] for r in truth_runs(scores, h, diffs, 2)):
                        totals["narrow_rejections"] += 1
            physical[f"n{n}_width{width}"] = dict(totals)

    # At the fork pure advance in the left branch and advance+2 in the right
    # perturbation give a wide relative shift. Every equal following letter is pure.
    reset = list(range(N))
    key = [reset[:] for _ in READERS]
    key[1] = [(s + 2) % N for s in reset]
    words = [[26, 26, a, *([2] * (HORIZON - 1))] for a in (0, 1)]
    glyphs = encode(words, reset, key, READERS)
    paths = physical_replay(words, glyphs, reset, key, READERS, None)
    left, right = [row[2:] for row in glyphs]
    scores = intervals(left, right)
    diffs, support = audit_path(words, glyphs, paths, 2, HORIZON, None, scores)
    free = truth_runs(scores, HORIZON, diffs, None)
    narrow = truth_runs(scores, HORIZON, diffs, 4)
    assert diffs == [0] and all(r["allowed"] for r in free) and not all(r["allowed"] for r in narrow)
    return dict(arbitrary_segmentation_agreements=arbitrary, completion_checks=completion_checks,
                physical=physical, witness=dict(reset="identity", rows="identity except letter 1 shifts +2",
                                                readers=READERS, words=words, glyphs=glyphs,
                                                differences=diffs, support_after_emission=support,
                                                uncapped_runs=free, width_four_runs=narrow,
                                                minima=prove_window(left, right, 4)))


def prefix(a, b):
    return next((t for t, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def geometry(rows, require_no_double):
    assert tuple(map(len, rows)) == LENGTHS
    assert all(type(g) is int and 0 <= g < N for row in rows for g in row)
    if require_no_double:
        assert all(a != b for row in rows for a, b in zip(row, row[1:]))
    representatives, pair_count = [], 0
    for fork, children in OPENINGS:
        choices = sorted(tuple(sorted((i, j))) for a, b in combinations(children, 2) for i in a for j in b)
        assert all(prefix(rows[i], rows[j]) == fork for i, j in choices)
        representatives.append((*choices[0], fork))
        pair_count += len(choices)
    assert pair_count == 36 and tuple(representatives) == REPRESENTATIVES


def read_book(record):
    filename, book, size, expected = record
    raw = (BOOK_DIR / filename).read_bytes()
    assert len(raw) == size and sha256(raw).hexdigest() == expected, filename
    text = unicodedata.normalize("NFKD", raw.decode("utf-8").lower())
    folded = "".join(c for c in text if not unicodedata.combining(c))
    prose = re.sub("[^a-z]+", " ", folded).strip()
    return book, [26 if c == " " else ord(c) - 97 for c in prose]


def material(prose, seed, span):
    rng = random.Random(seed)
    longest = max(LENGTHS)
    low, high = (len(prose) * i // 6 for i in (span, span + 1))
    start = rng.randrange(low, high - longest + 1)
    root = prose[start:start + longest]
    words = [root] * len(LENGTHS)
    for fork, children in OPENINGS:
        parent = words[children[0][0]]
        used = {parent[fork]}
        for child in children[1:]:
            row = parent[:]
            row[fork] = rng.choice([a for a in range(A) if a not in used])
            used.add(row[fork])
            edits = sorted(rng.sample(range(fork + 1, fork + HORIZON), 2))
            edits.extend(t for t in range(fork + HORIZON, longest) if rng.randrange(8) == 0)
            for t in edits:
                pick = rng.randrange(A - 1)
                row[t] = pick + (pick >= row[t])
            for body in child:
                words[body] = row
    words = [row[:length] for row, length in zip(words, LENGTHS, strict=True)]
    geometry(words, False)
    for i, j, fork in REPRESENTATIVES:
        assert sum(a != b for a, b in zip(words[i][fork:fork+HORIZON], words[j][fork:fork+HORIZON],
                                         strict=True)) == 3
    reset = random.Random(seed + 10000).sample(range(N), N)
    return words, reset, (start, start + longest)


def moves(arm, seed):
    rng = random.Random(seed + (20000 if arm == "W4" else 30000))
    rows, max_attempt = [], 0
    for a, reader in enumerate(READERS):
        for attempt in range(1, 4097):
            row = list(range(N))
            if arm == "FREE":
                rng.shuffle(row)
            elif a:
                sites = sorted(rng.sample(range(N), 4))
                for i, j in enumerate(rng.choice(DERANGEMENTS)):
                    row[sites[i]] = sites[j]
            if row[(reader - 1) % N] not in READERS:
                rows.append(row)
                max_attempt = max(attempt, max_attempt)
                break
        else:
            raise RuntimeError(f"Exceeded frozen draw cap for {arm} letter {a}")
    if arm == "W4":
        assert [sum(i != j for i, j in enumerate(row)) for row in rows] == [0] + [4] * (A - 1)
    return rows, max_attempt


def plant(words, reset, seed, arm):
    physical_width = 4 if arm == "W4" else None
    key, attempts = moves(arm, seed)
    glyphs = encode(words, reset, key, READERS)
    geometry(glyphs, True)
    paths = physical_replay(words, glyphs, reset, key, READERS, physical_width)
    summaries = []
    for i, j, fork in REPRESENTATIVES:
        left, right = [glyphs[b][fork:fork+HORIZON] for b in (i, j)]
        scores = intervals(left, right)
        diffs, support = audit_path([words[i], words[j]], [glyphs[i], glyphs[j]],
                                    [paths[i], paths[j]], fork, HORIZON, physical_width, scores)
        minima = [minimum(scores, HORIZON, w)["minimum"] for w in (None, 4)]
        free = truth_runs(scores, HORIZON, diffs, None)
        capped = truth_runs(scores, HORIZON, diffs, 4)
        assert all(r["allowed"] for r in free)
        assert minima[0] <= minima[1] and minima[0] <= len(diffs)
        if arm == "W4":
            assert all(r["allowed"] for r in capped) and minima[1] <= len(diffs)
        summaries.append(dict(diffs=diffs, block_support_floors=[r["floor"] for r in capped],
                              cap_rejected_runs=[r["start"] for r in capped if not r["allowed"]],
                              max_physical_support=max(support), minima_uncapped_capped=minima))
    return dict(key_sha256=digest(key), glyphs_sha256=digest(glyphs), maximum_row_draws=attempts,
                representative_windows=summaries, emissions=sum(map(len, words)),
                added_truth_rejections=sum(bool(r["cap_rejected_runs"]) for r in summaries),
                S=sum(r["minima_uncapped_capped"][1] - r["minima_uncapped_capped"][0]
                      for r in summaries))


def panel(stage):
    base, count, span_offset = STAGES[stage]
    results = {}
    for lang_index, (lang, records) in enumerate(BOOKS.items()):
        books = [read_book(record) for record in records]
        cases = []
        for case in range(count):
            check_clock()
            seed = base + 1000 * lang_index + case
            book, prose = books[case % 2]
            span = span_offset + case // 2
            words, reset, offsets = material(prose, seed, span)
            w4 = plant(words, reset, seed, "W4")
            free = plant(words, reset, seed, "FREE")
            assert [r["diffs"] for r in w4["representative_windows"]] == [
                r["diffs"] for r in free["representative_windows"]]
            cases.append(dict(seed=seed, book=book, span=span, root_offsets=offsets,
                              text_sha256=digest(words), reset_sha256=digest(reset),
                              W4=w4, FREE=free, paired_increment=free["S"] - w4["S"]))
        added = sum(row["FREE"]["added_truth_rejections"] > 0 for row in cases)
        ranges = {arm: [min(c[arm]["S"] for c in cases), max(c[arm]["S"] for c in cases)]
                  for arm in ("W4", "FREE")}
        results[lang] = dict(cases=cases, added=added, ranges=ranges, required=count // 2)
    return dict(phase=stage, languages=results,
                gate=all(entry["added"] >= entry["required"] for entry in results.values()))


def public_stage():
    assert read("PILOT")["data"]["gate"] and read("CONFIRMATION")["data"]["gate"]
    ranges = {lang: entry["ranges"]
              for lang, entry in read("CONFIRMATION")["data"]["languages"].items()}
    # The stage's exclusive start marker precedes this one permitted input open.
    messages = json.loads(PUBLIC.read_bytes())["messages"]
    glyphs = [messages[name]["values"][1:] for name in NAMES]
    geometry(glyphs, True)
    windows = []
    for i, j, fork in REPRESENTATIVES:
        left, right = [glyphs[b][fork:fork+HORIZON] for b in (i, j)]
        proofs = prove_window(left, right, 4)
        windows.append(dict(bodies=[NAMES[i], NAMES[j]], fork=fork, left=left, right=right, proofs=proofs))
    agreements = sum(a == b for row in windows for a, b in zip(row["left"], row["right"], strict=True))
    assert agreements == 12
    increments = [w["proofs"]["capped"]["minimum"] - w["proofs"]["uncapped"]["minimum"] for w in windows]
    score = sum(increments)
    handoff = score > 0 and all(score > interval[1] for arms in ranges.values() for interval in arms.values())
    return dict(S=score, increments=increments, agreements=agreements, windows=windows,
                confirmation_ranges=ranges, handoff=handoff)


def verify_public_receipt():
    data = read("PUBLIC")["data"]
    proofs = [prove_window(w["left"], w["right"], 4) for w in data["windows"]]
    for computed, stored in zip(proofs, data["windows"], strict=True):
        assert digest(computed) == digest(stored["proofs"])
    increments = [p["capped"]["minimum"] - p["uncapped"]["minimum"] for p in proofs]
    assert increments == data["increments"] and sum(increments) == data["S"]
    assert data["handoff"] == (data["S"] > 0 and all(
        data["S"] > interval[1] for arms in data["confirmation_ranges"].values() for interval in arms.values()))
    return dict(S=data["S"], verified_windows=len(proofs), public_input_reopened=False)


def freeze():
    files = [ROOT / "scripts/forkdifferences83_1633.py", OUT / "PROTOCOL.md", OUT / "START.json",
             ROOT / "notes/POSTDIVTEXT_20261110.md", ROOT / "notes/JOINTRETURNS83_20261122.md"]
    prose = {}
    for lang, entries in BOOKS.items():
        prose[lang] = []
        for filename, book, size, expected in entries:
            source = pin(BOOK_DIR / filename)
            assert (source["bytes"], source["sha256"]) == (size, expected)
            prose[lang].append(dict(book=book, **source))
    return dict(pins=[pin(path) for path in files], pinned_books=prose, python=sys.version,
                positions=REPRESENTATIVES, horizon=HORIZON, lengths=LENGTHS, openings=OPENINGS,
                readers=READERS, stage_seeds_counts_and_span_offsets=STAGES,
                public_input_opened=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "precheck", *STAGES, "public", "verify-public"))
    stage = parser.parse_args().stage
    label = stage.upper().replace("-", "_")
    if stage != "freeze":
        frozen = read("FREEZE")["data"]
        assert frozen["pins"][0] == pin(Path(__file__).resolve())
        assert frozen["pins"][1] == pin(OUT / "PROTOCOL.md")
    if stage == "pilot":
        assert read("PRECHECK")["status"] == "complete"
    if stage == "confirmation":
        assert read("PILOT")["data"]["gate"]
    if stage == "public":
        assert read("PILOT")["data"]["gate"] and read("CONFIRMATION")["data"]["gate"]
    before = check_clock()
    write(f"{label}_START", before)
    cpu_start = time.process_time()
    try:
        if stage in STAGES:
            data = panel(stage)
        elif stage == "public":
            data = public_stage()
        elif stage == "verify-public":
            data = verify_public_receipt()
        elif stage == "precheck":
            data = precheck()
        else:
            data = freeze()
    except Exception as exc:
        write(label, dict(status="failed", before=before, after=stamp(), error=repr(exc),
                          worker_cpu_seconds=round(time.process_time() - cpu_start, 6)))
        raise
    cpu = round(time.process_time() - cpu_start, 6)
    after = stamp()
    write(label, dict(status="complete", before=before, after=after, worker_cpu_seconds=cpu, data=data))
    print(f"{label} complete at {after['awake_seconds']:.3f} awake seconds, {cpu:.6f} CPU seconds")


if __name__ == "__main__":
    main()
