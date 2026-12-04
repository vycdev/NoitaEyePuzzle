"""Replay W314's source draw streams without the generation sampler or encoder."""

import random
import time

from check import replay
from clock import BULK, OUT, SEED, frame, frame_audit, gear, gear_audit

RAW_CAP = 10_000


def rng(*parts):
    return random.Random("|".join(map(str, ("W314", SEED, *parts))))


def first_nonoverlapping(runes, numbers, length, used, random_stream):
    starts = [(rune, len(runes[rune]) - length + 1) for rune in numbers]
    total = sum(n for _, n in starts)
    for raw_draw in range(1, RAW_CAP + 1):
        index = random_stream.randrange(total)
        for rune, width in starts:
            if index < width:
                break
            index -= width
        end = index + length
        if not any(r == rune and max(lo, index) < min(hi, end) for r, lo, hi in used):
            return (rune, index, end), list(runes[rune][index:end]), raw_draw
    return None, None, RAW_CAP


def verify_cases(books, cases, stage, salt):
    bands = (gear.CALIBRATION,) * 2 if stage == "development" else gear.FRESH
    label = "D" if stage == "development" else "P"
    tickets = [f"{label}{n:02}" for n in range(1, 17)]
    rng(stage, salt, "ids").shuffle(tickets)
    used = {language: [] for language in gear.PALETTES}
    receipts = {}
    for language, book in books.items():
        for ordinal, numbers in enumerate(bands, 1):
            assigned = {}
            for kind in frame.KINDS:
                ticket = tickets.pop()
                case = cases[ticket]
                assert (case["language"], case["ordinal"], case["kind"]) == (language, ordinal, kind)
                assert tuple(case["runes"]) == tuple(numbers)
                assigned[kind] = ticket
            ticket = assigned["plant"]
            plant = cases[ticket]
            seed = (stage, salt, language, ordinal)
            key_random = rng(*seed, "key")
            phases = sorted(key_random.sample(range(17), k=4))
            delta = key_random.randrange(1, 83)
            key = [delta, phases]
            assert plant["key"] == key
            source_random = rng(*seed, "windows")
            chosen, texts, ciphers, proposals, raw_counts = [], [], [], [], []
            cap = None
            for name, length in zip(gear.BODIES, frame.PAYLOAD):
                drawn = 0
                for attempt in range(1, frame.SOURCE_DRAWS + 1):
                    window, text, count = first_nonoverlapping(
                        book, numbers, length, used[language] + chosen, source_random)
                    drawn += count
                    if window is None:
                        cap = "nonoverlap"
                        break
                    cipher = replay([text], key)[0]
                    if frame_audit.no_double(cipher):
                        chosen.append(window)
                        texts.append(text)
                        ciphers.append(cipher)
                        break
                else:
                    cap = "frame"
                proposals.append(attempt)
                raw_counts.append(drawn)
                if cap is not None:
                    assert plant["cipher"] is None
                    assert all(cases[assigned[kind]]["cipher"] is None for kind in frame.KINDS)
                    break
            if cap is None:
                assert list(map(list, chosen)) == plant["windows"]
                assert texts == plant["text"] and ciphers == plant["cipher"]
                assert proposals == plant["source_proposals"]
                used[language].extend(chosen)
            receipts[ticket] = {
                "language": language, "ordinal": ordinal, "seeded_key": key, "cap": cap,
                "source_proposals": proposals, "raw_start_draws": raw_counts,
                "windows_sha256": gear.digest(gear.dumps(chosen)),
            }
    assert not tickets
    return receipts


def main():
    began = gear.utc()
    cpu_start = time.process_time()
    books = gear_audit.independent_books()
    dev = gear.read(BULK / "development_cases.json")
    fresh = gear.read(BULK / "fresh_reveal.json")["answers"]
    source_trace = {
        "development": verify_cases(books, dev, "development", None),
        "fresh": verify_cases(books, fresh["cases"], "fresh", fresh["salt"]),
    }
    gear.write(OUT / "source_replay.json", {
        "started": began, "finished": gear.utc(), "cpu_seconds": time.process_time() - cpu_start,
        "rows": source_trace,
    })


if __name__ == "__main__":
    main()
