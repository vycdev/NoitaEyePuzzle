"""Model-based calibration of post-opening repeats for W337."""

import random
import re
import time
import unicodedata
from collections import Counter
from itertools import combinations, product

from scripts.work.W337 import model, replay, trial


SIZE = model.SIZE
PREFIX = 24
COUNT = 999
FREE_COUNT = 32
SEED = trial.SEED * 100 + 4
CPU_CAP = 900
ENGLISH = "data/reference_texts/kalevala_english_pg5186.txt"
BOOKS = (
    ("English preface", ENGLISH, 120, 1106),
    ("English verse", ENGLISH, 1239, None),
    ("Finnish verse", "data/reference_texts/kalevala_finnish_pg7000.txt", 96, None),
    ("Finnish tales", "data/raw/gutenberg_45046_finnish.txt", None, None),
)
RANK = {letter: rank for rank, letter in enumerate(model.ALPHABET)}
PUPIL = tuple(model.selector(model.pupil(c)) for c in range(SIZE))
CHARTS = model.build_charts()


def load_book(path, first_line, last_line):
    raw = (model.ROOT / path).read_bytes()
    lines = raw.decode("utf-8-sig").splitlines()
    if first_line is None:
        first_line = next(i + 2 for i, line in enumerate(lines) if line.startswith("*** START OF"))
    if last_line is None:
        last_line = next(i for i, line in enumerate(lines) if line.startswith("*** END OF"))
    normalized = unicodedata.normalize("NFC", "\n".join(lines[first_line - 1:last_line]).upper())
    text = " ".join(re.findall(r"[A-ZÅÄÖ]+", normalized))
    return text, {"file": path, "file_sha256": trial.sha256(raw), "first_line": first_line,
                  "last_line": last_line, "normalized_chars": len(text),
                  "normalized_sha256": trial.sha256(text.encode("utf-8"))}


def prefix(first, second):
    return next((i for i in range(PREFIX) if first[i] != second[i]), PREFIX)


def opening_shape(packet):
    return tuple(tuple(prefix(a, b) for a in packet[:i]) for i, b in enumerate(packet))


def make_sources(text, starts, shape, lengths, rng):
    sources, intervals = [], []
    for i, length in enumerate(lengths):
        reused = max(shape[i], default=1)
        head = "_" if i == 0 else sources[shape[i].index(reused)][:reused]
        need = length - reused
        for _ in range(256):
            start = rng.choice(starts)
            stop = start + need
            if any(start < prev_stop and prev_start < stop for prev_start, prev_stop in intervals):
                continue
            source = head + text[start:stop]
            if tuple(prefix(earlier, source) for earlier in sources) == shape[i]:
                sources.append(source)
                intervals.append((start, stop))
                break
        else:
            raise RuntimeError(f"Opening-matched source enrollment capped at panel {i}")
    return tuple(sources), intervals


def source_shuffle(sources, rng):
    shuffled = []
    for source in sources:
        tail = list(source[PREFIX:])
        rng.shuffle(tail)
        shuffled.append(source[:PREFIX] + "".join(tail))
        assert sorted(shuffled[-1][PREFIX:]) == sorted(source[PREFIX:])
    return tuple(shuffled)


def select_charts(setting):
    return CHARTS if setting.order == "natural" else (CHARTS[1], CHARTS[0], CHARTS[2])


def encrypt_ranked(ranks, setting):
    charts = select_charts(setting)
    encrypted = setting.frame == "encrypted"
    output = [] if encrypted else [66]
    q, slot = 0, 2 if encrypted else PUPIL[66]
    feedback = setting.driver != "pupil-unit"
    cyclic = setting.driver == "cyclic-feedback"
    for t, p in enumerate(ranks[int(not encrypted):]):
        chart = charts[t % 3 if cyclic else slot]
        c = chart[(p + q) % SIZE]
        output.append(c)
        q += 1 + (c % 5 if feedback else 0)
        slot = PUPIL[c]
    assert output[0] == 66
    return tuple(output)


def repeat_count(body):
    return sum(a == b for a, b in zip(body[PREFIX:], body[PREFIX + 1:]))


def menu_doubles(ranked):
    return [sum(repeat_count(encrypt_ranked(body, setting)) for body in ranked) for setting in model.MENU]


