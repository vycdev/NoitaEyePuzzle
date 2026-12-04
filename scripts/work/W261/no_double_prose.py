"""Pair supplied tied-route prose with word-shuffled, no-double controls."""

from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
from random import Random
import re
import signal
from time import perf_counter

import replay
from trial import (
    BULK, KEYS, LENGTHS, PANELS, RESULT, RUN_CAP, SEED, Setting, allowed_count, count_doubles,
    decode, pin, protocol_digest, route, utc, write,
)

WORD = re.compile(r"[A-ZÅÄÖ]+")
PLANT_ATTEMPTS = 4_096
SHUFFLE_ATTEMPTS = 512
MASTER_SEED = SEED + 100_000
SETTINGS = (
    Setting(KEYS[0], "tied", 1, False), Setting(KEYS[0], "tied", 2, True),
    Setting(KEYS[1], "tied", 1, True), Setting(KEYS[1], "tied", 2, False),
)

FIRST_EN = (
    ("AT DAWN", "AT NOON", "AT FIRST LIGHT", "AFTER SUNSET", "JUST BEFORE DARK", "THE NEXT MORNING",
     "AT THE END OF THE DAY", "A FEW HOURS LATER"),
    ("THE CARETAKER", "THE TWO FRIENDS", "THE VISITOR", "THE CHILDREN", "THE NEW TEACHER",
     "THE MESSENGER", "THE WATCHMAN", "THE YOUNG GUIDE"),
    ("FOUND", "COPIED", "LOOKED FOR", "TALKED ABOUT", "CHECKED", "TOOK A LOOK AT", "PICKED UP", "DISCOVERED"),
    ("THE MAP", "THE OLD MAP", "THE MAP OF THE VALLEY", "THE LIST OF NAMES", "THE LAST PAGE",
     "THE HANDWRITTEN LETTER", "THE NOTE", "THE LITTLE DIARY"),
    ("BY THE DOOR", "NEAR THE STATION", "IN THE WAITING ROOM", "ON THE PORCH", "BY THE LAKE",
     "IN THE CABIN", "ON THE OLD BRIDGE", "BESIDE THE STAIRCASE"),
)
SECOND_EN = (
    ("AFTERWARD THEY", "THEN THEY", "A LITTLE LATER THEY", "BEFORE LEAVING THEY"),
    ("LEFT", "PUT", "STORED", "SET"),
    ("IT", "THE COPY", "A NOTE", "THE PAPER", "A SMALL ENVELOPE", "THE ENTIRE FILE", "A COPY OF THE LETTER"),
    ("WITH THE PORTER", "BY THE GATE", "IN A DRY PLACE", "BESIDE THE DOOR", "ON THE SHELF",
     "ON THE KITCHEN TABLE", "NEAR THE BACK WINDOW", "IN ONE OF THE DRAWERS"),
)
FIRST_FI = (
    ("AAMULLA", "ILTAPÄIVÄLLÄ", "ILLALLA", "YÖLLÄ", "ENNEN PIMEÄÄ", "PÄIVÄN VALJETESSA",
     "HETI AAMUSTA", "MUUTAMAA TUNTIA MYÖHEMMIN"),
    ("VAHTIMESTARI", "VIERAS", "TUTKIJA", "LÄHETTI", "PÄIVYSTÄJÄ", "KULKIJA", "RETKEN OPAS", "NUORI OPETTAJA"),
    ("LÖYSI", "LUKI", "KOPIOI", "TARKISTI", "KATSOI", "TOI", "NÄYTTI", "PANI MERKILLE"),
    ("KARTAN", "VANHAN KARTAN", "UUDEN REITTIKARTAN", "KIRJEEN", "PIENEN MUISTIKIRJAN",
     "RETKEN SUUNNITELMAN", "NIMILISTAN", "VIESTIN"),
    ("OVELLA", "RANNASSA", "ASEMALLA", "TERASSILLA", "SILLAN LUONA", "VARTIJAN HUONEESSA",
     "VANHASSA TUVASSA", "ULKONA"),
)
SECOND_FI = (
    ("SITTEN HÄN", "HETKEÄ MYÖHEMMIN HÄN", "ENNEN LÄHTÖÄ HÄN", "SEN JÄLKEEN HÄN"),
    ("JÄTTI", "VEI", "SIIRSI", "TOI"),
    ("SEN", "PAPERIN", "KOPION", "MUISTIKIRJAN", "VANHAN KARTAN", "KIRJEEN", "VIESTIN"),
    ("PÖYDÄLLE", "PÖYTÄLAATIKKOON", "LAUKKUUN", "TUPAAN", "ODOTUSHUONEESEEN", "VARTIJALLE",
     "KIRJASTOON", "OVEN VIEREEN"),
)


def sentences(parts):
    return [" ".join(words) + "." for words in product(*parts)]


def sentences_by_length(parts):
    by_length = defaultdict(list)
    for text in sentences(parts):
        by_length[len(text)].append(text)
    return by_length


def word_layout(text):
    spans = list(WORD.finditer(text))
    words = [span.group() for span in spans]
    buckets = defaultdict(list)
    for i, word in enumerate(words):
        buckets[len(word)].append(i)
    return spans, words, tuple(buckets.values())


def shuffled_text(text, spans, words, buckets, rng):
    replacement = list(words)
    for indices in buckets:
        candidate = [words[i] for i in indices]
        rng.shuffle(candidate)
        for i, word in zip(indices, candidate):
            replacement[i] = word
    moved = sum(original != shuffled for original, shuffled in zip(words, replacement))
    if 2 * moved < len(words):
        return None, moved
    result = list(text)
    for span, word in zip(spans, replacement):
        result[span.start():span.end()] = word
    return "".join(result), moved


