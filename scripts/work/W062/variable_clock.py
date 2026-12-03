"""Stress reset origins and certify phase support with unknown body rotations."""

from collections import Counter
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import random
import time

from phase_lag import (
    BODY_CAP, BODY_COUNT, LAGS, LENGTHS, MODULUS, N, NOTE, PERIODS, RESULTS, SOURCE,
    SPLIT, Unavailable, audited_menu, chart_book, count_stratum, new_window, no_doubles,
    read_runes, rng_for, sha, utc, verify_body,
)
from source_null import BANDS, EVALUATION, REFERENCE, REFERENCE_COUNT, TEST_COUNT
from phase_lag import build_pair

ARMS = ("common", "variable")
CLOCKS = range(2, 17)
BOUND = 26
CAP = 150_000
FIRST_PER_CELL = 4
OUTPUT = RESULTS / "VARIABLE_CLOCK.json"


def make_controls(poems, names, period, number, namespace):
    charts = chart_book("phase", period, number, namespace)
    origin_rng = rng_for("origin", period, number, namespace)
    choices = (0,) * BODY_COUNT
    while not any(choices):
        choices = (0, *(origin_rng.randrange(period) for _ in range(BODY_COUNT - 1)))
    origins = {"common": (0,) * BODY_COUNT, "variable": choices}
    window_rng = rng_for("windows", period, number, namespace)
    packets = {arm: [] for arm in ARMS}
    sources = {arm: [] for arm in ARMS}
    forbidden = []
    caps = []
    for index, length in enumerate(LENGTHS):
        used, accepted = set(), []
        pending = list(ARMS)
        for _ in range(BODY_CAP):
            try:
                window = new_window(poems, names, length, forbidden, used, window_rng)
            except Unavailable:
                break
            used.add(window)
            name, lo, hi = window
            text = poems[name][lo:hi]
            for arm in pending.copy():
                origin = origins[arm][index]
                book = charts[origin:] + charts[:origin]
                cipher = bytes(book[t % period][letter] for t, letter in enumerate(text))
                if no_doubles(cipher):
                    verify_body("phase", text, cipher, book, period, ())
                    packets[arm].append(cipher)
                    sources[arm].append(text)
                    pending.remove(arm)
                    accepted.append(window)
            if not pending:
                break
        caps.extend([index + 1, arm] for arm in pending)
        forbidden.extend(accepted)
    return packets, sources, origins, caps


def true_clock_counts(packet, origins, period):
    result = {}
    for lag in LAGS:
        strata = [[[] for _ in range(period)] for _ in range(2)]
        for i, (body, origin) in enumerate(zip(packet, origins)):
            for t in range(lag, len(body)):
                strata[i >= SPLIT][(t + origin) % period].append((body[t - lag], body[t]))
        result[lag] = tuple(map(sum, zip(*(count_stratum(a, b) for a, b in zip(*strata)))))
    return result


def popcount(value):
    return bin(value).count("1")


def body_masks(packet, period):
    result = []
    for body in packet:
        masks = [0] * period
        for t, glyph in enumerate(body):
            masks[t % period] |= 1 << glyph
        result.append(tuple(masks))
    return result


def rotations(masks):
    return [masks[-offset:] + masks[:-offset] for offset in range(len(masks))]


def find_origins(packet, period, bound=BOUND, cap=CAP):
    original = body_masks(packet, period)
    if any(popcount(mask) > bound for masks in original for mask in masks):
        return "absent", None, 0
    order = sorted(range(len(packet)), key=lambda index: -len(packet[index]))
    oriented = [rotations(original[index]) for index in order[1:]]
    attempts = 0

    def search(depth, occupied):
        nonlocal attempts
        if depth == len(oriented):
            return ()
        for offset, rotation in enumerate(oriented[depth]):
            if attempts >= cap:
                raise Unavailable("Rotation placement cap")
            attempts += 1
            added = tuple(a | b for a, b in zip(occupied, rotation))
            if all(popcount(mask) <= bound for mask in added):
                suffix = search(depth + 1, added)
                if suffix is not None:
                    return (offset, *suffix)
        return None

    try:
        witness = search(0, original[order[0]])
    except Unavailable:
        return "unknown", None, attempts
    if witness is None:
        return "absent", None, attempts
    decoded = [0] * len(packet)
    for index, offset in zip(order, (0, *witness)):
        decoded[index] = offset
    return "witness", decoded, attempts


