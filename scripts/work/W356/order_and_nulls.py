"""Check emitted-slot shifts and the common-refinement control packets."""

import json
import random
import time
from collections import Counter
from dataclasses import replace
from itertools import chain, groupby
from pathlib import Path

import replay
from trial import (
    ALPHABET, GENERATED, MENU, NULL_COUNT, PLANT_CHART, PREFIX, RANK, RESULTS, Panel,
    decode_plan, no_doubles, packet_control, pin, pupil_sites, read_eyes, render_pupils,
    run_menu, synthetic_panel, write_json,
)

LOCAL_SEED = 202612033562
PRIMARY = tuple(setting for setting in MENU if setting.mode == "primary")
EMIT = tuple(replace(setting, mode="emit_clock") for setting in PRIMARY)
INSPECT = ("locks_then_depth/body/primary", "depth_then_locks/row_pair/emit_clock")


def blocks(panel, reset):
    """Return payload block bounds and the starting clock of each block."""
    pairs = panel.pairs[2:]
    lengths = [len(pairs)] if reset == "body" else [
        len(list(group)) for _, group in groupby(pairs)
    ]
    offset = 0
    for length in lengths:
        for start in range(0, length, 9):
            yield offset + start, offset + min(start + 9, length), start
        offset += length


def emit_decode(panel, setting, chart_rank):
    route = decode_plan(replace(setting, mode="zero"), panel.pairs[2:])
    plain = [None] * (len(panel.raw) - 2)
    for start, end, clock in blocks(panel, setting.reset):
        for emit_index in range(start, end):
            destination, zero = route[emit_index]
            assert 0 == zero and start <= destination < end
            glyph = panel.raw[2 + emit_index]
            delay = RANK[setting.add_key[(clock + emit_index - start) % len(setting.add_key)]]
            plain[destination] = ALPHABET[(chart_rank[glyph] - delay) % 83]
    return "".join(plain)


def emit_encode(plain, setting, chart, raw_widths, raw_frame):
    """Build the sorted tape in buckets, then apply the clock to the sorted tape."""
    payload_widths = []
    prefix_size = 2
    for width in raw_widths:
        used = min(prefix_size, width)
        payload_widths.append(width - used)
        prefix_size -= used
    assert prefix_size == 0 and sum(payload_widths) == len(plain)
    if setting.reset == "body":
        payload_widths = [len(plain)]
    glyphs = [raw_frame, 66]
    cursor = 0
    for length in payload_widths:
        sorted_segment = []
        for start in range(0, length, 9):
            buckets = [[] for _ in range(83)]
            for clock in range(start, min(start + 9, length)):
                rank = replay.LETTER_RANK[setting.sort_key[clock % len(setting.sort_key)]]
                buckets[rank].append(replay.LETTER_RANK[plain[cursor + clock]])
            sorted_segment.extend(chain.from_iterable(buckets))
        for clock, rank in enumerate(sorted_segment):
            shift = replay.LETTER_RANK[setting.add_key[clock % len(setting.add_key)]]
            glyphs.append(chart[(rank + shift) % 83])
        cursor += length
    return tuple(glyphs)


def run_emit(panels, chart):
    answers = []
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    for setting in EMIT:
        texts = {}
        for panel in panels:
            plain = emit_decode(panel, setting, chart_rank)
            raw = emit_encode(plain, setting, chart, panel.raw_widths, panel.raw[0])
            assert raw == panel.raw
            assert render_pupils(raw, list(map(len, panel.rows)), pupil_sites(panel.rows)) == panel.rows
            texts[panel.name] = plain
        answers.append({"setting": setting.label, "plaintexts": texts})
    return answers


def plant_controls():
    paragraphs = (
        ("English", "AFTER DINNER, THE FERRYMAN TIED THE BOAT TO THE OLD POST. "
         "HE LEFT A LANTERN ON THE PIER AND TOOK THE PATH THROUGH THE WOODS TO THE FARM. "
         "THE CHILDREN HAD ALREADY GONE INSIDE, AND A DOG WAS ASLEEP BY THE GATE. "),
        ("Finnish", "ILLALLISEN JÄLKEEN LAUTTURI SITOI VENEEN VANHAAN PAALUUN. "
         "HÄN JÄTTI LYHDYN LAITURILLE JA KULKI METSÄPOLKUA MAATILALLE. "
         "LAPSET OLIVAT JO MENNEET SISÄÄN, JA KOIRA NUKKUI PORTIN VIERESSÄ. "),
    )
    checks = Counter()
    chart_rank = {glyph: rank for rank, glyph in enumerate(PLANT_CHART)}
    for language, paragraph in paragraphs:
        source = paragraph * 3
        for remainder in range(9):
            total = len(source) + (remainder - len(source)) % 9
            plain = source + ALPHABET[:total - len(source)]
            for setting in EMIT:
                # The leading row pair contains the frame and 66 only.
                widths = (2, *range(1, 10), len(plain) - 45)
                assert widths[-1] >= 342 and len(plain) % 9 == remainder
                raw = emit_encode(plain, setting, PLANT_CHART, widths, 124)
                plant = synthetic_panel(language, raw, widths)
                assert emit_decode(plant, setting, chart_rank) == plain
                checks["exact_plants"] += 1
                checks["plant_payload_cells"] += len(plain)
    return dict(checks)


