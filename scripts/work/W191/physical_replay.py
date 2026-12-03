"""Rebuild the frozen packet from physical glyphs without running a selector."""

from collections import Counter
from time import perf_counter

from run import BULK, NAMES, PANELS, RESULT, ROOT, json_bytes, load, now, pin, require, write


def physical_ranks(glyphs):
    orientations = {(glyph["row"], glyph["col"]): glyph["orientation"] for glyph in glyphs}
    require(len(orientations) == len(glyphs) and all(eye in range(5) for eye in orientations.values()),
            "Invalid or repeated physical glyph")
    triangles = {}
    used = set()
    for row, col in orientations:
        if row % 2 == 1 and col % 3 == 0:
            direction = 0
            coords = ((row - 1, col), (row - 1, col + 1), (row, col))
        elif row % 2 == 0 and col % 3 == 2:
            direction = 1
            coords = ((row + 1, col), (row + 1, col - 1), (row, col))
        else:
            continue
        require(used.isdisjoint(coords) and all(site in orientations for site in coords),
                "Overlapping or incomplete physical triangle")
        used.update(coords)
        a, b, c = (orientations[site] for site in coords)
        triangles[row // 2, col // 3, direction] = (5 * a + b) * 5 + c
    require(used == orientations.keys(), "Physical triangle coverage differed")
    return [triangles[anchor] for anchor in sorted(triangles)]


def tag_witnesses(body):
    counts = Counter(body)
    blocks = [range(start, start + 3) for start in range(0, 78, 3)] + [range(78, 83)]
    witnesses = []
    for symbol, block in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ ", blocks):
        observed = Counter({rank: counts[rank] for rank in block})
        visits = range(sum(observed.values()))
        required = Counter(block[visit % len(block)] for visit in visits)
        excess = observed - required
        if excess:
            witnesses.append({"symbol": symbol, "ranks": list(block),
                              "observed": [observed[rank] for rank in block],
                              "required": [required[rank] for rank in block], "excess": sum(excess.values())})
    return witnesses


def main():
    started = perf_counter()
    audit = load(RESULT / "audit.json")
    packet_path = (BULK / "packet.json").relative_to(ROOT)
    require(pin(ROOT, packet_path) == audit["packet"], "Stored Eye packet digest differed")
    packet = load(ROOT / packet_path)
    messages = load(ROOT / "data/derived/messages.json")["messages"]
    raw = [physical_ranks(messages[name]["glyphs"]) for name in NAMES]
    bodies = packet["ciphertext"]
    require(raw == [[frame] + body for frame, body in zip(audit["frame_ranks"], bodies)],
            "Physical replay and framed input differed")
    require(all(row[1] == 66 for row in raw), "First body rank differed")

    certificates = audit["tag_count_certificate"]
    require([check["panel"] for check in certificates] == list(PANELS), "Certificate panel order differed")
    for body, check in zip(bodies, certificates):
        witnesses = tag_witnesses(body)
        require(witnesses == check["witnesses"] and len(witnesses) == check["mismatched_blocks"]
                and sum(item["excess"] for item in witnesses) == check["minimum_substitutions_preserving_block_totals"],
                f"Physical tag-count replay differed for {check['panel']}")
    evidence = {"utc": now(), "packet": audit["packet"], "panels_verified": list(PANELS),
                "physical_glyphs": sum(len(messages[name]["glyphs"]) for name in NAMES),
                "raw_ranks": sum(map(len, raw)), "frame_ranks": [row[0] for row in raw],
                "first_body_ranks": [row[1] for row in raw], "tag_blocks_replayed": len(PANELS) * 27,
                "wall_seconds": perf_counter() - started}
    write(RESULT / "physical_replay.json", json_bytes(evidence))
    print(json_bytes(evidence).decode(), end="")


if __name__ == "__main__":
    main()