def audit_absence(packet, period, bound=BOUND, cap=CAP):
    """Independent frontier over distinct unions, with phases rotated by physical indexing."""
    ordered = sorted(packet, key=len, reverse=True)
    symbols = [tuple(frozenset(body[r::period]) for r in range(period)) for body in ordered]
    if any(len(channel) > bound for body in symbols for channel in body):
        return "absent", 0
    frontier = {symbols[0]}
    attempts = 0
    for table in symbols[1:]:
        next_frontier = set()
        for state in frontier:
            for origin in range(period):
                if attempts >= cap:
                    return "unknown", attempts
                attempts += 1
                grown = tuple(state[r] | table[(r - origin) % period] for r in range(period))
                if all(len(lane) <= bound for lane in grown):
                    next_frontier.add(grown)
        if not next_frontier:
            return "absent", attempts
        frontier = next_frontier
    return "witness exists", attempts


def verify_witness(packet, period, origins, bound=BOUND):
    phases = [
        {glyph for body, origin in zip(packet, origins)
         for t, glyph in enumerate(body) if (t + origin) % period == r}
        for r in range(period)
    ]
    assert max(map(len, phases)) <= bound
    charts = [sorted(group) + sorted(set(range(N)) - group) for group in phases]
    assert all(len(chart) == len(set(chart)) == N for chart in charts)
    for body, offset in zip(packet, origins):
        book = charts[offset:] + charts[:offset]
        text = bytes(book[t % period].index(glyph) for t, glyph in enumerate(body))
        assert max(text) < bound
        assert bytes(book[t % period][letter] for t, letter in enumerate(text)) == body
    return sha(b"".join(map(bytes, charts)))


def phase_bounds(values, reference):
    threshold = max(values.values())
    below = [sum(x < threshold for x in pool) for pool in reference]
    return {
        "maximum": str(threshold),
        "tail_exceedances": [max(len(pool) - n for pool, n in zip(reference, below)),
                             REFERENCE_COUNT - min(below)],
    }


def tiny_control():
    rng = random.Random("W062-variable-clock-small")
    feasible = 0
    for period in (2, 3, 4):
        for _ in range(24):
            packet = [bytes(rng.randrange(5) for _ in range(rng.randrange(3, 9))) for _ in range(4)]
            actual = any(
                all(len({glyph for body, origin in zip(packet, (0, *suffix))
                         for t, glyph in enumerate(body) if (t + origin) % period == r}) <= 3
                    for r in range(period))
                for suffix in product(range(period), repeat=len(packet) - 1)
            )
            state, offsets, _ = find_origins(packet, period, bound=3)
            assert state != "unknown" and actual == (state == "witness")
            if actual:
                verify_witness(packet, period, offsets, bound=3)
            else:
                assert audit_absence(packet, period, bound=3)[0] == "absent"
            feasible += actual
    return {"packets": 72, "feasible": feasible}


