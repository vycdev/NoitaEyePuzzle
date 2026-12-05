"""Fresh three-passage packets with linked and recombined real donor tails."""

from bisect import bisect_left
from collections import defaultdict
import math
import time

from screen import (BULK, LANGUAGE, LENGTHS, NOTE, OUT, PREFIX, ROOT, choose, data_sources,
                    digest, disjoint, pin, read, rng, score, utc, write)
from samples import counts_for
from selector import tables_for

DONOR_LENGTHS = tuple(n - PREFIX for n in LENGTHS)
SHIFTS = (0, 21, 42)
ARMS = ("linked", "recombined")
TERM_COUNTS = (tuple(n - 3 for n in LENGTHS), (37, 37, 37))


def reserve(primary, seam):
    used = {source: defaultdict(list) for source in LANGUAGE}
    for lang, by_width in primary["calibration"].items():
        for width, rows in by_width.items():
            for row in rows:
                n, start = row["loc"]
                used["epic_" + lang.lower()][n].append((start, start + int(width)))
    for row in primary["rows"]:
        n, start = row["root"]
        used[row["source"]][n].append((start, start + row["width"]))
    for row in seam:
        if row["starts"] is not None:
            for n, start in zip(row["chapters"], row["starts"]):
                used[row["source"]][n].append((start, start + row["width"]))
    return used


def placements(section, intervals, lengths, protect_opening):
    options = [
        [start for start in section.starts if start + width <= len(section.body)
         and (not protect_opening or start + PREFIX in section.boundaries)
         and disjoint(start, width, intervals)] for width in lengths
    ]
    bundles = []
    for first in options[0]:
        chosen = [first]
        for lane in (1, 2):
            end = chosen[-1] + lengths[lane - 1]
            slot = bisect_left(options[lane], end)
            if slot == len(options[lane]) or options[lane][slot] - end > 40:
                break
            chosen.append(options[lane][slot])
        if len(chosen) == 3:
            bundles.append(chosen)
    return bundles


def add_used(used, n, position):
    used[n].extend((start, start + width) for start, width in zip(position, LENGTHS))


def cut_window(books, n, positions, lengths=LENGTHS):
    return [books[n].body[start:start + width] for start, width in zip(positions, lengths)]


def packet_scores(body, tables):
    scores = [score(text, tables) for text in body]
    combined = []
    for mode, weights in enumerate(TERM_COUNTS):
        eligible = []
        for lang in range(2):
            values = [row[mode][lang] for row in scores]
            result = None if any(value is None for value in values) else (
                math.fsum(value * weight for value, weight in zip(values, weights)) / sum(weights)
            )
            eligible.append(result)
        combined.append(eligible)
    return combined, scores


def calibrate(books, table, occupied):
    calibration = {}
    cutoff = []
    for index, lang in enumerate(("EN", "FI")):
        source = "epic_" + lang.lower()
        sections = books[source]
        cal = []
        for slot in range(32):
            options = [(n, locations) for n in range(17, 26)
                       for locations in placements(sections[n], occupied[source][n], LENGTHS, True)]
            if not options:
                raise RuntimeError(f"No trio calibration location at {source}/{slot}")
            n, pos = rng("trio", "cal", lang, slot, "root").choice(options)
            add_used(occupied[source], n, pos)
            trio = cut_window(sections, n, pos)
            scalars, _ = packet_scores(trio, table)
            cal.append({"chapter": n, "starts": pos, "scores": scalars})
        calibration[lang] = cal
        cutoff.append([sorted(row["scores"][method][index] for row in cal)[3] for method in range(2)])
    return calibration, cutoff


