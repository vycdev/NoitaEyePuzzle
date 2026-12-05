"""Run and audit the frozen 24-setting W366 screen."""

import argparse
import hashlib
import json
from collections import Counter
from random import Random
from time import perf_counter

import formulas as f
import replay

PLANT_SEED = 3662266100
NULL_SEED = 3662266200
NULL_COUNT = 399


def plant(lengths, plan, index):
    rng = Random(PLANT_SEED + index)
    alphabet = sorted({word for formula in f.TOKENS[plan.mode] for word in formula})
    normal = dict(zip(alphabet, rng.sample([g for g in range(83) if g != 66], len(alphabet))))
    fresh = rng.sample([g for g in range(83) if g != 66 and g not in normal.values()], 2)
    changed = normal.copy()
    targets = ("B", "H") if not plan.mode else ("BI", "SHMAKH")
    mask = (1, 2, 3)[index % 3]
    for i, (word, glyph) in enumerate(zip(targets, fresh)):
        if mask & (1 << i):
            changed[word] = glyph
    positive = [[66] + [None] * (length - 1) for length in lengths]
    adverse = [[66] + [None] * (length - 1) for length in lengths]
    for i, span in enumerate(plan.spans):
        words = f.TOKENS[plan.mode][span.formula]
        end = span.start + len(words)
        positive[span.panel][span.start:end] = [normal[word] for word in words]
        binding = normal if i < 3 else changed
        adverse[span.panel][span.start:end] = [binding[word] for word in words]
    for good, bad in zip(positive, adverse):
        for t in range(1, len(good)):
            if good[t] is None:
                forbidden = {good[t - 1], bad[t - 1]}
                if t + 1 < len(good):
                    forbidden.update((good[t + 1], bad[t + 1]))
                good[t] = bad[t] = rng.choice([g for g in range(83) if g not in forbidden])
    return tuple(map(tuple, positive)), tuple(map(tuple, adverse)), normal, changed


def shuffle_suffix(bodies, replicate):
    rng = Random(NULL_SEED + replicate)
    panels, attempts = [], []
    for body in bodies:
        for count in range(1, 4097):
            suffix = list(body[1:])
            rng.shuffle(suffix)
            drawn = (body[0],) + tuple(suffix)
            if f.no_doubles(drawn):
                panels.append(drawn)
                attempts.append(count)
                break
        else:
            raise RuntimeError(f"Shuffle cap at replicate {replicate}, body {len(panels)}")
    return tuple(panels), tuple(attempts)


def is_call(row, plan):
    return row["exact"] and row["anchor_correct"] >= (8, 4)[plan.mode]


def menu(bodies, plans, check_bodies=None):
    independent = bodies if check_bodies is None else check_bodies
    rows = []
    for index, plan in enumerate(plans):
        primary, checked = f.evaluate(bodies, plan), replay.evaluate(independent, plan)
        assert primary == checked, (index, primary, checked)
        rows.append(primary)
    return rows


def counts(rows, plans):
    return {
        "legal_training": [i for i, row in enumerate(rows) if row["chart"] is not None],
        "exact": [i for i, row in enumerate(rows) if row["exact"]],
        "called": [i for i, (row, plan) in enumerate(zip(rows, plans)) if is_call(row, plan)],
    }


def direct_eye_receipts(eyes, plans, coordinates, eye):
    for setting, plan, row in zip(range(len(plans)), plans, eye):
        spans = []
        for span in plan.spans:
            tokens, values = f.cells(eyes, plan, span)
            raw_indices = range(span.start + 1, span.start + len(tokens) + 1)
            spans.append({"panel": f.NAMES[span.panel], "formula": "ABC"[span.formula],
                          "body_start": span.start, "glyphs": values,
                          "coordinates": [coordinates[span.panel][i] for i in raw_indices]})
        yield {"id": setting, "frame": f.FRAMES[plan.frame], "mode": f.MODES[plan.mode],
               "order": "".join("ABC"[i] for i in plan.order), "spans": spans, **row}


def main(started_utc):
    started = perf_counter()
    fixed = f.NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n\n", 1)[1]
    fixed = fixed.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    raw_csv = f.load_csv()
    raw_json, coordinates = replay.load_physical()
    assert raw_csv == raw_json
    eyes, check_eyes = f.body_values(raw_csv), replay.body_values(raw_json)
    assert eyes == check_eyes
    plans = tuple(f.plans(raw_csv))
    assert len(plans) == 24 and plans == tuple(replay.plans(raw_json))
    lengths = tuple(map(len, eyes))
    positives, controls = [], []
    for index, plan in enumerate(plans):
        positive, adverse, normal, changed = plant(lengths, plan, index)
        planted_rows, adverse_rows = menu(positive, plans), menu(adverse, plans)
        p_row, a_row = planted_rows[index], adverse_rows[index]
        assert p_row["chart"] == a_row["chart"] == normal
        assert all(conflict is None for conflict in a_row["local"])
        assert changed != normal
        assert all(a_row["forecasts"][i][:5] == record[:5]
                   for i, record in enumerate(p_row["forecasts"]))
        positives.append({"menu": counts(planted_rows, plans), "target": index,
                          "anchor_count": p_row["anchor_correct"]})
        controls.append({"menu": counts(adverse_rows, plans), "target": index,
                         "anchor_count": a_row["anchor_correct"]})
    eye = menu(eyes, plans, check_eyes)
    eye_counts = counts(eye, plans)
    nulls, num_draws = [], Counter()
    for replication in range(NULL_COUNT):
        shuffled, attempts = shuffle_suffix(eyes, replication)
        replay.verify_shuffle(check_eyes, shuffled)
        nulls.append(counts(menu(shuffled, plans), plans))
        num_draws.update(attempts)
    stat = int(bool(eye_counts["called"]))
    tail = 1 + sum(int(bool(record["called"])) >= stat for record in nulls)
    receipt = {"started_utc": started_utc, "protocol_sha256": hashlib.sha256(fixed.encode()).hexdigest(),
               "script_hashes": {name: hashlib.sha256((f.ROOT / "scripts/work/W366" / name)
                                                       .read_bytes()).hexdigest()
                                 for name in ("formulas.py", "replay.py", "run.py")},
               "python": __import__("platform").python_version(),
               "lengths": dict(zip(f.NAMES, lengths)), "raw_cell_count": sum(map(len, raw_csv)),
               "plant_seed_base": PLANT_SEED, "null_seed_base": NULL_SEED,
               "positive": positives, "adverse": controls, "eye_counts": eye_counts,
               "eye": list(direct_eye_receipts(eyes, plans, coordinates, eye)),
               "suffix_null": nulls, "shuffle_attempt_histogram": dict(num_draws),
               "inclusive_tail": [tail, 1 + NULL_COUNT], "elapsed_seconds": perf_counter() - started}
    (f.RESULTS / "main.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n")
    print(json.dumps({key: receipt[key] for key in ("lengths", "eye_counts", "inclusive_tail",
                                                  "elapsed_seconds")}))
    print("Planted setting calls:",
          sum(row["target"] in row["menu"]["called"] for row in positives),
          sum(row["target"] in row["menu"]["called"] for row in controls))
    print("Null menus with training, exact, called:",
          [sum(bool(row[key]) for row in nulls) for key in ("legal_training", "exact", "called")])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--started-utc", required=True)
    main(cli.parse_args().started_utc)
