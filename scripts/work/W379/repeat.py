"""Sensitivity to doubled letters with repeat collapse and a single marker."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import groupby
import json
from random import Random
from time import perf_counter, process_time

from core import INVOCATION, NOTE, OUT, QUOTE, eye_records, load, menu, score, summary
from run import plant_controls

TREATMENTS = ("collapse", "marker")


def runs(text):
    return ["".join(portion) for _, portion in groupby(text)]


def render(pieces, treatment):
    if treatment == "collapse":
        return "".join(piece[0] for piece in pieces)
    return "".join(piece[0] + "~"*(len(piece) - 1) for piece in pieces)


def expand_marker(text):
    decoded = []
    for token in text:
        decoded.append(decoded[-1] if token == "~" else token)
    return "".join(decoded)


def no_doubles(text):
    return all(a != b for a, b in zip(text, text[1:]))


def eligible(invocation, quote):
    return (len(set(invocation[3:]).intersection(invocation[:3] + quote) - {"~"}) == 4
            and all(map(no_doubles, (invocation, invocation + quote,
                                     invocation[:3] + quote + invocation[3:]))))


def quote_shuffle(seed):
    rng = Random(seed)
    start, second = runs(INVOCATION), runs(QUOTE)
    for attempt in range(1, 4097):
        a, b = start[:], second[:]
        rng.shuffle(a)
        rng.shuffle(b)
        if any(len(part) != 1 for part in a[:3]):
            continue
        transformed = {t: (render(a, t), render(b, t)) for t in TREATMENTS}
        if all(eligible(*setting) for setting in transformed.values()):
            assert Counter(a) == Counter(start) and Counter(b) == Counter(second)
            assert expand_marker(transformed["marker"][0]) == "".join(a)
            assert expand_marker(transformed["marker"][1]) == "".join(b)
            return transformed, attempt
    raise RuntimeError("paired quote shuffle exceeded its declared cap")


def clock_shuffle(bodies, seed, end):
    rng = Random(seed)
    alphabet = sorted({glyph for body in bodies for glyph in body} - {66})
    transformed = [list(body) for body in bodies]
    attempt_max = 0
    for clock in range(1, end + 1):
        field = [body[clock] for body in bodies]
        non_marker = sorted(set(field) - {66})
        for attempt in range(1, 257):
            chart = dict(zip(non_marker, rng.sample(alphabet, len(non_marker))))
            chart[66] = 66
            replacement = [chart[glyph] for glyph in field]
            safe = all(body[clock - 1] != glyph and
                       (clock < end or body[clock + 1] != glyph)
                       for body, glyph in zip(transformed, replacement))
            if safe:
                break
        else:
            raise RuntimeError(f"same-clock shuffle exceeded cap at column {clock}")
        attempt_max = max(attempt, attempt_max)
        for body, glyph in zip(transformed, replacement):
            body[clock] = glyph
        assert all((field[i] == field[j]) == (replacement[i] == replacement[j])
                   for i in range(len(bodies)) for j in range(i))
    packet = tuple(tuple(body) for body in transformed)
    for before, after in zip(bodies, packet):
        assert before[0] == after[0] and before[end + 1:] == after[end + 1:]
        assert no_doubles(after)
        assert tuple(i for i, glyph in enumerate(before) if glyph == 66) == tuple(
            i for i, glyph in enumerate(after) if glyph == 66
        )
    return packet, attempt_max


def packet_scores(formulas, packet, replay, starts, replay_starts):
    stats = []
    for treatment in TREATMENTS:
        invocation, quote = formulas[treatment]
        local, outcomes = menu(packet, replay, starts, replay_starts, invocation, quote)
        stats.append([
            score(outcomes),
            sum(result.exact for result in outcomes.values()),
            sum(result.training_clash is None for result in outcomes.values()),
            *(sum(key[-1] == arm and clash is None for key, clash in local.items())
              for arm in ("plain", "interposition", "juxtaposition"))
        ])
    return stats


def execute(started_utc):
    begin, cpu = perf_counter(), process_time()
    freeze_digest = hashlib.sha256(NOTE.read_bytes()).hexdigest()
    _, coordinates, bodies, replay, starts, replay_starts = load()
    formulas = {t: (render(runs(INVOCATION), t), render(runs(QUOTE), t)) for t in TREATMENTS}
    assert all(eligible(*setting) for setting in formulas.values())
    assert tuple(map(expand_marker, formulas["marker"])) == (INVOCATION, QUOTE)
    eyes, controls = {}, {}
    total = 0
    for treatment, seed in zip(TREATMENTS, (3792268100, 3792268600)):
        invocation, quote = formulas[treatment]
        controls[treatment] = plant_controls(invocation, quote, seed)
        for key, cases in controls[treatment].items():
            assert all(case["all_qualified"] == (key in ("interposition", "juxtaposition"))
                       for case in cases)
        local, outcomes = menu(bodies, replay, starts, replay_starts, invocation, quote)
        eyes[treatment] = {"summary": summary(local, outcomes),
                           "records": eye_records(local, outcomes, coordinates)}
        total += score(outcomes)
    last = max(max(s) for s in starts) + max(sum(map(len, f)) for f in formulas.values()) - 1
    source_null, clock_null, source_attempts, clock_attempts = [], [], [], []
    for replicate in range(999):
        shuffled, attempts = quote_shuffle(3792269200 + replicate)
        source_attempts.append(attempts)
        assert all(tuple(map(len, shuffled[t])) == tuple(map(len, formulas[t]))
                   for t in TREATMENTS)
        source_null.append(packet_scores(shuffled, bodies, replay, starts, replay_starts))
        shifted, attempts = clock_shuffle(bodies, 3792270300 + replicate, last)
        clock_attempts.append(attempts)
        clock_null.append(packet_scores(formulas, shifted, shifted, starts, replay_starts))
    def tail(draws):
        return [1 + sum(sum(row[0] for row in draw) >= total for draw in draws), len(draws) + 1]

    payload = {
        "started_utc": started_utc, "note_at_run_sha256": freeze_digest,
        "formula": formulas, "score": total, "eyes": eyes, "controls": controls,
        "null_stat_fields": ["qualified", "full_fit", "training_fit",
                             "plain_local", "interposition_local", "juxtaposition_local"],
        "quote_null": source_null, "quote_tail": tail(source_null),
        "quote_attempts_max": max(source_attempts), "clock_null": clock_null,
        "clock_tail": tail(clock_null), "clock_attempts_max": max(clock_attempts),
        "clock_last": last, "wall_seconds": perf_counter() - begin, "cpu_seconds": process_time() - cpu,
    }
    (OUT / "repeat.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n",
                                  encoding="utf-8")
    print("Eye summaries", {key: info["summary"] for key, info in eyes.items()}, flush=True)
    for label, packets in (("quote", source_null), ("clock", clock_null)):
        support = Counter(tuple(sum(row[i] for row in packet) for i in range(6))
                          for packet in packets)
        print(label, "tail", tail(packets), "total stat vectors", dict(support), flush=True)
    print("Max shuffle attempts", max(source_attempts), max(clock_attempts),
          "Wall seconds", payload["wall_seconds"], flush=True)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--started-utc", required=True)
    execute(parser.parse_args().started_utc)
