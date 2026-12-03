"""Synthetic qualification of W044's lag score within matched clock residues."""

from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W044"))
from conditional_lag import (  # noqa: E402
    BODY_CAP, LAGS, LENGTHS, RUNES, SHUFFLE_CAP, SHUFFLES, SIGNS, SOURCE,
    Unavailable, autokey_encode, dot, no_doubles, read_runes, sha, utc,
)

NOTE = ROOT / "notes/work/WORK_W062.md"
RESULTS = ROOT / "results/work/W062"
PERIODS = (2, 4, 8)
ARMS = ("feedback", "phase")
MODULUS = 8
PACKETS_PER_PERIOD = 4
BODY_COUNT = len(LENGTHS)
SPLIT = 6
N = len(SIGNS)
SOURCE_CAP = 10_000


def rng_for(purpose, period, number, namespace="W062"):
    return random.Random(f"{namespace}|20261203094245|{purpose}|{period}|{number}")


def new_window(poems, names, length, forbidden, used, rng):
    counts = [len(poems[name]) - length + 1 for name in names]
    total = sum(counts)
    for _ in range(SOURCE_CAP):
        lo = rng.randrange(total)
        for name, count in zip(names, counts):
            if lo < count:
                break
            lo -= count
        hi = lo + length
        candidate = (name, lo, hi)
        if candidate in used:
            continue
        if all(rune != name or stop <= lo or hi <= start for rune, start, stop in forbidden):
            return candidate
    raise Unavailable("Source window start-draw cap")


def chart_book(arm, period, number, namespace):
    rng = rng_for(arm, period, number, namespace)
    charts = [tuple(rng.sample(SIGNS, N)) for _ in range(N if arm == "feedback" else period)]
    assert all(set(chart) == set(SIGNS) for chart in charts)
    return charts


def verify_body(arm, text, glyphs, charts, period, history):
    inverse = [{glyph: letter for letter, glyph in enumerate(chart)} for chart in charts]
    decoded = []
    rebuilt = []
    for pos, glyph in enumerate(glyphs):
        if arm == "phase":
            chart = pos % period
            chart_replay = chart
        elif pos < period:
            chart = history[pos]
            chart_replay = chart
        else:
            chart = glyphs[pos - period]
            chart_replay = rebuilt[pos - period]
        decoded.append(inverse[chart][glyph])
        rebuilt.append(charts[chart_replay][text[pos]])
    assert bytes(decoded) == text and bytes(rebuilt) == glyphs
    assert len(glyphs) == len(text) and no_doubles(glyphs)


def build_pair(poems, period, number, namespace="W062", names=None, arms=ARMS):
    if names is None:
        names = RUNES[period]
    windows_rng = rng_for("windows", period, number, namespace)
    history_rng = rng_for("history", period, number, namespace)
    books = {arm: chart_book(arm, period, number, namespace) for arm in arms}
    encoded = {arm: [] for arm in arms}
    plaintext = {arm: [] for arm in arms}
    receipt = {arm: {
        "chart_sha256": sha(b"".join(map(bytes, charts))), "bodies": [],
    } for arm, charts in books.items()}
    forbidden = []
    for body, length in enumerate(LENGTHS, 1):
        accepted = []
        used = set()
        pending = list(arms)
        for attempt in range(1, BODY_CAP + 1):
            try:
                window = new_window(poems, names, length, forbidden, used, windows_rng)
            except Unavailable:
                for arm in pending:
                    receipt[arm]["bodies"].append({
                        "body": body, "attempts": attempt - 1, "status": "source cap",
                    })
                pending.clear()
                break
            used.add(window)
            name, lo, hi = window
            text = poems[name][lo:hi]
            for arm in pending.copy():
                charts = books[arm]
                if arm == "feedback":
                    history = tuple(history_rng.randrange(N) for _ in range(period))
                    glyphs = bytes(autokey_encode(text, charts, history))
                else:
                    history = ()
                    glyphs = bytes(charts[pos % period][letter] for pos, letter in enumerate(text))
                if no_doubles(glyphs):
                    verify_body(arm, text, glyphs, charts, period, history)
                    encoded[arm].append(glyphs)
                    plaintext[arm].append(text)
                    receipt[arm]["bodies"].append({
                        "body": body, "attempts": attempt, "window": window,
                        "source_sha256": sha(text), "ciphertext_sha256": sha(glyphs),
                        "history": history, "status": "complete",
                    })
                    accepted.append(window)
                    pending.remove(arm)
            if not pending:
                break
        for arm in pending:
            receipt[arm]["bodies"].append({
                "body": body, "attempts": BODY_CAP, "status": "encoder cap",
            })
        forbidden.extend(accepted)
    return encoded, plaintext, receipt


