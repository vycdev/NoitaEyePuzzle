"""Rebuild word starts and certify the necessary repeated-letter equations."""

import json
from itertools import product

from scripts.work.W200.protocol import RESULTS
from scripts.work.W200.replay import atlas_rows, clock_time, physical_rows


def windows_for_jawbone(passages, bodies):
    seen = set()
    for spaces, seam in product(range(2), repeat=2):
        lead = 21 + 3 * spaces
        jaw = 22 + 2 * spaces
        after = 22 + 3 * spaces
        jawbone = 11 + 2 * spaces
        layouts = (
            (lead, lead + seam + jaw, lead + seam + jawbone),
            (jaw, jaw + seam + after, jawbone),
            (jaw, jaw, jawbone),
        )
        for legs in passages.values():
            for panel, start, end in legs:
                for first_length, span, displacement in layouts:
                    stop = min(end - first_length, len(bodies[panel]) - span)
                    for anchor in range(start, stop + 1):
                        seen.add((panel, anchor + displacement))
    return sorted(seen)


def main():
    begun = clock_time()
    bodies = physical_rows()
    starts = windows_for_jawbone(atlas_rows(), bodies)
    remainder = [0, 0, 0]
    witness_rows = []
    for panel, start in starts:
        cells = bodies[panel][start:start + 11]
        if len(cells) != 11:
            raise ValueError(f"Truncated {panel} word starting at {start}")
        pupils = ["".join(map(str, cell["digits"])) for cell in cells]
        ranks = [int(glyph, 5) for glyph in pupils]
        slope = (ranks[7] - ranks[6]) % 83
        comparisons = [(2, 6), (0, 5), (4, 10)]
        differences = [(ranks[j] - ranks[i] - (j - i) * slope) % 83 for i, j in comparisons]
        for i in range(len(differences)):
            remainder[i] += not any(differences[:i + 1])
        witness_rows.append([panel, start, pupils, differences])
    word_report = json.loads((RESULTS / "WORD_CLOCK.json").read_text(encoding="utf-8"))
    if len(starts) != word_report["jawbone_word_windows"]:
        raise ValueError("Independent word coordinate census differs")
    result = {
        "started_utc": begun, "finished_utc": clock_time(), "windows": len(starts),
        "successive_survivors": remainder, "comparisons": comparisons,
        "schema": ["panel", "start", "pupil triples", "nonzero residues disprove equality"],
        "witnesses": witness_rows,
    }
    with (RESULTS / "WORD_WITNESS.json").open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, separators=(",", ":"))
        output.write("\n")
    print(json.dumps({key: value for key, value in result.items() if key != "witnesses"}, indent=2))


if __name__ == "__main__":
    main()
