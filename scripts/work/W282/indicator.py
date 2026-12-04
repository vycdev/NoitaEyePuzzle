"""Read the original grille menu with the shared leading 66 as an indicator."""

import json
from time import perf_counter

import euler_controls
import replay
import trial


INDICATOR = 66


def decode(body, setting, chart_rank):
    if not body or body[0] != INDICATOR:
        raise ValueError("Missing leading indicator 66")
    return trial.decode(body[1:], setting, chart_rank)


def calibrate():
    chart = tuple(glyph for glyph in range(125) if glyph % 3 != 1)
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    samples = [
        trial.PASSAGES[(packet + body) % 2][body][:80 + 16 * (packet % 2) + (3 * packet + body) % 16]
        for packet in range(12) for body in range(3)
    ]
    assert {len(sample) % 16 for sample in samples} == set(range(16))
    for setting in trial.MENU:
        for text in samples + [trial.ALPHABET]:
            encoded = replay.encode(text, setting, trial.ALPHABET, chart, INDICATOR)
            assert encoded[0] == INDICATOR
            assert decode(encoded, setting, chart_rank) == text
    error_checks = 0
    for invalid in ((), (65, 3, 7), (0, 3, 7)):
        try:
            decode(invalid, trial.PRIMARY[0], chart_rank)
        except ValueError:
            error_checks += 1
        else:
            raise AssertionError("Invalid leading indicator accepted")
    assert error_checks == 3
    return {"bilingual_body_decodes": len(samples) * len(trial.MENU),
            "inventory_controls": len(trial.MENU), "rejected_missing_or_changed_indicators": error_checks}


def packet_outputs(panels, bodies, chart):
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    physical = []
    for (frame, original, eye_rows, layout, records), body in zip(panels, bodies):
        shape = tuple(map(len, eye_rows))
        expected = eye_rows if body == original else replay.null_rows(records, body, layout, shape)
        physical.append((frame, layout, shape, expected))
    outputs = []
    for setting in trial.MENU:
        literal = tuple(decode(body, setting, chart_rank) for body in bodies)
        for text, body, (frame, layout, shape, expected) in zip(literal, bodies, physical):
            recovered = (frame,) + replay.encode(text, setting, trial.ALPHABET, chart, INDICATOR)
            assert recovered == (frame,) + body
            assert replay.scatter(recovered, layout, shape) == expected
        outputs.append(literal)
    return outputs


def main():
    start_utc, start = trial.now(), perf_counter()
    controls = calibrate()
    panels = trial.load_panels()
    original = tuple(body for _, body, _, _, _ in panels)
    chart = tuple(sorted({glyph for body in original for glyph in body}))
    assert len(chart) == trial.MODULUS
    histogram, hist_draws = trial.histogram_nulls(original)
    euler, euler_draws = euler_controls.draw_controls(original)
    hist_path, euler_path = trial.RESULT / "literal.json", trial.RESULT / "euler.json"
    assert hist_draws == json.loads(hist_path.read_text(encoding="utf-8"))["histogram_nulls"]
    assert euler_draws == json.loads(euler_path.read_text(encoding="utf-8"))["draws"]
    eye = packet_outputs(panels, original, chart)
    nulls = [packet_outputs(panels, packet, chart) for packet in histogram + euler]
    scores, winners, selected = trial.summarize_controls(nulls)
    settings = [setting.label for setting in trial.MENU]
    bulk = trial.dump(trial.BULK / "indicator_outputs.json", {
        "names": trial.NAMES, "settings": settings, "eye": eye, "selected": selected, "all": nulls,
    })
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 9 — Try the W004 indicator framing without changing the route or mask\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n#### ", 1)[0].split("\n## ", 1)[0]
    receipt = {"start_utc": start_utc, "end_utc": trial.now(), "seconds": round(perf_counter() - start, 6),
               "protocol_sha256": trial.digest(protocol.encode("utf-8")),
               "code": [trial.pin(trial.HERE / name) for name in
                        ("indicator.py", "euler_controls.py", "trial.py", "replay.py")],
               "inputs": [trial.pin(trial.SOURCE), trial.pin(trial.CSV), trial.pin(hist_path), trial.pin(euler_path)],
               "settings": settings, "controls": controls, "payload_lengths": [len(body) - 1 for body in original],
               "ranks_replayed": len(trial.MENU) * (1 + len(nulls)) * sum(1 + len(body) for body in original),
               "eye_scores": [trial.measures(texts) for texts in eye], "null_scores": scores,
               "selected": [{"arm": "histogram" if index < len(histogram) else "euler",
                             "index_1_based": index % len(histogram) + 1} for index in winners],
               "bulk": bulk}
    trial.dump(trial.RESULT / "indicator.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("start_utc", "end_utc", "seconds", "controls", "ranks_replayed")}))


if __name__ == "__main__":
    main()
