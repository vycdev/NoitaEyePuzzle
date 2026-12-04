"""Run the eight W270 primary schedules with glyph 66 as a passthrough indicator."""

import time

import replay
from screen import (
    MENU, NAMES, NULL_COUNT, PREFIX, RESULT, SEED, Panel, basic_count, decode, metadata,
    null_packets, plant_packet, read_packets, reference_pupils, synthetic_row_lengths,
    triangles, write_json,
)


SETTINGS = MENU[:8]
INDICATOR = 66
ALT_SEED = SEED + 2 * 270


def transform(panel, setting, chart, glyph_rank):
    indicator, *payload = panel.body
    assert indicator == INDICATOR
    order = setting.order(panel.name)
    plaintext = decode(payload, glyph_rank, order, setting)
    emitted, wrapped = replay.forward(plaintext, order, setting.sign, setting.feedback, chart)
    assert emitted == tuple(payload)
    pupils = replay.scatter((panel.frame, INDICATOR, *emitted), panel.row_lengths, panel.geometry)
    assert pupils == panel.pupils
    return plaintext, wrapped


def qualify_indicator():
    chart = tuple(g for g in range(125) if g % 3 != 1)
    glyph_rank = {g: i for i, g in enumerate(chart)}
    matches, wrong_matches, wraps = 0, 0, 0
    for i, plain in plant_packet("feedback-stress"):
        # Rotate the 5-multiple portion while keeping the later feedback phase distinct.
        plain = plain[3:60] + plain[:3] + plain[61:] + "Z"
        widths = synthetic_row_lengths(len(plain) + 2)
        reference = metadata(triangles([[0] * width for width in widths]))
        geometry = replay.layout(widths)
        assert reference == geometry
        name, frame = NAMES[i], 110 + i
        for setting in SETTINGS:
            words = setting.order(name)
            payload, _ = replay.forward(plain, words, setting.sign, setting.feedback, chart)
            body = (INDICATOR, *payload)
            pupils = reference_pupils((frame, *body), widths, reference)
            assert tuple(t["value"] for t in triangles(list(map(list, pupils)))) == (frame, *body)
            panel = Panel(name, frame, body, widths, reference, geometry, pupils)
            read, visited = transform(panel, setting, chart, glyph_rank)
            assert read == plain
            assert visited == [set(range(len(word))) for word in words]
            wrong_matches += decode(body, glyph_rank, words, setting)[1:] == plain
            matches += 1
            wraps += len(words)
    assert wrong_matches == 0
    return {"correct_bodies": matches, "wrong_frame_exact_bodies": wrong_matches, "wrapped_registers": wraps}


def run_packet(panels, chart):
    glyph_rank = {g: i for i, g in enumerate(chart)}
    return {setting.id: dict((panel.name, transform(panel, setting, chart, glyph_rank)[0]) for panel in panels)
            for setting in SETTINGS}


def main():
    start = time.monotonic()
    controls = qualify_indicator()
    eye = read_packets()
    chart = tuple(sorted({g for panel in eye for g in panel.body}))
    eye_outputs = run_packet(eye, chart)
    null_outputs, draws = [], []
    for packet, draw in null_packets(eye, prefix=PREFIX + 1, seed=ALT_SEED):
        null_outputs.append(run_packet(packet, chart))
        draws.append(draw)

    selections = []
    for setting in SETTINGS:
        key = setting.id
        counts = [basic_count(result[key].values()) for result in null_outputs]
        best = max(range(NULL_COUNT), key=counts.__getitem__)
        selections.append({"setting": key, "eye": eye_outputs[key],
                           "eye_count": basic_count(eye_outputs[key].values()),
                           "null_counts": counts, "selected_null": best + 1,
                           "null": null_outputs[best][key]})
    result = {"controls": controls, "seed": ALT_SEED, "canonical_prefix_kept": PREFIX + 1,
              "payload_lengths": {p.name: len(p.body) - 1 for p in eye},
              "replayed_bodies": (1 + NULL_COUNT) * len(eye) * len(SETTINGS),
              "draws": draws, "selections": selections, "wall_seconds": time.monotonic() - start}
    write_json(RESULT / "indicator.json", result)
    print(controls, result["replayed_bodies"])


if __name__ == "__main__":
    main()