def events(packet, lag, phase, modulus):
    first = lag + (phase - lag) % modulus
    return [
        (prior, current)
        for body in packet
        for prior, current in zip(body[first - lag::modulus], body[first::modulus])
    ]


def count_stratum(left, right):
    left_priors, left_outputs = zip(*left)
    right_priors, right_outputs = zip(*right)
    return (
        dot(Counter(left), Counter(right)),
        dot(Counter(left_priors), Counter(right_priors)),
        dot(Counter(left_outputs), Counter(right_outputs)),
        len(left) * len(right),
    )


def count_menu(packet, modulus=MODULUS):
    counts = {}
    for lag in LAGS:
        per_phase = [
            count_stratum(events(packet[:SPLIT], lag, phase, modulus),
                          events(packet[SPLIT:], lag, phase, modulus))
            for phase in range(modulus)
        ]
        counts[lag] = tuple(map(sum, zip(*per_phase)))
    return counts


def literal_counts(packet, lag, modulus):
    joint = same_prior = same_out = pairs = 0
    for train in packet[:SPLIT]:
        for test in packet[SPLIT:]:
            for t in range(lag, len(train)):
                first = lag + (t - lag) % modulus
                for u in range(first, len(test), modulus):
                    pairs += 1
                    prior_match = train[t - lag] == test[u - lag]
                    out_match = train[t] == test[u]
                    same_prior += prior_match
                    same_out += out_match
                    joint += prior_match and out_match
    return joint, same_prior, same_out, pairs


def replay_menu(packet, modulus):
    """Count by a direct lookup for each held-out position against pooled training."""
    counts = {}
    for lag in LAGS:
        prior = Counter()
        out = Counter()
        joint = Counter()
        size = Counter()
        for body in packet[:SPLIT]:
            for t in range(lag, len(body)):
                phase = t % modulus
                before, current = body[t - lag], body[t]
                prior[phase, before] += 1
                out[phase, current] += 1
                joint[phase, before, current] += 1
                size[phase] += 1
        matches = same_prior = same_out = pairs = 0
        for body in packet[SPLIT:]:
            for t in range(lag, len(body)):
                phase = t % modulus
                before, current = body[t - lag], body[t]
                matches += joint[phase, before, current]
                same_prior += prior[phase, before]
                same_out += out[phase, current]
                pairs += size[phase]
        counts[lag] = matches, same_prior, same_out, pairs
    return counts


def excess(counts):
    joint, conditional, same, total = counts
    if conditional == 0:
        raise Unavailable("Zero pooled conditioner denominator")
    return Fraction(joint, conditional) - Fraction(same, total)


def audited_menu(packet, modulus):
    counts = count_menu(packet, modulus)
    assert counts == replay_menu(packet, modulus)
    return counts, {lag: excess(component) for lag, component in counts.items()}


def shuffle_body(body, rng, modulus, expected):
    by_phase = [list(body[phase::modulus]) for phase in range(modulus)]
    out = bytearray(len(body))
    for attempts in range(1, SHUFFLE_CAP + 1):
        for phase, values in enumerate(by_phase):
            rng.shuffle(values)
            out[phase::modulus] = bytes(values)
        if no_doubles(out):
            assert [Counter(out[i::modulus]) for i in range(modulus)] == expected
            return bytes(out), attempts
    raise Unavailable("Residue-preserving no-double shuffle cap")