def replay_packet(sources, shape, scores):
    orientation = {i: replay.digits(i)[1] for i in range(SIZE)}
    for setting, expected in zip(model.MENU, scores):
        trim = int(setting.frame == "external")
        glyphs = tuple(range(SIZE))
        bodies = [replay.encode(source[trim:], glyphs, setting, orientation)[0] for source in sources]
        assert opening_shape(bodies) == shape
        assert sum(len(body) - PREFIX - 1 for body in bodies) == 802
        assert sum(repeat_count(body) for body in bodies) == expected
        for source, body in zip(sources, bodies):
            assert body == encrypt_ranked(tuple(map(RANK.__getitem__, source)), setting)


def two_step_checks():
    checked = 0
    for setting in model.MENU:
        if setting.frame == "external":
            continue  # Local two-step laws coincide after the forced indicator.
        charts = select_charts(setting)
        oracle = replay.Encoder(tuple(range(SIZE)), setting, {})
        addresses = tuple({glyph: p for p, glyph in enumerate(chart)} for chart in charts)
        for slot, q, p in product(range(3), range(SIZE), range(SIZE)):
            c = charts[slot][(p + q) % SIZE]
            advance = 1 if setting.driver == "pupil-unit" else 1 + c % 5
            following = (slot + 1) % 3 if setting.driver == "cyclic-feedback" else PUPIL[c]
            needed_step = addresses[following][c] - addresses[slot][c] - advance
            next_p = (p + needed_step) % SIZE
            rotation = (q + advance) % SIZE
            next_table = oracle.charts[following][rotation:] + oracle.charts[following][:rotation]
            assert next_table[next_p] == c and next_table[(next_p + 1) % SIZE] != c
            if c >= 29:
                assert needed_step == -advance
            checked += 1
    return checked


def adaptive_cost(source, clock, frame, prefix=PREFIX, exhaustive=False):
    """Two cheapest distinct last glyphs per phase suffice for a repeat cost of one."""
    trim = int(frame == "external")
    states = {0: {66 if trim else -1: 0}}
    steps = tuple(1 + (c % 5 if clock == "feedback" else 0) for c in range(SIZE))
    for t, p in enumerate(source[trim:], start=trim):
        following = {}
        for q, previous in states.items():
            position = (p + q) % SIZE
            for c in {chart[position] for chart in CHARTS}:
                price = min(cost + (t > prefix and last == c) for last, cost in previous.items())
                if t == 0:
                    assert c == 66
                target = following.setdefault((q + steps[c]) % SIZE, {})
                if c not in target or price < target[c]:
                    target[c] = price
        if not exhaustive:
            for q, outcomes in following.items():
                if len(outcomes) > 2:
                    following[q] = dict(sorted(outcomes.items(), key=lambda pair: pair[1])[:2])
        states = following
    return min(cost for outcomes in states.values() for cost in outcomes.values())


def enumerated_cost(body, clock, frame, prefix):
    trim = int(frame == "external")
    costs = []
    for selectors in product(range(3), repeat=len(body) - trim):
        q = 0
        ciphertext = [66] if trim else []
        for slot, p in zip(selectors, body[trim:]):
            chart = CHARTS[slot]
            c = (chart[q:] + chart[:q])[p]
            q = (q + 1 + (divmod(c, 5)[1] if clock == "feedback" else 0)) % SIZE
            ciphertext.append(c)
        costs.append(sum(ciphertext[i] == ciphertext[i - 1] for i in range(prefix + 1, len(body))))
    return min(costs)


ADAPTIVE = tuple(product(("feedback", "unit"), ("encrypted", "external")))


def qualify(rng):
    two_step = two_step_checks()
    for case in range(64):
        body = [RANK["_"]] + [rng.randrange(SIZE) for _ in range(rng.randrange(2, 6))]
        clock, frame = ADAPTIVE[case % len(ADAPTIVE)]
        prefix = case % 2
        assert adaptive_cost(body, clock, frame, prefix) == adaptive_cost(body, clock, frame, prefix, True)
        assert adaptive_cost(body, clock, frame, prefix) == enumerated_cost(body, clock, frame, prefix)
    return {"repeat_condition_rows": two_step, "tiny_exhaustions": 64}


