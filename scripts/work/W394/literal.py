"""Run the preregistered W394 literal menu and produce replayable receipts."""

from collections import Counter
from dataclasses import replace
from hashlib import sha256
from itertools import accumulate
import random
from time import perf_counter, process_time

import w394_model as model
from w394_replay import emit, verify
from work.W383.physical_replay import replace_values, synthetic_wire
from corpus import triangles

PLANTS = {
    "EN": ("WHEN THE RIVER ROSE, THE WATCHMAN OPENED THE OLD GATE. TWO SISTERS "
           "CARRIED A LANTERN THROUGH THE QUIET ORCHARD AND FOUND THEIR WAY HOME."),
    "FI": ("KUN JOKI NOUSI, VARTIJA AVASI VANHAN PORTIN. KAKSI SISARTA KANTOI "
           "LYHTYÄ HILJAISEN TARHAN KAUTTA JA LÖYSI TIENSÄ KOTIIN."),
}
FIRST_PAIR_LENGTHS = (17, 18, 19, 20, 17)
PULSE_PAIR = 2
SEEDS = {"spelling": 394120501, "labels": 394120502}
DRAWS = 99
PROPOSALS = 10000


def source_groups(text, lengths):
    ends = (0, *accumulate(lengths))
    return [text[a:b] for a, b in zip(ends, ends[1:])]


def fixture_wires(text):
    rest = len(text) + 2 - sum(FIRST_PAIR_LENGTHS)
    return synthetic_wire(FIRST_PAIR_LENGTHS + (rest,))


def expected_deltas(law, condition, n):
    hits = [int(law.order[pair % 4] == 1) if condition == "suffix" else int(pair == PULSE_PAIR)
            for pair in range(n)]
    return list(accumulate(hits)) if law.carry else hits


def plant_checks():
    checks = []
    alt = model.MATERIALS[:1] + (replace(model.MATERIALS[1], suffix=2),) + model.MATERIALS[2:]
    cases = (("base", model.MATERIALS, None), ("suffix", alt, None),
             ("boundary", model.MATERIALS, PULSE_PAIR))
    for law in model.LAWS + model.NAME_CONTROLS:
        for language, text in {**PLANTS, "all-ranks": model.ALPHABET * 2}.items():
            template = fixture_wires(text)
            base_values = emit(template, text, law)
            for condition, materials, pulse in cases:
                wire = replace_values(template, emit(template, text, law, materials, pulse))
                groups = model.pair_values(triangles(wire.rows))
                restored = model.invert(groups, law, materials, pulse_pair=pulse)
                decoded = model.text_of(restored)
                if decoded != text or verify(wire, decoded, law, materials, pulse_pair=pulse)[0] != len(text) + 2:
                    raise AssertionError((law.name, language, condition, "fixture replay"))
                ranks = model.invert(groups, law)
                deltas = expected_deltas(law, condition, len(groups)) if condition != "base" else [0] * len(groups)
                if [set((x - y) % 83 for x, y in zip(pair, truth))
                        for pair, truth in zip(ranks, restored)] != [{delta} for delta in deltas]:
                    raise AssertionError((law.name, language, condition, "phase locality"))
                values = [slot.cell.value for slot in wire.slots]
                changed = sum(a != b for a, b in zip(base_values, values))
                expected_changes = sum(len(pair) for delta, pair in zip(deltas, restored) if delta)
                if changed != expected_changes or values[:2] != [105, 66]:
                    raise AssertionError((law.name, language, condition, "external frame or coverage"))
                checks.append({"law": law.name, "source": language, "condition": condition,
                               "pair_lengths": list(map(len, groups)), "deltas": deltas,
                               "changed_payload": changed, "pupils_replayed": 3 * len(values)})
    return checks


def controls(kind):
    rng = random.Random(SEEDS[kind])
    literal = model.chart_signature(model.MATERIALS) if kind == "spelling" else model.IDENTITY
    seen = {literal}
    for _ in range(PROPOSALS):
        if kind == "spelling":
            spellings = tuple("".join(rng.sample(m.name, len(m.name))) for m in model.MATERIALS)
            materials = model.with_spellings(spellings)
            labels = model.IDENTITY
            effective = model.chart_signature(materials)
        else:
            labels = list(model.IDENTITY)
            shuffled = iter(rng.sample([i for i in model.IDENTITY if i != 66], 82))
            labels = tuple(66 if i == 66 else next(shuffled) for i in labels)
            effective = labels
            materials = model.MATERIALS
        if effective in seen:
            continue
        seen.add(effective)
        yield materials, labels
        if len(seen) == DRAWS + 1:
            return
    raise RuntimeError(f"{kind} shuffle proposal cap")


def evaluate(pairs, wires, tables, laws, materials=model.MATERIALS, labels=model.IDENTITY):
    offers, scores = {}, {}
    pupils = 0
    for law in laws:
        texts = {panel: model.text_of(model.invert(pairs[panel], law, materials, labels))
                 for panel in model.PANELS}
        for panel, text in texts.items():
            pupils += verify(wires[panel], text, law, materials, labels)[1]
        scores[law.name] = model.score(texts, tables)
        offers[law.name] = texts
    return offers, scores, pupils


