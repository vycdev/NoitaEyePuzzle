"""Generate paired legal-length and permuted-filler synthetic W148 sheets."""

from collections import Counter
import re
import sys
import time
import unicodedata

from common import (
    CASES, COPY_WIDTHS, GENERATED, LABELS, LENGTHS, LETTERS, SOURCE, TRAIN_BODIES,
    case_directory, dump, rng_for, sha,
)


def no_doubles(symbols):
    return all(a != b for a, b in zip(symbols, symbols[1:]))


def book_runes():
    body = SOURCE.read_text(encoding="utf-8").split("*** END OF", 1)[0]
    sections = re.split(r"^ +[A-ZÄÖ][^\n]* runo *$", body, flags=re.MULTILINE)[1:]
    assert len(sections) == 50
    return ["".join(c for c in unicodedata.normalize("NFC", section).upper()
                    if c in LETTERS) for section in sections]


def register_fragments(runes, numbers, namespace):
    fragments = []
    for index, (rune_number, width) in enumerate(zip(numbers, COPY_WIDTHS)):
        text = runes[rune_number - 1]
        offsets = [start for start in range(len(text) - width + 1)
                   if no_doubles(text[start:start + width])]
        start = rng_for(namespace, "source", index).choice(offsets)
        fragments.append({"rune": rune_number, "offset": start,
                          "source": text[start:start + width], "eligible": len(offsets)})
    return fragments


def choose_excluding(rng, values, forbidden):
    return rng.choice([glyph for glyph in values if glyph not in forbidden])


def draw_bursts(rng, pool, nonreserved, copy, count, filler_law):
    if not copy:
        return []
    gaps = sorted(rng.sample(range(1, len(copy)), count))
    protected = {copy[gap] for gap in gaps}
    bursts = []
    for gap in gaps:
        size = rng.randint(1, 4)
        filler_size = filler_law[size - 1]
        control, filler = [], []
        for _ in range(size):
            control.append(choose_excluding(rng, pool, control[-1:]))
        for offset in range(filler_size):
            forbidden = set(filler[-1:])
            if offset == filler_size - 1:
                forbidden.update(protected)
            filler.append(choose_excluding(rng, nonreserved, forbidden))
        bursts.append({"gap": gap, "control": control, "filler": filler})
    return bursts


def encode_carrier(rng, source, aliases, split, copy):
    picks = []
    glyphs = []
    previous = None
    for i, letter in enumerate(source):
        if copy and i == split:
            previous = copy[-1]
        options = [j for j, glyph in enumerate(aliases[letter]) if glyph != previous]
        if copy and i == split - 1:
            options = [j for j in options if aliases[letter][j] != copy[0]]
        choice = rng.choice(options)
        previous = aliases[letter][choice]
        picks.append(choice)
        glyphs.append(previous)
    return glyphs, picks


def assemble(carrier, split, copy, bursts, permutation):
    glyphs = carrier[:split]
    copy_positions = []
    event_spans = []
    starts = {event["gap"]: event_index for event_index, event in enumerate(bursts)}
    for index, glyph in enumerate(copy):
        if index in starts:
            event_index = starts[index]
            run = bursts[event_index]["control"]
            filler = bursts[permutation[event_index]]["filler"]
            start = len(glyphs)
            glyphs.extend(run)
            after_run = len(glyphs)
            glyphs.extend(filler)
            event_spans.append([start, after_run, len(glyphs)])
        copy_positions.append(len(glyphs))
        glyphs.append(glyph)
    span = [split, len(glyphs)] if copy else None
    trim = sum(len(event["control"]) + len(event["filler"]) for event in bursts)
    glyphs.extend(carrier[split:len(carrier) - trim])
    assert no_doubles(glyphs)
    return {"glyphs": glyphs, "span": span, "width": len(copy)}, copy_positions, event_spans