def controls(poems, reference):
    results = {}
    for period in PERIODS:
        rows = []
        for band, names in enumerate(BANDS):
            namespace = f"W062-variable-clock-band-{band}"
            for number in range(1, FIRST_PER_CELL + 1):
                ciphertext, text, origins, caps = make_controls(poems, names, period, number, namespace)
                row = {"band": band, "number": number, "origins": origins["variable"], "caps": caps}
                for arm in ARMS:
                    if len(ciphertext[arm]) != BODY_COUNT:
                        continue
                    assert (true_clock_counts(ciphertext[arm], origins[arm], period)
                            == true_clock_counts(text[arm], origins[arm], period))
                    row[arm] = phase_bounds(audited_menu(ciphertext[arm], MODULUS)[1], reference)
                if len(ciphertext["variable"]) == BODY_COUNT:
                    packet = ciphertext["variable"]
                    state, offsets, attempts = find_origins(packet, period)
                    assert state != "absent"
                    chart_hash = verify_witness(packet, period, offsets) if state == "witness" else None
                    row["variable_capacity"] = {
                        "status": state, "witness": offsets, "witness_chart_sha256": chart_hash,
                        "attempts": attempts,
                    }
                rows.append(row)
        counts = {arm: {
            "scorable": sum(arm in r for r in rows),
            "definite": sum(r[arm]["tail_exceedances"][1] <= 9 for r in rows if arm in r),
            "possible": sum(r[arm]["tail_exceedances"][0] <= 9 for r in rows if arm in r),
        } for arm in ARMS}
        results[period] = {"rows": rows, "score_flags": counts}
        print("origins", period, counts, flush=True)
    return results


def feedback(poems, observed):
    rows = []
    for period in PERIODS:
        for band, names in enumerate(BANDS):
            namespace = f"W062-source-null-evaluation-band-{band}"
            for number in range(1, TEST_COUNT + 1):
                packet, _, _ = build_pair(poems, period, number, namespace, names)
                ciphertext = packet["feedback"]
                receipt = observed["cells"][f"{period}/{band}"]["rows"][number - 1]["feedback"]
                assert sha(b"".join(ciphertext)) == receipt["cipher_sha256"]
                checks = {}
                for clock in CLOCKS:
                    decision, offsets, attempts = find_origins(ciphertext, clock)
                    row = {"search": decision, "attempts": attempts}
                    if decision == "absent":
                        replay, attempt_replay = audit_absence(ciphertext, clock)
                        assert replay in ("absent", "unknown")
                        row.update(replay=replay, replay_attempts=attempt_replay)
                    elif decision == "witness":
                        row.update(origins=offsets,
                                   chart_sha256=verify_witness(ciphertext, clock, offsets))
                    checks[clock] = row
                rows.append({"period": period, "band": band, "number": number, "clocks": checks})
            print("origin feedback", period, band, flush=True)
    return rows


def main():
    start = utc()
    clock = time.perf_counter()
    note = NOTE.read_text().split("### Follow-up I — Unknown body clocks and exact alphabet capacity\n", 1)[1]
    protocol = note.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0]
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    raw_ref, raw_obs = REFERENCE.read_bytes(), EVALUATION.read_bytes()
    ref, obs = json.loads(raw_ref), json.loads(raw_obs)
    assert obs["reference_sha256"] == sha(raw_ref) and ref["source_sha256"] == sha(source)
    pools = [list(map(Fraction, details["maxima"])) for details in ref["cells"].values()]
    small = tiny_control()
    paired = controls(poems, pools)
    generated = feedback(poems, obs)
    counts = Counter()
    for trial in generated:
        for item in trial["clocks"].values():
            if item["search"] == "absent" and item["replay"] == "absent":
                counts["absent_replayed"] += 1
            elif item["search"] == "witness":
                counts["witnesses"] += 1
            else:
                counts["unknown"] += 1
    data = {"start_utc": start, "end_utc": utc(),
            "elapsed_seconds": time.perf_counter() - clock,
            "script_sha256": sha(Path(__file__).read_bytes()), "protocol_sha256": sha(protocol.encode()),
            "source_sha256": sha(source), "verse_reference_sha256": sha(raw_ref),
            "verse_evaluation_sha256": sha(raw_obs),
            "tiny": small, "controls": paired, "feedback": generated,
            "feedback_model_counts": counts}
    OUTPUT.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(json.dumps(counts), flush=True)


if __name__ == "__main__":
    main()
