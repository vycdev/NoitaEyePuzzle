"""Screen two literal locations for filler in the native-row count-out route."""

import json
import random
import time

from work.W440 import inverse, source_windows, trial


PALETTE_SIZE = 30
MODES = ("wire_filler", "source_filler")
ARMS = trial.ARMS + ("row_histogram",)


def remove_filler(ranks):
    survivors = bytes(rank for rank in ranks if rank < PALETTE_SIZE)
    removed = {i: rank for i, rank in enumerate(ranks) if rank >= PALETTE_SIZE}
    return survivors, removed


def insert_filler(plain, removed):
    characters = iter(plain)
    return bytes(removed[i] if i in removed else next(characters)
                 for i in range(len(plain) + len(removed)))


def reduced_widths(widths, ranks):
    widths_after_filter = []
    start = 0
    for width in widths:
        widths_after_filter.append(sum(rank < PALETTE_SIZE for rank in ranks[start:start + width]))
        start += width
    assert start == len(ranks)
    return tuple(widths_after_filter)


def extract(raw, widths, mode, setting, chart, ranks):
    if mode == "wire_filler":
        raw_ranks = bytes(ranks[glyph] for glyph in raw[trial.FRAME:])
        survivors, removed = remove_filler(raw_ranks)
        used = reduced_widths(widths, raw_ranks)
        retained = (*raw[:trial.FRAME], *(chart[rank] for rank in survivors))
        return trial.decode(retained, used, setting, ranks), removed, used
    plaintext = trial.decode(raw, widths, setting, ranks)
    survivors, removed = remove_filler(plaintext)
    return survivors, removed, widths


def frame_output(payload, frame, shape, mode, setting, chart, removed, reduced, encoder):
    if mode == "wire_filler":
        complete_useful = encoder(trial.text_for(payload), reduced, setting,
                                  tuple(range(trial.MOD)), frame)
        useful = complete_useful[trial.FRAME:]
        complete = insert_filler(useful, removed)
        return (*frame, *(chart[rank] for rank in complete))
    complete = insert_filler(payload, removed)
    return encoder(trial.text_for(complete), shape, setting, chart, frame)


def plant_preflight(panels, chart, heldout):
    sources = {language: bytes(rank for rank in text if rank < PALETTE_SIZE)
               for language, text in heldout.items()}
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    rng = random.Random(20261214440)
    packets = []
    for packet in range(8):
        examples = []
        for i, panel in enumerate(panels):
            room = sum(panel.widths)
            kept = sum(ranks[value] < PALETTE_SIZE for value in panel.values[trial.FRAME:])
            start = 1101 + 211 * (len(panels) * packet + i)
            language = ("EN", "FI")[(packet + i) % 2]
            text = sources[language][start:start + kept]
            assert len(text) == kept
            filler_sites = sorted(rng.sample(range(room), room - kept))
            removed = {site: rng.randrange(PALETTE_SIZE, trial.MOD) for site in filler_sites}
            used = reduced_widths(panel.widths, insert_filler(text, removed))
            examples.append((text, removed, used))
        packets.append(examples)
    checks = 0
    for mode in MODES:
        for setting in source_windows.MENU[:8]:
            for examples in packets:
                for panel, (text, removed, used) in zip(panels, examples):
                    frame = panel.values[:trial.FRAME]
                    raw = frame_output(text, frame, panel.widths, mode, setting, chart,
                                       removed, used, trial.literal_encode)
                    indexed = frame_output(text, frame, panel.widths, mode, setting, chart,
                                           removed, used, trial.encode)
                    assert indexed == raw
                    assert extract(raw, panel.widths, mode, setting, chart, ranks)[:2] == (text, removed)
                    checks += 1
    return checks


def grade_packet(values, panels, chart, tables, auditors):
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    result = {}
    targets = [trial.literal.target_rows(raw, panel.message) for raw, panel in zip(values, panels)]
    for mode in MODES:
        for setting in source_windows.MENU:
            retained = []
            for raw, panel, target in zip(values, panels, targets):
                text, removed, used = extract(raw, panel.widths, mode, setting, chart, ranks)
                frame = raw[:trial.FRAME]
                restored = frame_output(text, frame, panel.widths, mode, setting, chart,
                                        removed, used, trial.literal_encode)
                assert restored == raw
                assert trial.literal.physical_replay(restored, panel.physical) == target
                retained.append(text)
            scores = trial.scores(retained, tables, auditors)
            result[mode + "/" + setting.name] = {"scores": scores, "score": max(scores.values()),
                                                  "texts": list(map(trial.text_for, retained))}
    return result


def extra_row_controls(panels):
    rng = random.Random(20261210440)
    expected = json.loads((trial.RESULTS / "inverse.json").read_text(encoding="utf-8"))["row_arm"]["draws"]
    for draw in range(1, trial.REPLICATES + 1):
        seed = rng.getrandbits(64)
        source = random.Random(seed)
        packet = tuple(inverse.row_twin(panel, source)[0] for panel in panels)
        prior = expected[draw - 1]
        assert seed == prior["seed"] and prior["wire_sha256"] == trial.digest(b"".join(map(bytes, packet)))
        yield "row_histogram", draw, packet, {"seed": seed}


def main():
    utc, start = trial.utc(), time.perf_counter()
    tables, auditors, heldout, _ = trial.establish_score_models()
    panels, chart = trial.load_eyes()
    plants = plant_preflight(panels, chart, heldout)
    raw_eyes = tuple(panel.values for panel in panels)
    eye = grade_packet(raw_eyes, panels, chart, tables, auditors)
    selected = {arm: {} for arm in ARMS}
    draws = {arm: [] for arm in ARMS}
    path = trial.BULK / "erasure_controls.jsonl"
    with path.open("w", encoding="utf-8") as bulk:
        for arm, draw, packet, metadata in chain_controls(raw_eyes, panels):
            output = grade_packet(packet, panels, chart, tables, auditors)
            bulk.write(json.dumps({"arm": arm, "draw": draw, "output": output}, ensure_ascii=False) + "\n")
            for setting, record in output.items():
                assert tuple(map(len, record["texts"])) == tuple(map(len, eye[setting]["texts"]))
                if setting not in selected[arm] or record["score"] > selected[arm][setting]["score"]:
                    selected[arm][setting] = {"draw": draw, **record}
            draws[arm].append({"draw": draw, "seed": metadata["seed"], "scores": {
                name: record["score"] for name, record in output.items()}})
    for arm in ARMS:
        for setting in eye:
            winner = min(draws[arm], key=lambda record: (-record["scores"][setting], record["draw"]))
            assert winner["draw"] == selected[arm][setting]["draw"]
    assert eye["source_filler/identity"] == eye["wire_filler/identity"]
    receipt = {"start_utc": utc, "end_utc": trial.utc(), "elapsed_seconds": time.perf_counter() - start,
               "plant_panels": plants, "bulk_controls_sha256": trial.digest(path.read_bytes()),
               "replayed_panels": len(eye) * len(panels) * (1 + sum(map(len, draws.values()))),
               "eye": eye, "selected": selected, "draws": draws}
    print(trial.write_json(trial.RESULTS / "erasure.json", receipt), receipt["elapsed_seconds"])


def chain_controls(eye, panels):
    yield from trial.sample_controls(eye)
    yield from extra_row_controls(panels)


if __name__ == "__main__":
    main()