def no_doubles(text, edges):
    return all(text[i] != text[j] for i, j in edges)


def make_pair(length, first, second, setting, rng):
    first = [text for text in first if length - len(text) - 1 in second]
    assert first
    order = route(length, setting.passes, setting.arm)
    edges = list(zip(order, order[1:]))
    positive_no_doubles = 0
    movement_possible = 0
    failed_shuffles = 0
    for proposal in range(1, PLANT_ATTEMPTS + 1):
        prefix = rng.choice(first)
        plain = prefix + " " + rng.choice(second[length - len(prefix) - 1])
        assert len(plain) == length
        if not no_doubles(plain, edges):
            continue
        positive_no_doubles += 1
        spans, words, buckets = word_layout(plain)
        max_moved = sum(
            min(len(group), 2 * (len(group) - max(Counter(words[i] for i in group).values())))
            for group in buckets
        )
        movement_possible += 2 * max_moved >= len(words)
        for negative_draw in range(1, SHUFFLE_ATTEMPTS + 1):
            scramble, moved = shuffled_text(plain, spans, words, buckets, rng)
            if scramble is not None and no_doubles(scramble, edges):
                return plain, scramble, {
                    "positive_proposals": proposal, "positive_no_double_proposals": positive_no_doubles,
                    "positive_proposals_with_movement_possible": movement_possible,
                    "failed_word_shuffles": failed_shuffles,
                    "word_shuffle_attempts_for_accepted_prose": negative_draw,
                    "changed_words": moved, "total_words": len(words),
                }
            failed_shuffles += 1
    return None, None, {
        "positive_proposals": PLANT_ATTEMPTS, "positive_no_double_proposals": positive_no_doubles,
        "positive_proposals_with_movement_possible": movement_possible, "failed_word_shuffles": failed_shuffles,
    }


def encode(text, setting, chart, frame):
    return replay.encrypt(text, chart, setting.key, setting.mixed, setting.passes, setting.arm, frame)


def verify_pair(plain, scramble, setting, chart, frame):
    plain_cipher = encode(plain, setting, chart, frame)
    scrambled_cipher = encode(scramble, setting, chart, frame)
    assert count_doubles(plain_cipher[1:]) == count_doubles(scrambled_cipher[1:]) == 0
    assert Counter(plain_cipher) == Counter(scrambled_cipher)
    assert decode(plain_cipher, setting, chart) == plain
    assert decode(scrambled_cipher, setting, chart) == scramble
    assert Counter(WORD.findall(plain)) == Counter(WORD.findall(scramble))
    assert [span.span() for span in WORD.finditer(plain)] == [span.span() for span in WORD.finditer(scramble)]
    assert WORD.sub("", plain) == WORD.sub("", scramble)
    ordinary = Setting(setting.key, "distinct", setting.pass_count, setting.mixed)
    distinct_text = decode(plain_cipher, ordinary, chart)
    return distinct_text, plain_cipher, scrambled_cipher


def main():
    signal.alarm(RUN_CAP)
    started_utc, started = utc(), perf_counter()
    rng = Random(MASTER_SEED)
    sources = (
        (sentences(FIRST_EN), sentences_by_length(SECOND_EN)),
        (sentences(FIRST_FI), sentences_by_length(SECOND_FI)),
    )
    plants, receipts = [], []
    chart = tuple(range(83))
    for number, setting in enumerate(SETTINGS):
        seed = rng.getrandbits(64)
        packet_rng = Random(seed)
        exact, scrambled, ordinary, rows = [], [], [], []
        packet_cipher, negative_cipher = [], []
        for panel, length in enumerate(LENGTHS):
            language = (number + panel) % 2
            first, second = sources[language]
            plain, scramble, counts = make_pair(length, first, second, setting, packet_rng)
            row = {"panel": PANELS[panel], "length": length, "language": ("EN", "FI")[language], **counts}
            if plain is None:
                rows.append({**row, "status": "cap"})
                continue
            frame = 100 + (number * len(PANELS) + panel) % 25
            distinct_text, positive_row, negative_row = verify_pair(plain, scramble, setting, chart, frame)
            exact.append(plain)
            scrambled.append(scramble)
            ordinary.append(distinct_text)
            packet_cipher.append(positive_row)
            negative_cipher.append(negative_row)
            rows.append({**row, "status": "matched",
                         "ordinary_character_agreement": sum(a == b for a, b in zip(plain, distinct_text))})
        assert allowed_count(exact) == allowed_count(scrambled) == allowed_count(ordinary)
        receipts.append({"setting": setting.label, "seed": seed, "bodies": rows,
                         "prose_cells_in_each_arm": allowed_count(exact)})
        plants.append({"setting": setting.label, "panels": [row["panel"] for row in rows if row["status"] == "matched"],
                       "positive": exact, "word_shuffle": scrambled,
                       "distinct_column": ordinary, "positive_framed": packet_cipher,
                       "word_shuffle_framed": negative_cipher})

    receipt = write(RESULT / "no_double_prose.json", {
        "start_utc": started_utc, "end_utc": utc(), "wall_seconds": perf_counter() - started,
        "script": pin(Path(__file__)), "command": "python3 -B scripts/work/W261/no_double_prose.py",
        "protocol_sha256": protocol_digest(
            "### Follow-up 3 — Bilingual prose and matched scrambled words with no doubles",
            "### Follow-up 4 — W004 indicator framing",
        ),
        "master_seed": MASTER_SEED, "packets": receipts,
        "output": write(BULK / "no_double_prose_outputs.json", plants),
    })
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
