"""Known-source inverse charts with unrestricted stationary aliases."""

import json
from collections import Counter
from itertools import permutations
import random
from time import perf_counter

from framing import PANELS, ROOT, load
from inscription import menu, source
from no_double import has_double
from primary import fill


OUT = ROOT / "results/work/W373/homophones.json"
BULK = ROOT / "generated/work_W373/homophone_plants.json"
NULL_SEED = 20261203377
PLANT_SEED = 20261203378
DRAWS = 999
MINIMUM = 5


def fit(lines, tape):
    first, second = lines
    plain = first + second
    split = len(first)
    assert len(plain) == len(tape)
    first_labels = set(tape[:split])
    forecast_positions = tuple(index for index in range(split, len(tape)) if tape[index] in first_labels)
    seen, offsets = {}, {}
    for index, (glyph, letter) in enumerate(zip(tape, plain)):
        if glyph in seen and seen[glyph] != letter:
            return {}, (offsets[glyph], index), forecast_positions
        seen.setdefault(glyph, letter)
        offsets.setdefault(glyph, index)
    return seen, None, forecast_positions


def compatible(origin, target):
    return all(origin.get(glyph, letter) == letter for glyph, letter in target.items())


def score_window(lines, position, tape):
    chart, dead, local_forecasts = fit(lines, tape)
    return {"position": position, "tape": tape, "chart": chart, "conflict": dead,
            "train_ok": dead is None or dead[1] >= len(lines[0]), "forecast_positions": local_forecasts,
            "distinct_forecast_glyphs": len({tape[index] for index in local_forecasts})}


def score_edge(origin, target, target_split):
    cross = tuple(i for i in range(target_split, len(target["tape"]))
                  if target["tape"][i] in origin["tape"])
    ceiling = min(len(origin["forecast_positions"]), len(target["forecast_positions"]), len(cross))
    joint = origin["conflict"] is None and target["conflict"] is None and compatible(origin["chart"], target["chart"])
    return ceiling, joint, cross


def review(bodies, breaks, units, detailed=False):
    windows = {}
    for pair, lines in units.items():
        windows[pair] = [score_window(lines, p, bodies[p.panel][p.start:p.stop]) for p in menu(bodies, breaks, lines)]
    local = {pair: {"eligible": len(rows), "train_ok": sum(row["train_ok"] for row in rows),
                    "compatible": sum(row["conflict"] is None for row in rows),
                    "structural_five": sum(len(row["forecast_positions"]) >= MINIMUM for row in rows),
                    "qualified": sum(row["conflict"] is None and len(row["forecast_positions"]) >= MINIMUM for row in rows),
                    "structural_max": max(len(row["forecast_positions"]) for row in rows)}
             for pair, rows in windows.items()}
    edges = {kind: Counter(eligible=0, structural_five=0, joint=0, qualified=0, max_structural=0)
             for kind in ("same", "different")}
    joint_witnesses = []
    tagged = [(pair, row) for pair, rows in windows.items() for row in rows]
    for (a, origin), (b, target) in permutations(tagged, 2):
        if origin["position"].panel == target["position"].panel:
            continue
        ceiling, joint, cross = score_edge(origin, target, len(units[b][0]))
        counts = edges["same" if a == b else "different"]
        counts["eligible"] += 1
        counts["structural_five"] += ceiling >= MINIMUM
        counts["max_structural"] = max(counts["max_structural"], ceiling)
        counts["joint"] += joint
        counts["qualified"] += joint and ceiling >= MINIMUM
        if detailed and joint:
            joint_witnesses.append({"origin_pair": a, "target_pair": b, "origin": vars(origin["position"]),
                                    "target": vars(target["position"]), "cross_positions": cross,
                                    "cross_distinct_glyphs": len({target["tape"][i] for i in cross}),
                                    "qualified": ceiling >= MINIMUM})
    summary = {"local": local, "transfer": {kind: dict(stats) for kind, stats in edges.items()}}
    if detailed:
        details = {}
        for pair, rows in windows.items():
            plain = units[pair][0] + units[pair][1]
            details[pair] = []
            for row in rows:
                position = row["position"]
                conflict = row["conflict"]
                recorded = dict(row, position=vars(position))
                recorded["conflict_witness"] = None if conflict is None else [
                    {"body": position.start + i, "raw": position.start + i + 1,
                     "glyph": row["tape"][i], "source": plain[i]} for i in conflict]
                details[pair].append(recorded)
        summary.update(rows=details, joint_witnesses=joint_witnesses)
    return summary


def banks(palette, count, rng):
    glyphs = rng.sample(range(83), len(palette) * count)
    return {letter: tuple(glyphs[i * count:(i + 1) * count]) for i, letter in enumerate(palette)}