def refinement(panel):
    partitions = {reset: tuple(blocks(panel, reset)) for reset in ("body", "row_pair")}
    boundaries = {PREFIX - 1}
    for partition in partitions.values():
        boundaries.update(start for start, _, _ in partition)
        boundaries.update(end for _, end, _ in partition)
    cuts = sorted(boundaries)
    groups = tuple((start, end) for start, end in zip(cuts, cuts[1:]) if start >= PREFIX - 1)
    assert groups[0][0] == PREFIX - 1 and groups[-1][1] == len(panel.raw) - 2
    return partitions, groups


def local_control(panels, seed):
    rng = random.Random(seed)
    shuffled, attempts = [], {}
    for panel in panels:
        partitions, groups = refinement(panel)
        for attempt in range(1, 10001):
            raw = list(panel.raw)
            for start, end in groups:
                block = raw[start + 2:end + 2]
                rng.shuffle(block)
                raw[start + 2:end + 2] = block
            if no_doubles(raw[1:]):
                attempts[panel.name] = attempt
                break
        else:
            return None, {"partial_attempts": attempts, "capped_panel": panel.name}
        assert tuple(raw[:PREFIX + 1]) == panel.raw[:PREFIX + 1]
        assert Counter(raw) == Counter(panel.raw)
        for partition in partitions.values():
            for start, end, _ in partition:
                assert Counter(raw[start + 2:end + 2]) == Counter(panel.raw[start + 2:end + 2])
        rows = render_pupils(raw, list(map(len, panel.rows)), pupil_sites(panel.rows))
        shuffled.append(Panel(panel.name, tuple(raw), panel.pairs, rows))
    return shuffled, attempts


def original_draws(panels):
    receipt = json.loads((RESULTS / "trial.json").read_text(encoding="utf-8"))
    for row in receipt["nulls"]:
        shuffled, attempts = packet_control(panels, row["seed"])
        assert attempts == row["attempts"] and row["complete"] == (shuffled is not None)
        yield row["draw"], row["seed"], shuffled, attempts


def local_draws(panels):
    generator = random.Random(LOCAL_SEED)
    for draw in range(1, NULL_COUNT + 1):
        seed = generator.getrandbits(64)
        shuffled, attempts = local_control(panels, seed)
        yield draw, seed, shuffled, attempts


def count_changes(panels, changed, baseline, outputs):
    settings = {setting.label: setting for setting in (*MENU, *EMIT)}
    global_total = sum(
        sum(a != b for a, b in zip(original.raw[2:], sample.raw[2:]))
        for original, sample in zip(panels, changed)
    )
    mask_checks = nominal_prefix_changes = 0
    for old, new in zip(baseline, outputs):
        assert old["setting"] == new["setting"]
        setting = settings[old["setting"]]
        if setting.mode == "emit_clock":
            setting = replace(setting, mode="zero")
        for before, after in zip(panels, changed):
            route = replay.slots(setting, before.raw_widths)
            affected = {route[i][0] for i, (a, b) in enumerate(zip(before.raw[2:], after.raw[2:])) if a != b}
            actual = {i for i, (a, b) in enumerate(zip(old["plaintexts"][before.name],
                                                    new["plaintexts"][before.name])) if a != b}
            assert actual == affected
            nominal_prefix_changes += sum(i < PREFIX - 1 for i in actual)
            mask_checks += 1
    return {"changed_payload": global_total, "mask_checks": mask_checks,
            "changed_cells_inside_nominal_plain_prefix": nominal_prefix_changes}


def main():
    start = time.perf_counter()
    plants = plant_controls()
    panels, chart = read_eyes()
    main_eye = run_menu(panels, chart, MENU)
    emit_eye = run_emit(panels, chart)
    primary = json.loads((GENERATED / "primary_outputs.json").read_text(encoding="utf-8"))
    assert main_eye == primary["eye"]
    prior_nulls = {row["draw"]: row["menu"] for row in primary["nulls"]}
    selected_inspection = {}
    arm_receipts = {}
    for name, draws in (("original", original_draws), ("block_preserving", local_draws)):
        receipts, inspection = [], []
        for draw, seed, shuffled, attempts in draws(panels):
            record = {"draw": draw, "seed": seed, "attempts": attempts, "complete": shuffled is not None}
            if shuffled is not None:
                same_order = run_menu(shuffled, chart, MENU)
                emit_order = run_emit(shuffled, chart)
                if name == "original":
                    assert same_order == prior_nulls[draw]
                settings = same_order + emit_order
                record.update(count_changes(panels, shuffled, main_eye + emit_eye, settings))
                assert record["changed_payload"] > 0
                if draw in (1, 39):
                    inspection.append({"draw": draw, "settings": [row for row in settings
                                                                  if row["setting"] in INSPECT]})
            receipts.append(record)
        arm_receipts[name] = receipts
        selected_inspection[name] = inspection
    output = write_json(GENERATED / "order_and_nulls_outputs.json",
                        {"eye": emit_eye, "selected_nulls": selected_inspection})
    receipt = {"command": "python3 -B scripts/work/W356/order_and_nulls.py", "source": pin(Path(__file__)),
               "plants": plants, "eye_replays": len(EMIT) * len(panels), "control_seed": LOCAL_SEED,
               "packets": arm_receipts, "output": output, "seconds": time.perf_counter() - start}
    write_json(RESULTS / "order_and_nulls.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("plants", "eye_replays", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