def compare(packet, rng, planted_lag=None, modulus=MODULUS):
    if len(packet) != BODY_COUNT:
        return {"status": "incomplete", "reason": "At least one encoder body capped"}
    counts = count_menu(packet, modulus)
    assert counts == {lag: literal_counts(packet, lag, modulus) for lag in LAGS}
    expected = [[Counter(body[i::modulus]) for i in range(modulus)] for body in packet]
    try:
        values = {lag: excess(component) for lag, component in counts.items()}
    except Unavailable as issue:
        return {"status": "incomplete", "reason": str(issue), "counts": counts}
    highest = max(values.values())
    top_lags = [lag for lag, value in values.items() if value == highest]
    threshold = highest if planted_lag is None else values[planted_lag]
    distinct = set()
    digest = hashlib.sha256()
    maxima = []
    attempts_sum = attempts_max = 0
    for null_number in range(1, SHUFFLES + 1):
        try:
            surrogate, attempts = zip(*(
                shuffle_body(body, rng, modulus, histograms)
                for body, histograms in zip(packet, expected)
            ))
            _, these_values = audited_menu(surrogate, modulus)
        except Unavailable as issue:
            return {
                "status": "incomplete", "reason": str(issue), "null_number": null_number,
                "completed_nulls": len(maxima), "distinct_nulls": len(distinct),
                "counts": counts, "top_lags": top_lags,
                "shuffle_attempts_sum_completed": attempts_sum,
                "shuffle_attempts_max_completed": attempts_max,
            }
        raw = b"".join(surrogate)
        digest.update(raw)
        distinct.add(raw)
        attempts_sum += sum(attempts)
        attempts_max = max(attempts_max, max(attempts))
        maxima.append(max(these_values.values()))
    if len(distinct) < 100:
        return {"status": "incomplete", "reason": "Fewer than 100 distinct null packets",
                "completed_nulls": len(maxima), "distinct_nulls": len(distinct)}
    tail = sum(score >= threshold for score in maxima)
    return {
        "status": "complete",
        "counts": counts,
        "top_lags": top_lags,
        "tail_threshold": str(threshold),
        "null_ge": tail,
        "p_menu": (1 + tail) / (1 + SHUFFLES),
        "null_maxima": [str(score) for score in maxima],
        "distinct_nulls": len(distinct),
        "null_stream_sha256": digest.hexdigest(),
        "shuffle_attempts_sum": attempts_sum,
        "shuffle_attempts_max": attempts_max,
    }


def qualification(pairs):
    plant_pass = flags = plant_missing = phase_missing = 0
    for pair in pairs:
        trial = pair["feedback"]["comparison"]
        if trial["status"] == "complete":
            plant_pass += trial["top_lags"] == [pair["period"]] and trial["null_ge"] <= 9
        else:
            plant_missing += 1
        control = pair["phase"]["comparison"]
        if control["status"] == "complete":
            flags += control["null_ge"] <= 9
        else:
            phase_missing += 1
    complete = not (plant_missing or phase_missing)
    decision = "passed" if complete and plant_pass >= 9 and flags <= 1 else (
        "failed" if complete else "incomplete"
    )
    return {
        "plant_passes": plant_pass, "phase_flags": flags, "plant_missing": plant_missing,
        "phase_missing": phase_missing, "decision": decision,
    }


def base():
    start = utc()
    clock = time.perf_counter()
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0]
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    pairs = []
    for period in PERIODS:
        for number in range(1, PACKETS_PER_PERIOD + 1):
            encoded, _, pair = build_pair(poems, period, number)
            pair.update(period=period, number=number)
            for arm in ARMS:
                pair[arm]["comparison"] = compare(
                    encoded[arm], rng_for(arm + "-shuffle", period, number),
                    period if arm == "feedback" else None,
                )
            pairs.append(pair)
            print(f"{period}/{number}", {
                arm: {key: pair[arm]["comparison"].get(key)
                      for key in ("status", "top_lags", "p_menu", "reason")}
                for arm in ARMS
            }, flush=True)
    outcome = qualification(pairs)
    receipt = {
        "start_utc": start, "end_utc": utc(),
        "elapsed_seconds": time.perf_counter() - clock,
        "python": sys.version.split()[0], "source_sha256": sha(source),
        "protocol_sha256": sha(protocol.encode()),
        "script_sha256": sha(Path(__file__).read_bytes()),
        "w044_source_sha256": sha((ROOT / "scripts/work/W044/conditional_lag.py").read_bytes()),
        "lengths": LENGTHS, "lag_menu": list(LAGS), "modulus": MODULUS,
        "shuffles_per_complete_packet": SHUFFLES,
        "score_counts_order": ["joint", "same_prior", "same_output", "cross_pairs"],
        "pairs": pairs, "qualification": outcome,
    }
    (RESULTS / "BASE.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(outcome), flush=True)


if __name__ == "__main__":
    base()
