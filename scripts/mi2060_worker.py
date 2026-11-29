"""Read the blind packet and emit a ranked move list independently of binding."""

import argparse
import json
from pathlib import Path
from time import process_time

from mi2060_infer import infer

INFERRER_CPU = 120
MAX_CANDIDATES = 512


def prelude_possible(deck, glyphs, space):
    n = len(deck)
    position = {glyph: p for p, glyph in enumerate(deck) if glyph >= 0}
    required = {space}
    for body in glyphs:
        for t, glyph in enumerate(body):
            if glyph not in position:
                break
            site = (position[glyph] - t) % n
            required.add(site)
            if site == space:
                break
    return len(required) <= 27 and all((p + 1) % n not in required for p in required)


def run(packet):
    start = process_time()
    deck, glyphs, space = (packet[k] for k in ("deck", "glyphs", "space"))
    unknown_site = space is None
    possible = list(range(len(deck))) if unknown_site else [space]
    sites = [s for s in possible if prelude_possible(deck, glyphs, s)]
    candidates, stats = [], {}
    for i, s in enumerate(sites):
        remaining = INFERRER_CPU - (process_time() - start)
        if remaining <= 0:
            break
        rows, details = infer(deck, glyphs, s, 27, range(2, packet["max_width"] + 1),
                              remaining / (len(sites) - i),
                              (MAX_CANDIDATES if not unknown_site else max(8, MAX_CANDIDATES // len(sites))),
                              packet["seed"])
        candidates.extend(rows)
        stats[s] = details
    candidates.sort(key=lambda x: (*x["score"], x["tie"]), reverse=True)
    return dict(cpu_s=process_time() - start, candidates=candidates, site_stats=stats,
                sites_considered=len(possible), eligible_sites=sites)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    packet = json.loads(args.input.read_text())
    args.output.write_text(json.dumps(run(packet), separators=(",", ":")) + "\n")
