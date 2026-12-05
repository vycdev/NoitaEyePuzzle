"""Run the frozen W379 literal screen, with paired phrase shuffles."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
from random import Random
from time import perf_counter, process_time

from core import (ARMS, CSV, INVOCATION, JSON, LENGTHS, NOTE, OUT, PANELS, QUOTE, eye_records,
                  fit, load, menu, score, site, summary)


def plant(seed, kind, invocation, quote, token_pool=()):
    rng = Random(seed)
    p, q = rng.sample(range(len(LENGTHS)), 2)
    a, b = rng.randrange(2), rng.randrange(2)
    pool = sorted(set(invocation + quote).union(token_pool))
    chart = dict(zip(pool, rng.sample(range(83), len(pool))))
    filler = tuple(sorted(set(range(83)) - set(chart.values())))
    arm = "juxtaposition" if kind == "juxtaposition" else "interposition"
    split = 2 if kind == "displaced" else 3
    blank = tuple((0,)*length for length in LENGTHS)
    plain = site(blank, p, a, invocation, "", "plain", split)
    companion = site(blank, q, b, invocation, quote, arm, split)
    equations = {(cell.panel, cell.index): chart[cell.letter]
                 for cell in plain.tape() + companion.tape()}
    if kind == "corrupt":
        training = invocation[:split] + quote
        named = next(cell for cell in companion.right if cell.letter in training)
        equations[q, named.index] = filler[0]
    bodies = []
    for index, length in enumerate(LENGTHS):
        body = []
        for j in range(length):
            if (index, j) in equations:
                symbol = equations[index, j]
            else:
                excluded = (body[-1] if body else None, equations.get((index, j + 1)))
                symbol = rng.choice([glyph for glyph in filler if glyph not in excluded])
            body.append(symbol)
        bodies.append(tuple(body))
    return tuple(bodies), (arm, p, a, q, b), chart, split


def plant_controls(invocation, quote, seed_base, token_pool=()):
    starts = ((0, 1),)*len(LENGTHS)
    receipt = {}
    for kind_index, kind in enumerate(("interposition", "juxtaposition", "displaced", "corrupt")):
        records = []
        for rep in range(16):
            seed = seed_base + 100*kind_index + rep
            bodies, trial, chart, split = plant(seed, kind, invocation, quote, token_pool)
            _, outcomes = menu(bodies, bodies, starts, starts, invocation, quote)
            selected = outcomes[trial]
            assert selected.qualifies == (kind in ARMS)
            if kind in ARMS:
                other, = set(ARMS) - {kind}
                assert not outcomes[(other,) + trial[1:]].exact
            if kind == "displaced":
                _, displaced = menu(bodies, bodies, starts, starts, invocation, quote, split=split)
                # The displaced candidate must re-encrypt even if its changed split reduces anchors.
                assert displaced[trial].exact
            if kind == "corrupt":
                assert selected.training_clash is None and selected.full_clash is not None
                assert sum(f.training.glyph != f.target.glyph for f in selected.forecasts) == 1
            arm, p, a, q, b = trial
            for span in (site(bodies, p, a, invocation, "", "plain", split),
                         site(bodies, q, b, invocation, quote, arm, split)):
                errors = [cell for cell in span.tape() if chart[cell.letter] != cell.glyph]
                assert len(errors) == (kind == "corrupt" and span.right[0].panel == q)
                if not errors:
                    assert fit(span.tape())[0] is None
            records.append({
                "seed": seed, "planted": [arm, PANELS[p], a, PANELS[q], b],
                "selected_exact": selected.exact, "selected_named": selected.named,
                "selected_forecasts": len(selected.forecasts),
                "all_qualified": score(outcomes),
            })
        receipt[kind] = records
    return receipt


def shuffled(invocation, quote, seed):
    rng = Random(seed)
    head, second = list(invocation), list(quote)
    rng.shuffle(head)
    rng.shuffle(second)
    assert Counter(head) == Counter(invocation) and Counter(second) == Counter(quote)
    return "".join(head), "".join(second)


def execute(started_utc):
    begin, cpu = perf_counter(), process_time()
    freeze_digest = hashlib.sha256(NOTE.read_bytes()).hexdigest()
    raw, coordinates, bodies, replay, starts, replay_starts = load()
    assert all(body[0] == 66 and all(a != b for a, b in zip(body, body[1:])) for body in bodies)
    controls = plant_controls(INVOCATION, QUOTE, 3792266100)
    local, outcomes = menu(bodies, replay, starts, replay_starts, INVOCATION, QUOTE)
    eye_score = score(outcomes)
    null_scores, null_training, null_exact = [], [], []
    for i in range(999):
        invocation, quote = shuffled(INVOCATION, QUOTE, 3792267000 + i)
        _, results = menu(bodies, replay, starts, replay_starts, invocation, quote)
        null_scores.append(score(results))
        null_training.append(sum(value.training_clash is None for value in results.values()))
        null_exact.append(sum(value.exact for value in results.values()))
    payload = {
        "started_utc": started_utc, "note_at_run_sha256": freeze_digest,
        "inputs": {str(path.relative_to(CSV.parents[2])): hashlib.sha256(path.read_bytes()).hexdigest()
                   for path in (CSV, JSON)},
        "formula": [INVOCATION, QUOTE], "raw_triangles": sum(map(len, raw)),
        "body_lengths": list(map(len, bodies)), "starts": dict(zip(PANELS, starts)),
        "first_later_row": dict(zip(PANELS, [next(
            i for i in range(2, len(panel) - 1) if panel[i].row_pair != panel[i + 1].row_pair
        ) for panel in raw])),
        "eye_summary": summary(local, outcomes), "eye_score": eye_score,
        "tail": [1 + sum(value >= eye_score for value in null_scores), 1000],
        "null_scores": null_scores, "null_training": null_training, "null_exact": null_exact,
        "controls": controls, "eye": eye_records(local, outcomes, coordinates),
        "wall_seconds": perf_counter() - begin, "cpu_seconds": process_time() - cpu,
    }
    (OUT / "primary.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n",
                                    encoding="utf-8")
    print(payload["eye_summary"], flush=True)
    print("Null score distribution", dict(sorted(Counter(null_scores).items())), flush=True)
    print("Null training/nonforecast exact distributions",
          dict(sorted(Counter(null_training).items())), dict(sorted(Counter(null_exact).items())),
          flush=True)
    print("Control sums", {key: sum(case["all_qualified"] for case in cases)
                           for key, cases in controls.items()}, flush=True)
    print("Starts, next seams", payload["starts"], payload["first_later_row"], flush=True)
    print("Wall seconds", payload["wall_seconds"], flush=True)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--started-utc", required=True)
    execute(parser.parse_args().started_utc)