def book_run(text, shape, lengths, master, cpu_deadline):
    starts = [i for i in range(len(text) - max(lengths)) if not i or text[i - 1] == " "]
    assert len(starts) >= 500
    minima = {arm: Counter() for arm in ("natural", "shuffled")}
    by_setting = {arm: [Counter() for _ in model.MENU] for arm in minima}
    selected = {}
    adaptive = {f"{clock}/{frame}": Counter() for clock, frame in ADAPTIVE}
    audited = {arm: set() for arm in minima}
    drawn = []
    for case in range(COUNT):
        if time.process_time() >= cpu_deadline:
            raise RuntimeError(f"No-double study CPU cap after {case}/{COUNT} cases in active stratum")
        seed = master.getrandbits(64)
        rng = random.Random(seed)
        sources, intervals = make_sources(text, starts, shape, lengths, rng)
        assert opening_shape(sources) == shape
        drawn.append((seed, intervals))
        pairs = (("natural", sources), ("shuffled", source_shuffle(sources, rng)))
        for arm, packet in pairs:
            ranked = tuple(tuple(map(RANK.__getitem__, body)) for body in packet)
            scores = menu_doubles(ranked)
            best = min(scores)
            minima[arm][best] += 1
            for histogram, count in zip(by_setting[arm], scores):
                histogram[count] += 1
            if arm not in selected or best < selected[arm][0]:
                selected[arm] = best, case, packet, scores
            if case in (0, COUNT - 1) or best == 0:
                replay_packet(packet, shape, scores)
                audited[arm].add(case)
            if arm == "natural" and case < FREE_COUNT:
                for clock, frame in ADAPTIVE:
                    costs = [adaptive_cost(body, clock, frame) for body in ranked]
                    if case == 0:
                        assert costs == [adaptive_cost(body, clock, frame, exhaustive=True) for body in ranked]
                    matching = [i for i, setting in enumerate(model.MENU) if setting.frame == frame
                                and (setting.driver == "pupil-unit") == (clock == "unit")]
                    assert sum(costs) <= min(scores[i] for i in matching)
                    adaptive[f"{clock}/{frame}"][sum(costs)] += 1
    for arm, (_, case, packet, scores) in selected.items():
        if case not in audited[arm]:
            replay_packet(packet, shape, scores)
            audited[arm].add(case)
    return {"minimum_repeats": minima, "by_setting": by_setting, "adaptive_selector": adaptive,
            "independently_replayed_cases": {arm: sorted(cases) for arm, cases in audited.items()},
            "first_minimum_case": {arm: row[1] for arm, row in selected.items()},
            "natural_zero_tail": (1 + minima["natural"][0]) / (COUNT + 1),
            "source_draws": drawn}


def main():
    start, cpu = time.perf_counter(), time.process_time()
    checks = qualify(random.Random(SEED))
    raw, records = model.read_csv(model.CSV.read_bytes())
    replay.read_physical(model.JSON.read_bytes(), model.NAMES, records)
    eye = tuple(body[1:] for body in raw)
    assert all(body[0] == 66 for body in eye)
    assert sum(repeat_count(body) for body in eye) == 0
    assert sum(len(body) - PREFIX - 1 for body in eye) == 802
    shape, lengths = opening_shape(eye), tuple(map(len, eye))
    assert len(tuple(combinations(eye, 2))) == sum(map(len, shape)) == 36
    master = random.Random(SEED)
    strata, draws = {}, {}
    for name, path, first, last in BOOKS:
        text, metadata = load_book(path, first, last)
        report = book_run(text, shape, lengths, master, cpu + CPU_CAP)
        draws[name] = report.pop("source_draws")
        report["corrected_tail"] = min(1, len(BOOKS) * report["natural_zero_tail"])
        strata[name] = {"source": metadata, **report}
        print(f"{name} done, zero tail = {report['natural_zero_tail']:.3f}", flush=True)
    seed_artifact = trial.dump(model.SCRATCH / "source_draws.json", draws, compact=True)
    result = {"regenerate": "python3 -B -m scripts.work.W337.doubles", "seed": SEED,
              "cases_per_stratum": COUNT, "adaptive_cases_per_stratum": FREE_COUNT,
              "eye_known_repeat_pairs": 0, "positions_scored": 802, "prefix_shape": shape,
              "checks": checks, "strata": strata, "menu": [setting.label for setting in model.MENU],
              "draw_receipt": seed_artifact, "cpu_cap_seconds": CPU_CAP,
              "cpu_seconds": time.process_time() - cpu, "wall_seconds": time.perf_counter() - start}
    trial.dump(model.RESULTS / "doubles.json", result)
    print(result["checks"], result["wall_seconds"], flush=True)


if __name__ == "__main__":
    main()
