"""Evaluate exact Euler support and the registered interior-histogram null."""

from collections import Counter
import json
import random
import time

from euler_support import exact
from inputs import HERE, NOTE, OUT, digest, make_runs, read_inputs, utc, write
from replay import from_runs, native
from scan import Run, exposure
from screen import WIDTHS, verified_arm


N_DRAWS = 999
ATTEMPTS = 10_000


def shuffle(word, rng):
    if len(word) <= 2:
        return word, 1
    interior = list(word[1:-1])
    for attempt in range(1, ATTEMPTS + 1):
        rng.shuffle(interior)
        made = (word[0], *interior, word[-1])
        if all(a != b for a, b in zip(made, made[1:])):
            return made, attempt
    return None, ATTEMPTS


def histogram_null(runs, observed):
    started, start_cpu = utc(), time.process_time()
    scores = {width: Counter() for width in WIDTHS}
    selection = {width: Counter() for width in WIDTHS}
    movement = Counter()
    draw_attempts = Counter()
    digests = set()
    halted = None
    for case in range(1, N_DRAWS + 1):
        rng = random.Random(f"W310|histogram|{case}")
        variant, changed = [], 0
        for run in runs:
            made, attempt = shuffle(run.word, rng)
            if made is None:
                halted = dict(case=case, panel=run.panel, row=run.row, start=run.start, attempts=attempt)
                break
            assert len(made) == len(run.word) and (made[0], made[-1]) == (run.word[0], run.word[-1])
            assert Counter(made) == Counter(run.word)
            assert all(a != b for a, b in zip(made, made[1:]))
            changed += sum(a != b for a, b in zip(run.word, made))
            draw_attempts[attempt] += 1
            variant.append(Run(run.panel, run.row, run.start, made))
        if halted:
            break
        digests.add(digest(bytes(glyph for run in variant for glyph in run.word)))
        movement[changed] += 1
        slots = from_runs(variant)
        for width in WIDTHS:
            _, held, pair, _, outcome = verified_arm(variant, width, slots)
            reaches = bool(exposure(held.heads)["reaching_floor"])
            scores[width][outcome["score"]] += 1
            selection[width]["packets_with_pair"] += pair is not None
            selection[width]["packets_with_any_exposure"] += reaches
            selection[width]["packets_with_selected_exposure"] += outcome["exposed"]
            selection[width]["packets_with_any_success"] += bool(outcome["successful_heads"])
    completed = sum(movement.values())
    tails = {width: 1 + sum(n for s, n in hist.items() if s >= observed[width])
             for width, hist in scores.items()} if completed == N_DRAWS else None
    return dict(started_utc=started, ended_utc=utc(), cpu_seconds=time.process_time() - start_cpu,
                complete=completed == N_DRAWS, draws_completed=completed, capped=halted,
                draw_attempt_histogram=draw_attempts, distinct_packets=len(digests), movement=movement,
                score_counts=scores, selections=selection, tails=tails, tail_denominator=N_DRAWS + 1)


def main():
    began, start_cpu = utc(), time.process_time()
    bodies, masks, by_panel, physical, atlas, intervals, pins = read_inputs()
    baseline = json.loads((OUT / "screen.json").read_bytes())
    assert pins == baseline["input_sha256"]
    slots, _ = native(physical, by_panel, atlas, intervals, masks)
    runs = make_runs(bodies, masks)
    assert from_runs(runs) == slots
    observed = {width: baseline["arms"][str(width)]["eye"]["score"] for width in WIDTHS}
    protocol = NOTE.read_bytes().split(b"### Follow-up 2 ")[1].split(b"\n## Results\n")[0]
    files = ("euler_support.py", "nulls.py", "scan.py", "inputs.py", "replay.py", "screen.py")
    common = dict(inputs=pins, protocol_sha256=digest(protocol), started_utc=began,
                  code={name: digest((HERE / name).read_bytes()) for name in files})
    exact_result = exact(runs, observed)
    write(OUT / "euler_support.json", dict(**common, completed_utc=utc(), exact=exact_result))
    print({k: exact_result.get(k) for k in ("complete", "train_variants", "held_variants", "packet_count",
                                            "score_counts", "exposure_counts")}, flush=True)
    permuted = histogram_null(runs, observed)
    write(OUT / "histogram_null.json", dict(**common, total_cpu_seconds=time.process_time() - start_cpu,
                                            histogram=permuted))
    print({k: permuted[k] for k in ("complete", "draws_completed", "score_counts", "selections", "tails")})


if __name__ == "__main__":
    main()
