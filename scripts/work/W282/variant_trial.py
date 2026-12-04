"""Read the specified route/clock variants with independent coordinate replay."""

import json
from itertools import cycle, product
from time import perf_counter

import euler_controls
import replay
import trial


VARIANTS = (("emission", False), ("source", True), ("emission", True))
MENU = tuple(product(VARIANTS, trial.PRIMARY))


def label(variant, setting):
    placement, restart = variant
    name = "block" if restart else "continuous"
    return f"{placement}-{name} {setting.label}"


def decode(body, variant, setting, chart_rank):
    placement, restart = variant
    plain = [""] * len(body)
    for emitted, cell in enumerate(trial.route_indices(len(body), setting)):
        index = cell if placement == "source" else emitted
        if restart:
            index %= 16
        shift = setting.sign * trial.KEY_RANKS[index % 12]
        plain[cell] = trial.ALPHABET[(chart_rank[body[emitted]] - shift) % 83]
    assert all(plain)
    return "".join(plain)


def independently_encode(text, variant, setting, chart, frame):
    placement, restart = variant
    clock = cycle(replay.KEY_RANKS)
    output = [frame]
    for start in range(0, len(text), 16):
        source = text[start:start + 16]
        if restart:
            clock = cycle(replay.KEY_RANKS)
        visits = replay.block_visits(len(source), setting.reflected, setting.reverse_ew)
        if placement == "source":
            masked = [trial.ALPHABET.index(char) + setting.sign * next(clock) for char in source]
            output.extend(chart[masked[index] % 83] for index in visits)
        else:
            for index in visits:
                masked = trial.ALPHABET.index(source[index]) + setting.sign * next(clock)
                output.append(chart[masked % 83])
    return tuple(output)


def calibrate():
    chart = tuple(glyph for glyph in range(125) if glyph % 3 != 1)
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    samples = [
        trial.PASSAGES[(packet + body) % 2][body][:80 + 16 * (packet % 2) + (3 * packet + body) % 16]
        for packet in range(12) for body in range(3)
    ]
    assert {len(sample) % 16 for sample in samples} == set(range(16))
    for variant, setting in MENU:
        for text in samples + [trial.ALPHABET]:
            framed = independently_encode(text, variant, setting, chart, 124)
            assert framed[0] == 124 and decode(framed[1:], variant, setting, chart_rank) == text
        original_trial = trial.decode(framed[1:], setting, chart_rank)
        assert original_trial != trial.ALPHABET
    return {"bilingual_body_decodes": len(samples) * len(MENU), "full_inventory_decodes": len(MENU),
            "wrong_original_clock_or_mask_placement": len(MENU)}


def setup_panels(panels, bodies):
    output = []
    for (frame, original, eye_rows, layout, records), body in zip(panels, bodies):
        shape = tuple(map(len, eye_rows))
        expected = eye_rows if body == original else replay.null_rows(records, body, layout, shape)
        output.append((frame, layout, shape, expected))
    return output


def packet_outputs(panels, bodies, chart, eye=False):
    references = setup_panels(panels, bodies)
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    outputs = []
    aliases = 0
    for variant, setting in MENU:
        texts = tuple(decode(body, variant, setting, chart_rank) for body in bodies)
        for body, text, reference in zip(bodies, texts, references):
            frame, layout, shape, expected = reference
            framed = independently_encode(text, variant, setting, chart, frame)
            assert framed == (frame,) + body
            assert replay.scatter(framed, layout, shape) == expected
            if eye and variant[0] == "emission":
                mask_only = decode(body, variant, trial.Setting(None, False, setting.sign), chart_rank)
                visits = replay.positions(len(body), setting.reflected, setting.reverse_ew)
                assert "".join(text[cell] for cell in visits) == mask_only
                aliases += 1
        outputs.append(texts)
    return outputs, aliases


def main():
    start_utc, start = trial.now(), perf_counter()
    controls = calibrate()
    panels = trial.load_panels()
    original = tuple(body for _, body, _, _, _ in panels)
    chart = tuple(sorted({glyph for body in original for glyph in body}))
    histogram, hist_draws = trial.histogram_nulls(original)
    euler, euler_draws = euler_controls.draw_controls(original)
    previous_hist = json.loads((trial.RESULT / "literal.json").read_text(encoding="utf-8"))["histogram_nulls"]
    previous_euler = json.loads((trial.RESULT / "euler.json").read_text(encoding="utf-8"))["draws"]
    assert hist_draws == previous_hist and euler_draws == previous_euler
    eye, aliases = packet_outputs(panels, original, chart, eye=True)
    shuffles = [packet_outputs(panels, packet, chart)[0] for packet in histogram + euler]
    scores, winners, selected = trial.summarize_controls(shuffles)
    settings = [label(variant, setting) for variant, setting in MENU]
    bulk = trial.dump(trial.BULK / "variant_outputs.json", {
        "names": trial.NAMES, "settings": settings, "eye": eye, "selected": selected, "all": shuffles,
    })
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 4 — Read the alternate placements and zero-origin block clocks\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n#### ", 1)[0]
    receipt = {"start_utc": start_utc, "end_utc": trial.now(), "seconds": round(perf_counter() - start, 6),
               "protocol_sha256": trial.digest(protocol.encode("utf-8")),
               "code": [trial.pin(trial.HERE / name) for name in
                        ("variant_trial.py", "euler_controls.py", "trial.py", "replay.py")],
               "inputs": [trial.pin(trial.SOURCE), trial.pin(trial.CSV), trial.pin(trial.RESULT / "literal.json"),
                          trial.pin(trial.RESULT / "euler.json")],
               "settings": settings, "controls": controls, "emission_mask_aliases_verified": aliases,
               "ranks_replayed": len(MENU) * (1 + len(shuffles)) * sum(1 + len(body) for body in original),
               "eye_scores": [trial.measures(texts) for texts in eye], "null_scores": scores,
               "selected": [{"arm": "histogram" if index < len(histogram) else "euler",
                             "index_1_based": index % len(histogram) + 1} for index in winners],
               "bulk": bulk}
    trial.dump(trial.RESULT / "variants.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("start_utc", "end_utc", "seconds", "controls", "ranks_replayed")}))


if __name__ == "__main__":
    main()