def draw_test(books, table, occupied, cutoffs):
    all_rows = []
    for source, sections in books.items():
        band = range(1 if source == "tales_fi" else 26, 51)
        options = {n: placements(sections[n], occupied[source][n], LENGTHS, True) for n in band}
        nrs = rng("trio", "test", source, "sections").sample([n for n in options if options[n]], 16)
        roots = []
        for slot, n in enumerate(nrs):
            pos = rng("trio", "test", source, slot, "root").choice(options[n])
            add_used(occupied[source], n, pos)
            roots.append(pos)
        for slot, (n, pos) in enumerate(zip(nrs, roots)):
            trio = cut_window(sections, n, pos)
            donor = nrs[(slot + 1) % len(nrs)]
            donor_placements = placements(sections[donor], occupied[source][donor], DONOR_LENGTHS, False)
            pool = {}
            for at in donor_placements:
                tails = tuple(cut_window(sections, donor, at, DONOR_LENGTHS))
                if all(tail != original[PREFIX:] for tail, original in zip(tails, trio)):
                    pool.setdefault(tails, at)
            truth, body_scores = packet_scores(trio, table)
            row = {"source": source, "slot": slot, "chapter": n, "starts": pos, "text": trio,
                   "clean": truth, "clean_lanes": body_scores, "donor": donor, "pool": len(pool),
                   "status": "complete", "menus": {}}
            if len(pool) < 64:
                row["status"] = "unavailable"
            else:
                linked = rng("trio", "test", source, slot, "donor").sample(list(pool), 64)
                row["donor_starts"] = [pool[tails] for tails in linked]
                recombined = [tuple(linked[(slot + shift) % 64][lane]
                                    for lane, shift in enumerate(SHIFTS)) for slot in range(64)]
                for arm, choices in zip(ARMS, (linked, recombined)):
                    bodies = [[original[:PREFIX] + tail for original, tail in zip(trio, tails)]
                              for tails in choices]
                    scored = [packet_scores(item, table) for item in bodies]
                    scores = [values[0] for values in scored]
                    row["menus"][arm] = {"offers": bodies, "scores": scores,
                                         "lanes": [values[1] for values in scored],
                                         "selected": [choose(scores, cutoffs, mode) for mode in range(2)]}
            all_rows.append(row)
    return all_rows


def main():
    start = time.perf_counter()
    links = {"primary_scores.json.gz": read(OUT / "primary_seal.json"),
             "seam_scores.json.gz": read(OUT / "seam_seal.json")}
    for file, receipt in links.items():
        path = BULK / file
        assert pin(path) == receipt["bulk"][str(path.relative_to(ROOT))]
    protocol = NOTE.read_text().split("### Follow-up 5", 1)[1].split("\n## Results\n", 1)[0].strip()
    freeze_path = OUT / "trios_freeze.json"
    write(freeze_path, {
        "utc": utc(), "primary_seal": pin(OUT / "primary_seal.json"), "seam_seal": pin(OUT / "seam_seal.json"),
        "protocol_sha256": digest(protocol.encode()),
        "code": {relative: pin(ROOT / relative) for relative in (
            "scripts/work/W403/trios.py", "scripts/work/W403/trios_replay.py",
            "scripts/work/W403/screen.py", "scripts/work/W403/replay.py")},
    })
    previous = read(BULK / "primary_scores.json.gz")
    seam = read(BULK / "seam_scores.json.gz")
    books, train, sources = data_sources()
    assert sources == links["primary_scores.json.gz"]["sources"]
    model = tables_for(counts_for(train))
    exclusion = reserve(previous, seam)
    cal, cut = calibrate(books, model, exclusion)
    actual = draw_test(books, model, exclusion, cut)
    packet = BULK / "trios_scores.json.gz"
    write(packet, {"calibration": cal, "cutoffs": cut, "rows": actual})
    write(OUT / "trios_seal.json", {
        "utc": utc(), "freeze": pin(freeze_path), "n": len(actual),
        "bulk": {str(packet.relative_to(ROOT)): pin(packet)},
        "regenerate": "python3 -B scripts/work/W403/trios.py",
        "wall_seconds": time.perf_counter() - start,
    })


if __name__ == "__main__":
    main()
