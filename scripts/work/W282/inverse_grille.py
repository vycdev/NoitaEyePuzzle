"""Test writing through the four turns before reading out a row-major grid."""

import json
from itertools import cycle, product
from time import perf_counter

import euler_controls
import replay
import trial
from variant_trial import setup_panels


def inverse_local(length, setting):
    order = trial.local_route(length, setting)
    source_for_emission = [-1] * length
    for source, grid_cell in enumerate(order):
        source_for_emission[grid_cell] = source
    assert sorted(source_for_emission) == list(range(length))
    return tuple(source_for_emission)


def row_major_output_order(length, setting):
    return tuple(start + cell for start in range(0, length, 16)
                 for cell in inverse_local(min(16, length - start), setting))


def decode(body, setting, chart_rank):
    # Visit the grid's ciphertext in the order that the plaintext filled it.
    return "".join(trial.ALPHABET[(chart_rank[body[grid_cell]] - setting.sign * trial.KEY_RANKS[source % 12]) % 83]
                   for source, grid_cell in enumerate(trial.route_indices(len(body), setting)))


def encode(text, setting, chart, frame):
    output = [frame]
    clock = cycle(replay.KEY_RANKS)
    for start in range(0, len(text), 16):
        source = text[start:start + 16]
        grid = [-1] * len(source)
        holes = replay.block_visits(len(source), setting.reflected, setting.reverse_ew)
        for letter, hole in zip(source, holes):
            assert grid[hole] == -1
            grid[hole] = chart[(trial.ALPHABET.index(letter) + setting.sign * next(clock)) % 83]
        assert -1 not in grid
        output.extend(grid)
    return tuple(output)


def calibration():
    chart = tuple(glyph for glyph in range(125) if glyph % 3 != 1)
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    local_checks = 0
    for setting, size in product(trial.PRIMARY, range(17)):
        holes = replay.block_visits(size, setting.reflected, setting.reverse_ew)
        assert inverse_local(size, setting) == tuple(holes.index(cell) for cell in range(size))
        local_checks += 1
    samples = [
        trial.PASSAGES[(packet + body) % 2][body][:80 + 16 * (packet % 2) + (3 * packet + body) % 16]
        for packet in range(12) for body in range(3)
    ]
    assert sorted({len(sample) % 16 for sample in samples}) == list(range(16))
    for text, setting in product(samples + [trial.ALPHABET], trial.PRIMARY):
        out = encode(text, setting, chart, frame=124)
        terms = row_major_output_order(len(text), setting)
        expected = (124,) + tuple(
            chart[(trial.RANK[text[cell]] + setting.sign * trial.KEY_RANKS[cell % 12]) % 83] for cell in terms
        )
        assert out == expected and decode(out[1:], setting, chart_rank) == text
    return {"bilingual_body_decodes": len(samples) * len(trial.PRIMARY),
            "inventory_controls": len(trial.PRIMARY), "local_checks": local_checks}


def packet_outputs(panels, bodies, chart):
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    references = setup_panels(panels, bodies)
    outputs = []
    for setting in trial.PRIMARY:
        text = tuple(decode(body, setting, chart_rank) for body in bodies)
        for body, decoded, (frame, layout, shape, reference) in zip(bodies, text, references):
            rerun = encode(decoded, setting, chart, frame)
            assert rerun == (frame,) + body
            assert replay.scatter(rerun, layout, shape) == reference
        outputs.append(text)
    return outputs


def main():
    start_utc, start = trial.now(), perf_counter()
    controls = calibration()
    panels = trial.load_panels()
    original = tuple(body for _, body, _, _, _ in panels)
    chart = tuple(sorted({glyph for body in original for glyph in body}))
    lengths = tuple(map(len, original))
    alias_report = []
    for inverse in trial.PRIMARY:
        for forward in trial.PRIMARY:
            if inverse.sign != forward.sign:
                continue
            matches = [name for name, length in zip(trial.NAMES, lengths)
                       if row_major_output_order(length, inverse) == trial.route_indices(length, forward)]
            alias_report.append({"inverse": inverse.label, "forward": forward.label, "matching_bodies": matches})
    histogram, hist_draws = trial.histogram_nulls(original)
    euler, euler_draws = euler_controls.draw_controls(original)
    hist_path, euler_path = trial.RESULT / "literal.json", trial.RESULT / "euler.json"
    assert hist_draws == json.loads(hist_path.read_text(encoding="utf-8"))["histogram_nulls"]
    assert euler_draws == json.loads(euler_path.read_text(encoding="utf-8"))["draws"]
    eye = packet_outputs(panels, original, chart)
    nulls = [packet_outputs(panels, packet, chart) for packet in histogram + euler]
    scores, winners, selected = trial.summarize_controls(nulls)
    settings = [setting.label for setting in trial.PRIMARY]
    bulk = trial.dump(trial.BULK / "inverse_outputs.json", {
        "names": trial.NAMES, "settings": settings, "eye": eye, "selected": selected, "all": nulls,
    })
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 11 — Fill through the holes and emit the square row-major\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n#### ", 1)[0].split("\n## ", 1)[0]
    receipt = {"start_utc": start_utc, "end_utc": trial.now(), "seconds": round(perf_counter() - start, 6),
               "protocol_sha256": trial.digest(protocol.encode("utf-8")),
               "code": [trial.pin(trial.HERE / name) for name in
                        ("inverse_grille.py", "variant_trial.py", "euler_controls.py", "trial.py", "replay.py")],
               "inputs": [trial.pin(trial.SOURCE), trial.pin(trial.CSV), trial.pin(hist_path), trial.pin(euler_path)],
               "settings": settings, "controls": controls, "forward_aliases": alias_report,
               "ranks_replayed": len(trial.PRIMARY) * (1 + len(nulls)) * sum(1 + len(body) for body in original),
               "eye_scores": [trial.measures(texts) for texts in eye], "null_scores": scores,
               "selected": [{"arm": "histogram" if index < len(histogram) else "euler",
                             "index_1_based": index % len(histogram) + 1} for index in winners],
               "bulk": bulk}
    trial.dump(trial.RESULT / "inverse.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("start_utc", "end_utc", "seconds", "controls", "ranks_replayed")}))


if __name__ == "__main__":
    main()
