"""Headless spatial, orientation, row/column, packing-offset and coordinate audits."""
from __future__ import annotations

import csv
import itertools
import json
import re
from html import unescape

from corpus import ROOT, NAMES, load
from cipher_models import eye_streams


def recut(stream: list[int], offset: int, order: tuple[int, ...]) -> list[int]:
    out = []
    for i in range(offset, len(stream) - 2, 3):
        a, b, c = [stream[i + j] for j in order]
        out.append(25 * a + 5 * b + c)
    return out


def columnar(seq: list[int], width: int) -> list[int]:
    return [seq[i] for c in range(width) for i in range(c, len(seq), width)]


def main() -> None:
    messages = load()
    streams = {n: eye_streams(m) for n, m in messages.items()}
    readings = []
    for traversal in next(iter(streams.values())):
        for offset, order, reverse in itertools.product(range(3), itertools.permutations(range(3)), (False, True)):
            values = [recut(s[traversal][::-1] if reverse else s[traversal], offset, order) for s in streams.values()]
            used = {v for s in values for v in s}
            readings.append({"traversal": traversal, "offset": offset, "digit_order": order, "reverse_stream": reverse,
                             "eyes_discarded": 3108 - 3 * sum(map(len, values)),
                             "alphabet_size": len(used), "min": min(used), "max": max(used),
                             "contiguous": len(used) == max(used) - min(used) + 1,
                             "doubles": sum(sum(a == b for a, b in zip(s, s[1:])) for s in values)})
    column_results = []
    for width in range(2, 41):
        seqs = [columnar(m["values"], width) for m in messages.values()]
        column_results.append({"width": width, "doubles": sum(sum(a == b for a, b in zip(s, s[1:])) for s in seqs)})
    raw_html = (ROOT / "data" / "raw" / "eye_messages_wiki.html").read_text("utf-8")
    raw_text = unescape(re.sub(r"<[^>]+>", " ", raw_html))
    coords = [tuple(map(int, p)) for p in re.findall(r"X:\s*(-?\d+)\s*Y:\s*(-?\d+)", raw_text)]
    assert len(coords) == 9, "expected the wiki's single nine-message coordinate example"
    coordinate_rows = [{"message": name, "seed": 1249563923, "x": x, "y": y, "x_mod512": x % 512, "y_mod512": y % 512}
                       for name, (x, y) in zip(NAMES, coords)]
    pairs = [{"east": NAMES[i], "west": NAMES[i + 1], "x_difference": coords[i][0] - coords[i + 1][0],
              "y_difference": coords[i][1] - coords[i + 1][1]} for i in range(0, 8, 2)]
    moves = [(0, 0), (0, -1), (1, 0), (0, 1), (-1, 0)]
    path_summaries = []
    paths = []
    for name, m in messages.items():
        for traversal, stream in streams[name].items():
            x = y = 0
            points = [(0, 0)]
            for i, v in enumerate(stream):
                dx, dy = moves[v]
                x += dx
                y += dy
                paths.append((name, traversal, i, v, x, y))
                points.append((x, y))
            path_summaries.append({"message": name, "traversal": traversal, "end": [x, y],
                                   "bounds": [min(p[0] for p in points), min(p[1] for p in points),
                                              max(p[0] for p in points), max(p[1] for p in points)]})
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    with (out / "eye_coordinates.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["message", "row", "col", "x2", "orientation"])
        for name, m in messages.items():
            writer.writerows((name, g["row"], g["col"], g["x2"], g["orientation"]) for g in m["glyphs"])
    with (out / "direction_paths.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["message", "traversal", "index", "orientation", "x", "y"])
        writer.writerows(paths)
    result = {"physical_stream_recuts": readings, "trigram_columnar_widths": column_results,
              "example_world_coordinates": coordinate_rows, "paired_coordinate_differences": pairs,
              "direction_walks": path_summaries,
              "caveats": ["Coordinates are one community-reported seed, not independent measurements or a multi-seed PRNG audit.",
                          "Direction walks use center=stay, up/right/down/left unit moves. No target shape or decoding oracle exists, so no intuitive shape claim is made.",
                          "Alternative traversal survey is finite, not an exhaustive proof against every spatial reading."]}
    (out / "spatial.json").write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")
    print(json.dumps({"recut_settings": len(readings), "gapless_83_readings": [r for r in readings if r["contiguous"] and r["alphabet_size"] == 83],
                      "best_columnar": min(column_results, key=lambda r: r["doubles"]), "coordinate_pairs": pairs}, indent=2))


if __name__ == "__main__":
    main()
