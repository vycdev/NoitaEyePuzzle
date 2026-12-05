"""Fresh natural-continuation swaps at equal or different three-letter states."""

from collections import Counter, defaultdict
import time

from screen import (BULK, LENGTHS, NOTE, OUT, PREFIX, ROOT, choose, data_sources, digest,
                    disjoint, pin, read, rng, score, utc, write)
from samples import counts_for
from selector import tables_for

STRATA = {"matched": 12, "unmatched": 6}


def exclusions(rows):
    used = defaultdict(lambda: defaultdict(list))
    for row in rows:
        number, start = row["root"]
        used[row["source"]][number].append((start, start + row["width"]))
    return used


def options(section, occupied, width):
    starts = [start for start in section.starts if start + width <= len(section.body)
              and start + PREFIX in section.boundaries and disjoint(start, width, occupied)]
    return [(start, section.body[start + PREFIX - 3:start + PREFIX],
             section.body[start + PREFIX:start + width]) for start in starts]


def randomized_pair(books, numbers, used, width, matched, stream):
    left, right = (options(books[n], used[n], width) for n in numbers)
    seam_count = Counter(seam for _, seam, _ in right)
    tail_count = Counter(tail for _, _, tail in right)
    combined = Counter((seam, tail) for _, seam, tail in right)

    def has_partner(row):
        _, seam, tail = row
        same_pair = combined[seam, tail]
        if matched:
            return seam_count[seam] > same_pair
        return len(right) + same_pair > seam_count[seam] + tail_count[tail]

    viable = [row for row in left if has_partner(row)]
    if not viable:
        return None
    start, seam, tail = stream.choice(viable)
    other_start, _, _ = stream.choice([row for row in right
                                        if (seam == row[1]) == matched and tail != row[2]])
    positions = [start, other_start]
    for number, a in zip(numbers, positions):
        used[number].append((a, a + width))
    return positions


def generate(books, tables, primary):
    used = exclusions(primary["rows"])
    for arm, quota in STRATA.items():
        for source, sections in books.items():
            population = range(1 if source == "tales_fi" else 26, 51)
            for width in LENGTHS:
                pool = rng("seam", "chapters", arm, source, width).sample(population, 2 * quota)
                limits = [primary["cutoffs"][lang][str(width)] for lang in ("EN", "FI")]
                for slot in range(quota):
                    pair = pool[2 * slot:2 * slot + 2]
                    stream = rng("seam", "pair", arm, source, width, slot)
                    starts = randomized_pair(sections, pair, used[source], width, arm == "matched", stream)
                    packet = {"arm": arm, "source": source, "width": width, "slot": slot,
                              "chapters": pair, "starts": starts}
                    if starts is not None:
                        texts = [sections[n].body[a:a + width] for n, a in zip(pair, starts)]
                        candidates = [[head[:PREFIX] + tail[PREFIX:] for tail in texts] for head in texts]
                        scores = [[score(text, tables) for text in row] for row in candidates]
                        packet.update(texts=candidates, scores=scores,
                                      picks=[[choose(row, limits, mode) for mode in range(2)] for row in scores])
                    yield packet


def main():
    start = time.perf_counter()
    seal = read(OUT / "primary_seal.json")
    path = BULK / "primary_scores.json.gz"
    assert pin(path) == seal["bulk"][str(path.relative_to(ROOT))]
    baseline = read(path)
    protocol = NOTE.read_text().split("### Follow-up 2", 1)[1].split("\n## Results\n", 1)[0].strip()
    freeze = {
        "utc": utc(), "primary_seal": pin(OUT / "primary_seal.json"),
        "protocol_sha256": digest(protocol.encode()),
        "code": {relative: pin(ROOT / relative) for relative in (
            "scripts/work/W403/seam.py", "scripts/work/W403/screen.py",
            "scripts/work/W403/seam_replay.py", "scripts/work/W403/replay.py")},
    }
    write(OUT / "seam_freeze.json", freeze)
    books, train, sources = data_sources()
    assert sources == seal["sources"]
    table = tables_for(counts_for(train))
    pairs = list(generate(books, table, baseline))
    output = BULK / "seam_scores.json.gz"
    write(output, pairs)
    write(OUT / "seam_seal.json", {
        "utc": utc(), "freeze": pin(OUT / "seam_freeze.json"), "pairs": len(pairs),
        "bulk": {str(output.relative_to(ROOT)): pin(output)},
        "regenerate": "python3 -B scripts/work/W403/seam.py",
        "wall_seconds": time.perf_counter() - start,
    })


if __name__ == "__main__":
    main()