def encode_with_bank(lines, chart, rng):
    encoded = []
    for letter in lines[0] + lines[1]:
        choices = tuple(glyph for glyph in chart[letter] if not encoded or glyph != encoded[-1])
        encoded.append(rng.choice(choices))
    return tuple(encoded)


def place(bodies, p, tape, rng):
    body = list(bodies[p.panel])
    assert len(tape) == p.stop - p.start
    body[p.start:p.stop] = tape
    for slot, fixed in ((p.start - 1, p.start), (p.stop, p.stop - 1)):
        if 0 <= slot < len(body) and body[slot] == body[fixed]:
            forbidden = {body[n] for n in (slot - 1, slot + 1) if 0 <= n < len(body)}
            body[slot] = rng.choice([glyph for glyph in range(83) if glyph not in forbidden])
    assert not has_double(body)
    bodies[p.panel] = tuple(body)


def plants(bodies, cuts, units, wrong):
    rng = random.Random(PLANT_SEED)
    alphabet = sorted({letter for lines in units.values() for line in lines for letter in line})
    receipts, packets = [], []
    for capacity in (2, 4):
        for trial in range(24):
            target_pair = "A" if trial % 2 == 0 else "B"
            source = rng.choice([p for p in menu(bodies, cuts, units["A"]) if p.arm == "native"])
            target = rng.choice([p for p in menu(bodies, cuts, units[target_pair])
                                 if p.arm == "cell24" and p.panel != source.panel])
            shared, independent = (banks(alphabet, capacity, rng) for _ in range(2))
            base = {panel: tuple(fill(len(bodies[panel]), rng)) for panel in PANELS}
            origin_tape = encode_with_bank(units["A"], shared, rng)
            place(base, source, origin_tape, rng)
            origin = score_window(units["A"], source, origin_tape)
            record = {"aliases": capacity, "trial": trial, "target_pair": target_pair,
                      "origin": vars(source), "target": vars(target), "arms": {}}
            packet = {"banks": {"shared": shared, "independent": independent}, "arms": {}}
            for arm, text, chart in (("shared", units[target_pair], shared),
                                     ("independent", units[target_pair], independent),
                                     ("wrong", wrong[target_pair], shared)):
                target_tape = encode_with_bank(text, chart, rng)
                setting = dict(base)
                place(setting, target, target_tape, rng)
                scored = score_window(units[target_pair], target, target_tape)
                ceiling, joint, cross = score_edge(origin, scored, len(units[target_pair][0]))
                assert origin["conflict"] is None and (arm != "shared" or joint)
                record["arms"][arm] = {"origin_forecasts": len(origin["forecast_positions"]),
                                       "target_forecasts": len(scored["forecast_positions"]),
                                       "cross_forecasts": len(cross), "joint": joint,
                                       "qualified": ceiling >= MINIMUM and joint}
                packet["arms"][arm] = setting
            receipts.append(record)
            packets.append(packet)
    return receipts, packets


def endpoints(receipt):
    return [receipt["local"][pair][key] for pair in "AB" for key in ("compatible", "qualified")] + [
        receipt["transfer"][kind][key] for kind in ("same", "different") for key in ("joint", "qualified")]


def run():
    start = perf_counter()
    _, units, _ = source()
    units = units["letter"]
    wrong = {pair: (units[pair][0], units[other][1]) for pair, other in ("AB", "BA")}
    tables, cuts = load()
    bodies = {panel: tuple(cell.value for cell in cells[1:]) for panel, cells in tables.items()}
    trials, packets = plants(bodies, cuts, units, wrong)
    BULK.write_text(json.dumps(packets, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    actual = review(bodies, cuts, units, True)
    alternate = review(bodies, cuts, wrong, True)
    rng = random.Random(NULL_SEED)
    draws = []
    for _ in range(DRAWS):
        shuffled = {}
        for pair, lines in units.items():
            changed = list(map(list, lines))
            for line in changed:
                rng.shuffle(line)
            shuffled[pair] = tuple(map(tuple, changed))
        draws.append(endpoints(review(bodies, cuts, shuffled)))
    transfers = sum(bool(arm[5] or arm[7]) for arm in draws)
    has_transfer = bool(actual["transfer"]["same"]["qualified"] or actual["transfer"]["different"]["qualified"])
    null = {"seed": NULL_SEED, "n": DRAWS, "draw_counts": draws, "any_transfer": transfers,
            "tail": [1 + (transfers if has_transfer else DRAWS), DRAWS + 1]}
    report = {"observed": actual, "wrong": alternate, "plants": trials, "plant_seed": PLANT_SEED,
              "null": null, "runtime_seconds": perf_counter() - start}
    OUT.write_text(json.dumps(report, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"local": actual["local"], "transfer": actual["transfer"], "wrong": endpoints(alternate),
                      "null_transfers": transfers, "runtime_seconds": report["runtime_seconds"]}))


if __name__ == "__main__":
    run()