def one_control_family(kind, pairs, wires, tables):
    rows, offers = [], []
    pupils = 0
    best = None
    for draw, (materials, labels) in enumerate(controls(kind), 1):
        texts, scores, checked = evaluate(pairs, wires, tables, model.LAWS, materials, labels)
        selection = model.winner(scores)
        row = {"draw": draw, "scores": scores, "winner": selection}
        row["parameter"] = [m.name for m in materials] if kind == "spelling" else labels
        pupils += checked
        rows.append(row)
        offers.append(texts)
        if best is None or selection["score"] > best["winner"]["score"]:
            best = {**row, "plaintext": texts[selection["law"]]}
    return rows, offers, best, pupils


def main():
    start_utc, wall, cpu = model.utc(), perf_counter(), process_time()
    primary_rule = model.NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    primary_rule = primary_rule.split("## What was run\n", 1)[0].split("\n### Follow-up", 1)[0]
    inputs = [model.ROOT / path for path in (
        "scripts/corpus.py", "scripts/work/W060/solver.py", "scripts/work/W060/gate.py",
        "scripts/work/W383/physical_replay.py", "notes/LORE_CLUES.md", "notes/gather/GATHER_2213.md",
    )]
    inputs.extend(model.HERE / name for name in ("w394_model.py", "w394_replay.py", "literal.py"))
    inputs.extend(model.EDITIONS.values())
    receipt = {"utc_start": start_utc, "inputs": [model.pin(path) for path in inputs],
               "primary_rule_sha256": sha256(primary_rule.encode()).hexdigest(),
               "seeds": SEEDS, "control_draws": DRAWS, "shuffle_proposal_cap": PROPOSALS,
               "alphabet": model.ALPHABET, "material_chart_heads": [
                   "".join(dict.fromkeys(m.name)) for m in model.MATERIALS],
               "plants": plant_checks()}
    tables, counts = model.diagnostic_tables()
    pairs, wires = model.read_eye()
    receipt["inputs"].extend(model.pin(path) for path in (model.JSON_PATH, model.CSV_PATH))
    receipt["training_characters"] = counts
    receipt["geometry"] = {
        panel: {"row_lengths": list(map(len, wires[panel].rows)),
                "pair_lengths_including_frame": list(map(len, pairs[panel])),
                "frames": pairs[panel][0][:2],
                "body_length": sum(map(len, pairs[panel])) - 2,
                "body_adjacent_equalities": sum(a.cell.value == b.cell.value
                                               for a, b in zip(wires[panel].slots[2:], wires[panel].slots[3:])),
                "no_double_with_indicator": all(a.cell.value != b.cell.value
                                                for a, b in zip(wires[panel].slots[1:], wires[panel].slots[2:]))}
        for panel in model.PANELS
    }
    laws = model.LAWS + model.NAME_CONTROLS
    offers, scores, checked = evaluate(pairs, wires, tables, laws)
    prescribed = model.winner({law.name: scores[law.name] for law in model.LAWS})
    receipt["real_scores"] = scores
    receipt["literal_winner"] = prescribed
    receipt["within_body_trigrams"] = sum(n - 2 for n in model.LENGTHS)
    receipt["controls"] = {}
    receipt["label_chart_cardinality"] = len(model.IDENTITY)
    full = {"real": offers}
    review = {"real": offers, "control_winners": {}}
    for kind in SEEDS:
        draws, control_offers, top, pupils = one_control_family(kind, pairs, wires, tables)
        full[kind] = control_offers
        review["control_winners"][kind] = top
        exceed = sum(row["winner"]["score"] >= prescribed["score"] for row in draws)
        receipt["controls"][kind] = {"draws": draws, "at_least_real": exceed,
                                     "inclusive_rank": (exceed + 1) / (DRAWS + 1),
                                     "maximum": {k: top[k] for k in ("draw", "winner")}}
        checked += pupils
    receipt["panels_replayed"] = len(model.PANELS) * (len(laws) + len(SEEDS) * DRAWS * len(model.LAWS))
    receipt["pupils_replayed"] = checked
    receipt["ordinary_characters"] = {
        name: sum(c in model.ALPHABET[:30] for text in texts.values() for c in text)
        for name, texts in offers.items()
    }
    receipt["output_families"] = {kind: len({
        tuple(texts.values()) for draw in full[kind] for texts in draw.values()}) for kind in SEEDS}
    model.write_json(model.BULK / "literal_outputs.json", full)
    model.write_json(model.RESULTS / "review_outputs.json", review)
    receipt["outputs"] = [model.pin(path) for path in (
        model.BULK / "literal_outputs.json", model.RESULTS / "review_outputs.json")]
    receipt["wall_seconds"] = perf_counter() - wall
    receipt["cpu_seconds"] = process_time() - cpu
    receipt["utc_end"] = model.utc()
    model.write_json(model.RESULTS / "literal.json", receipt)
    print(receipt["utc_end"], receipt["wall_seconds"], scores, prescribed)
    print({kind: receipt["controls"][kind]["inclusive_rank"] for kind in SEEDS})
    print("verified", receipt["panels_replayed"], checked, "plants", len(receipt["plants"]))


if __name__ == "__main__":
    main()