def make_body(length, pool, source, carrier_text, frequent, rng, burst_count, filler_law,
              extra_right=0):
    nonreserved = [glyph for glyph in LABELS if glyph not in pool]
    chart_order = nonreserved[:]
    rng.shuffle(chart_order)
    size = len(LETTERS)
    aliases = {letter: [chart_order[i], chart_order[i + size]]
               for i, letter in enumerate(LETTERS)}
    for letter, glyph in zip(frequent, chart_order[2 * size:]):
        aliases[letter].append(glyph)
    copy = [aliases[letter][0] for letter in source]
    carrier_width = length - len(copy)
    carrier_start = rng.randrange(len(carrier_text) - carrier_width + 1)
    carrier_source = carrier_text[carrier_start:carrier_start + carrier_width]
    bursts = draw_bursts(rng, pool, nonreserved, copy, burst_count, filler_law)
    trim = sum(len(burst["control"]) + len(burst["filler"]) for burst in bursts)
    right_margin = max(12, trim) if not extra_right else 12 + trim + extra_right
    split = rng.randint(12, carrier_width - right_margin) if copy else carrier_width
    carrier, alias_picks = encode_carrier(rng, carrier_source, aliases, split, copy)
    identity = list(range(len(bursts)))
    reverse = identity[::-1]
    truth = {"chart_order": chart_order, "carrier_offset": carrier_start,
             "alias_picks": alias_picks, "split": split, "bursts": bursts}
    modes = {}
    for arm, permutation in (("linked", identity), ("permuted", reverse)):
        observed, copy_positions, event_spans = assemble(carrier, split, copy, bursts, permutation)
        assert len(observed["glyphs"]) == length
        modes[arm] = observed
        truth[arm] = {"copy_positions": copy_positions, "event_spans": event_spans,
                      "permutation": permutation}
    assert Counter(modes["linked"]["glyphs"]) == Counter(modes["permuted"]["glyphs"])
    truth["trimmed_carrier"] = trim
    return modes, truth


def generate(experiment, fragment_runes, burst_count, cases=CASES, filler_law=(1, 2, 3, 4)):
    t0 = time.monotonic()
    runes = book_runes()
    fragments = register_fragments(runes, fragment_runes, experiment)
    frequencies = Counter("".join(runes[40:49]))
    frequent = sorted(LETTERS, key=lambda letter: (-frequencies[letter], LETTERS.index(letter)))[:22]
    manifest = {"source_sha256": sha(SOURCE), "fragments": fragments,
                "alias_letters": frequent, "cases": cases, "burst_count": burst_count,
                "seed": "SHA256(UTF-8 'W148/<experiment>/<arm>/<case>[/<body>]'), "
                        "or W148/<experiment>/source/<fragment index>"}
    if tuple(filler_law) != (1, 2, 3, 4):
        manifest["filler_law"] = filler_law
    file_manifest = {}
    for case in range(cases):
        pool = sorted(rng_for(experiment, "shared-pool", case).sample(LABELS, 3))
        panels = {"linked": [], "permuted": []}
        truth = []
        for body_index, length in enumerate(LENGTHS):
            copy_index = body_index // 2 if body_index < 6 else 3 if body_index >= 7 else None
            source = fragments[copy_index]["source"] if copy_index is not None else ""
            observed, keys = make_body(length, pool, source, runes[40 + body_index], frequent,
                                       rng_for(experiment, "shared-body", case, body_index), burst_count,
                                       filler_law)
            for arm, panel in panels.items():
                panel.append(observed[arm])
            truth.append({"copy_index": copy_index, **keys})
        for arm, panel in panels.items():
            for split, data in (("training", panel[:TRAIN_BODIES]), ("withheld", panel[TRAIN_BODIES:])):
                path = case_directory(experiment, split, case) / f"{arm}.json"
                dump(path, data)
                file_manifest[str(path.relative_to(GENERATED / experiment))] = sha(path)
        path = case_directory(experiment, "truth", case) / "key.json"
        dump(path, {"pool": pool, "bodies": truth})
        file_manifest[str(path.relative_to(GENERATED / experiment))] = sha(path)
    manifest["files_sha256"] = file_manifest
    dump(GENERATED / experiment / "manifest.json", manifest)
    print(f"{experiment}: {cases} pairs generated in {time.monotonic() - t0:.3f}s")


if __name__ == "__main__":
    if sys.argv[1:] != ["main"]:
        raise SystemExit("usage: generate.py main")
    generate("main", (1, 11, 21, 31), 2)
