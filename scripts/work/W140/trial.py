"""Run the six fixed exchanged-bank settings and matched suffix controls."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
import random
import subprocess
from time import perf_counter

import replay

ROOT = replay.ROOT
RESULTS = ROOT / "results/work/W140"
NOTE = ROOT / "notes/work/WORK_W140.md"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
WIDTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
WIDTH = 41
J = 2 * WIDTH
ALPHABET_HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHABET = (ALPHABET_HEAD + "".join(
    chr(code) for code in range(32, 127) if chr(code) not in ALPHABET_HEAD
))[:83]
ORDINARY = ALPHABET.replace(" ", "")[:WIDTH]
KEYWORDS = ("KOLMISILMÄ", "MAGNUMOPUS", "KIRJOKANSI")
MENU = tuple(product(KEYWORDS, (0, ALPHABET.index("K"))))
NULL_SEED = 20261203140
NULL_COUNT = 39
FIXED_START = 24
SHUFFLE_CAP = 10_000
PLANT_PHRASES = (
    "AAMULLA JÄRVI OLI TYYNI, MUTTA METSÄN TAKANA NÄKYI JO TUMMIA PILVIÄ! ",
    "WE FOLLOWED THE RIVER DOWN TO THE OLD BRIDGE AND WAITED THERE! ",
    "RANNALLA OLI PIENI VENE JA SEN VIERESSÄ MAKASI MÄRKÄ KÖYSI! ",
    "THE WATCHER AT THE GATE LEFT A LAMP BURNING BESIDE THE ROAD! ",
    "THE STONE IN THE MIDDLE OF THE FIELD WAS STILL WARM AFTER SUNSET! ",
    "KUN TUULI LAANTUI, KUULIMME VASTARANNALTA YHDEN LINTUJEN HUUDON! ",
    "AT NOON THE TEAM RETURNED TO THE CABIN AND LOOKED AT THE MAP! ",
    "LUMI PEITTI POLUN JA VAIN KOIVUJEN TUMMAT RUNGOT EROTTUIVAT! ",
    "THE FISHER PUT THE OARS AWAY AND WALKED HOME THROUGH THE TREES! ",
)


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def no_doubles(glyphs):
    return all(left != right for left, right in zip(glyphs, glyphs[1:]))


def reset(keyword, chart):
    used = tuple(dict.fromkeys(ALPHABET.index(symbol) for symbol in keyword))
    ranks = used + tuple(rank for rank in range(len(chart)) if rank not in used)
    return tuple(chart[rank] for rank in ranks)


def destinations(read, h):
    if read == J:
        permutation = list(range(J + 1))
        permutation[h] = J
        permutation[J] = WIDTH + h
        permutation[WIDTH + h] = h
        return permutation
    shift = read + 1
    return [
        WIDTH + (slot + shift) % WIDTH if slot < WIDTH else slot - WIDTH if slot < J else J
        for slot in range(J + 1)
    ]


def moves_for(h):
    return {read: destinations(read, h) for read in (*range(WIDTH), J)}


def decode(glyphs, deck, moves):
    site_of = {glyph: site for site, glyph in enumerate(deck)}
    decoded = []
    for index, glyph in enumerate(glyphs):
        read = site_of[glyph]
        if WIDTH <= read < J:
            return "".join(decoded), (index, glyph, read)
        decoded.append(" " if read == J else ORDINARY[read])
        move = moves[read]
        site_of = {card: move[site] for card, site in site_of.items()}
    return "".join(decoded), None


def plants():
    chart = tuple(range(41, 124))
    assert len(chart) == len(ALPHABET) == 83 and len(set(ALPHABET)) == 83
    assert set("".join(PLANT_PHRASES)) <= set(ORDINARY + " ")
    repeated = [(phrase * (width // len(phrase) + 1))[:width]
                for phrase, width in zip(PLANT_PHRASES, WIDTHS)]
    head = ORDINARY + "   "
    repeated[0] = head + repeated[0][len(head):]
    assert set("".join(repeated)) == set(ORDINARY + " ")
    assert {
        (a == " ", b == " ") for text in repeated for a, b in zip(text, text[1:])
    } == set(product((False, True), repeat=2))
    results = []
    for keyword, h in MENU:
        deck = reset(keyword, chart)
        independent_deck = replay.reset(keyword, ALPHABET, chart)
        assert list(deck) == independent_deck
        moves = moves_for(h)
        for read, move in moves.items():
            assert sorted(move) == list(range(J + 1))
            assert WIDTH <= move[read] < J
            independent = replay.direct_permutation(read, h, WIDTH)
            assert move == independent
            assert replay.move(independent_deck, read, h, WIDTH) == replay.apply_direct(
                independent_deck, independent
            )
        for text in repeated:
            glyphs, _ = replay.encode(text, independent_deck, ORDINARY, h)
            assert no_doubles(glyphs)
            assert decode(glyphs, deck, moves) == (text, None)
            replay.check(glyphs, text, None, independent_deck, ORDINARY, h)
            for index in (0, len(text) - 2):
                _, pre_read = replay.encode(text[:index], independent_deck, ORDINARY, h)
                site = WIDTH + (h + 3) % WIDTH
                wrong = pre_read[site]
                fault = glyphs.copy()
                fault[index] = wrong
                result, stop = decode(fault, deck, moves)
                assert result == text[:index] and stop == (index, wrong, site)
                replay.check(fault, result, stop, independent_deck, ORDINARY, h)
        results.append({
            "keyword": keyword, "h": h, "known_bodies": len(repeated),
            "known_characters": sum(map(len, repeated)), "faults": 2 * len(repeated),
            "distinct_read_sites": len(set("".join(repeated))),
            "transition_classes": 4, "checked_actions": len(moves),
        })
    return results


def matched_packets(bodies):
    rng = random.Random(NULL_SEED)
    histograms = [Counter(body) for body in bodies]
    for number in range(1, NULL_COUNT + 1):
        packet, attempts, changes = [], [], []
        for body, histogram in zip(bodies, histograms):
            start = body[:FIXED_START]
            for attempt in range(1, SHUFFLE_CAP + 1):
                suffix = list(body[FIXED_START:])
                rng.shuffle(suffix)
                candidate = start + tuple(suffix)
                if no_doubles(candidate[FIXED_START - 1:]):
                    break
            else:
                raise RuntimeError(f"shuffle cap in packet {number}, body {len(packet) + 1}")
            assert candidate[:FIXED_START] == start
            assert no_doubles(candidate) and Counter(candidate) == histogram
            packet.append(candidate)
            attempts.append(attempt)
            changes.append(sum(left != right for left, right in zip(candidate, body)))
        yield {
            "packet": number, "attempts": attempts, "changed_cells": changes,
            "body_digest": sha256(bytes(glyph for body in packet for glyph in body)).hexdigest(),
        }, packet


def score(packet, physical, chart, keep_text=False, body_offset=0):
    scores = []
    for keyword, h in MENU:
        deck = reset(keyword, chart)
        independent_deck = replay.reset(keyword, ALPHABET, chart)
        assert list(deck) == independent_deck
        moves = moves_for(h)
        bodies = []
        for name, glyphs, raw in zip(PANELS, packet, physical):
            text, failure = decode(glyphs, deck, moves)
            frame_length = body_offset + 1
            replay.check(raw[frame_length:], text, failure, independent_deck, ORDINARY, h)
            if keep_text and failure is None:
                back, _ = replay.encode(text, independent_deck, ORDINARY, h)
                assert (*raw[:frame_length], *back) == raw
            body = {
                "body": name, "length": len(glyphs), "legal_prefix": len(text),
                "complete": failure is None,
            }
            if failure is not None:
                index, card, site = failure
                body["stop"] = {
                    "body_index": index + body_offset, "physical_index": index + frame_length,
                    "glyph": card, "site": f"B{site - WIDTH}",
                }
            else:
                body["ordinary"] = len(text) - text.count(" ")
            if keep_text:
                body["literal"] = text
            bodies.append(body)
        complete = [body for body in bodies if body["complete"]]
        scores.append({
            "keyword": keyword, "h": h, "scores": bodies,
            "legal_prefix_total": sum(body["legal_prefix"] for body in bodies),
            "complete_bodies": len(complete),
            "ordinary": [sum(body["ordinary"] for body in complete),
                         sum(body["length"] for body in complete)] if complete else None,
        })
    return scores


def ordinary_fraction(row):
    value = row["ordinary"]
    if value is not None:
        return Fraction(*value)
    return None


def rank(observed, controls):
    present = [value for value in controls if value is not None]
    counts = {"scored_controls": len(present), "missing_controls": len(controls) - len(present)}
    if observed is not None:
        greater = sum(value > observed for value in present)
        equal = sum(value == observed for value in present)
        counts.update(greater=greater, equal=equal, less=len(present) - greater - equal)
        counts["upper_rank"] = [greater + equal + 1, len(present) + 1]
    return counts


def control_ranks(eye, null):
    for row, control_rows in zip(eye, zip(*null)):
        row["prefix_rank"] = rank(
            row["legal_prefix_total"], [other["legal_prefix_total"] for other in control_rows]
        )
        row["ordinary_rank"] = rank(ordinary_fraction(row), list(map(ordinary_fraction, control_rows)))
    return {
        "legal_prefix_total": rank(
            max(row["legal_prefix_total"] for row in eye),
            [max(row["legal_prefix_total"] for row in rows) for rows in null],
        ),
        "ordinary_fraction": rank(
            max((ordinary_fraction(row) for row in eye if row["ordinary"]), default=None),
            [max((ordinary_fraction(row) for row in rows if row["ordinary"]), default=None)
             for rows in null],
        ),
    }


def main():
    assert "## Test as fixed before running" in NOTE.read_text(encoding="utf-8")
    started = utc()
    start = perf_counter()
    plant_rows = plants()
    csv_raw, physical_raw = replay.read_physical(CSV_PATH, JSON_PATH)
    bodies = tuple(raw[1:] for raw in csv_raw)
    assert tuple(map(len, bodies)) == WIDTHS
    assert all(body[0] == 66 and no_doubles(body) for body in bodies)
    chart = tuple(sorted(set().union(*bodies)))
    assert len(chart) == J + 1
    eye = score(bodies, physical_raw, chart, keep_text=True)
    null_runs, null_scores = [], []
    for run, packet in matched_packets(bodies):
        rows = score(packet, [(raw[0], *body) for raw, body in zip(csv_raw, packet)], chart)
        null_scores.append(rows)
        run["settings"] = [{
            "keyword": row["keyword"], "h": row["h"],
            "prefix_lengths": [body["legal_prefix"] for body in row["scores"]],
            "complete_bodies": row["complete_bodies"], "ordinary": row["ordinary"],
        } for row in rows]
        null_runs.append(run)
    menu_rank = control_ranks(eye, null_scores)
    receipt = {
        "utc_start": started, "utc_end": utc(), "wall_seconds": perf_counter() - start,
        "input_sha256": {path.name: sha256(path.read_bytes()).hexdigest()
                         for path in (CSV_PATH, JSON_PATH)},
        "ordinary_alphabet": ORDINARY, "chart": chart, "frame": [raw[0] for raw in csv_raw],
        "verified_physical_trigrams": sum(map(len, physical_raw)),
        "plant_results": plant_rows, "null_seed": NULL_SEED, "null": null_runs,
        "eyes": eye, "menu_rank": menu_rank,
    }
    write_json(RESULTS / "literal.json", receipt)
    for row in eye:
        print(row["keyword"], row["h"], row["legal_prefix_total"], row["complete_bodies"],
              [(body["legal_prefix"], body.get("stop", {}).get("site")) for body in row["scores"]])
    print(menu_rank)


if __name__ == "__main__":
    main()
