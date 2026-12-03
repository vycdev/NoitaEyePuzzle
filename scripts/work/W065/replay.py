"""Independent forward replay using a location map and physical panel rows."""

import json
from pathlib import Path
from string import ascii_uppercase

ROOT = Path(__file__).resolve().parents[3]
MESSAGES = ROOT / "data/derived/messages.json"
LETTERS = ascii_uppercase + "ÅÄÖ " + "".join(
    chr(codepoint)
    for codepoint in range(33, 127)
    if chr(codepoint) not in ascii_uppercase
)[:53]
FRONT = (10, 14, 11, 12, 8, 18, 27)
WORDS = ((10, 14, 8, 15, 8), (18, 8, 11, 12, 27), (18, 24, 3, 27, 13))


def physical_panels(messages, triangles):
    rows = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    panels = {}
    for name in messages:
        parsed = [cell["value"] for cell in triangles(rows[name]["rows"])]
        assert parsed == rows[name]["values"], name
        panels[name] = parsed
    return panels


def encode(plaintext, chart, keyword_reset, reversed_words):
    front_order = {rank: order for order, rank in enumerate(FRONT)}
    ranks = range(len(chart))
    if keyword_reset:
        # Sort by front-list priority, with the original order as a tiebreaker.
        ranks = sorted(ranks, key=lambda rank: (front_order.get(rank, len(FRONT)), rank))
    locations = {chart[rank]: site for site, rank in enumerate(ranks)}
    result = []
    for clock, character in enumerate(plaintext):
        read_site = LETTERS.index(character)
        word, offset = divmod(clock % 15, 5)
        partner_site = WORDS[2 - word if reversed_words else word][offset]
        read_card = next(card for card, site in locations.items() if site == read_site)
        partner_card = next(card for card, site in locations.items() if site == partner_site)
        locations[read_card] = partner_site
        locations[partner_card] = read_site
        result.append(read_card)
    return result
