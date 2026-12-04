"""Use nine disjoint source excerpts per packet without selecting on grades."""

from collections import Counter, defaultdict
from itertools import accumulate
import random
import time

from audit import LABELS, all_cuts, english_tokens, group, independent_score, intervals, load, training_profiles
from gradation import ARMS, RESULTS, utc, write
from prose import SETTINGS, permute
from replay import physical_tokens
from sweep import ALL, RuneIndex


RUNES = range(26, 50)
WIDTHS = (115,) + (114,) * 8
COUNT = 32


def build_layout(sources):
    base = load(RESULTS / "test.json")["layout"]
    initial = [{r: bytearray(len(source[r])) for r in RUNES} for source in sources]
    for rune, fi, en in base:
        for mask, (a, b) in zip(initial, (fi, en)):
            mask[rune][a:b] = b"\x01" * (b - a)
    available = []
    for source, mask in zip(sources, initial):
        grids = {}
        for width in set(WIDTHS):
            grids[width] = defaultdict(list)
            for rune, a, b in intervals({r: source[r] for r in RUNES}, width):
                if 1 not in mask[rune][a:b]:
                    grids[width][rune].append((a, b))
        available.append(grids)

    best = []
    for attempt in range(64):
        rng = random.Random(207061 + attempt)
        used = [{r: bytearray(bits) for r, bits in book.items()} for book in initial]
        packets = []
        for _ in range(COUNT):
            runes = list(RUNES)
            packet = []
            for width in WIDTHS:
                options = {}
                for rune in runes:
                    windows = [[(a, b) for a, b in grids[width][rune] if 1 not in book[rune][a:b]]
                               for grids, book in zip(available, used)]
                    if all(windows):
                        options[rune] = windows
                if not options:
                    break
                rune = rng.choice(list(options))
                runes.remove(rune)
                bounds = [rng.choice(arm) for arm in options[rune]]
                packet.append([rune, *bounds])
                for book, (a, b) in zip(used, bounds):
                    book[rune][a:b] = b"\x01" * (b - a)
            if len(packet) != len(WIDTHS):
                break
            packets.append(packet)
        if len(packets) == COUNT:
            return packets, attempt + 1
        if len(packets) > len(best):
            best = packets
    return best, 64


def replay_layout(packets, sources):
    seen = [set(), set()]
    for rune, a, b in load(RESULTS / "test.json")["layout"]:
        for book, source, bounds in zip(seen, sources, (a, b)):
            book.update((row[1], row[2]) for row in source[rune][slice(*bounds)])
    read = []
    offsets = [{r: list(accumulate((len(x[-1]) for x in src[r]), initial=0))
                for r in RUNES} for src in sources]
    for excerpts in packets:
        assert len({rune for rune, *_ in excerpts}) == len(WIDTHS)
        arms = [[], []]
        excerpt_at = [[], []]
        for i, (width, (rune, *cut)) in enumerate(zip(WIDTHS, excerpts)):
            for position, (book, src, coords, (a, b)) in enumerate(zip(seen, sources, offsets, cut)):
                assert coords[rune][b] - coords[rune][a] == width
                tokens = src[rune][a:b]
                locations = {(word[1], word[2]) for word in tokens}
                assert not book & locations
                book.update(locations)
                arms[position].extend(row[-1] for row in tokens)
                excerpt_at[position].extend([i] * len(tokens))
        assert all(sum(map(len, arm)) == 1027 for arm in arms)
        read.append((arms, excerpt_at))
    return read


def check_pool(fi, widths, licenses):
    corpus = [row for rune in RUNES for row in fi[rune]]
    index = RuneIndex(corpus, widths)
    finds = set()
    cross = set()
    for alt, strong, weak, _, a, b, _, _, role in index.witnesses:
        _, side, _ = all_cuts(strong[-1])[1]
        if (side, LABELS.index(alt), role) in licenses:
            finds.add((alt, a, b))
            if strong[0] != weak[0]:
                cross.add((alt, a, b))
    return sorted(finds), sorted(cross)

def run():
    started = utc()
    begin = time.monotonic()
    _, fi_records = physical_tokens()
    books = [group(fi_records), group(english_tokens())]
    layout, draws = build_layout(books)
    material = replay_layout(layout, books)
    result = {"started_utc": started, "layout": layout, "draws": draws, "sample_size": len(layout),
              "settings": {}}
    for widths, policy in SETTINGS:
        licenses = training_profiles(fi_records, widths) if policy == "learned" else ALL
        edges, cross = check_pool(books[0], widths, licenses)
        outcomes = defaultdict(Counter)
        alt_coverage = defaultdict(Counter)
        selected = []
        for i, ((fi, en), (fi_sites, _)) in enumerate(material):
            authentic, _, family = independent_score(fi, licenses, widths, check_pairs=True)
            arms = {"finnish": authentic, "english": independent_score(en, licenses, widths, check_pairs=True)[0]}
            mobility = {}
            for delta, mode in enumerate(("ending", "grade")):
                transformed, mobility[mode] = permute(fi, mode, 2076102 + 2 * i + delta, family)
                arms[mode] = independent_score(transformed, licenses, widths, check_pairs=True)[0]
            row = {}
            for arm in ARMS:
                opportunity, hits = arms[arm]["opportunities"], arms[arm]["hits"]
                outcomes[arm]["abstain" if opportunity < 5 else ("pass" if hits else "fail")] += 1
                outcomes[arm]["opportunities"] += opportunity
                outcomes[arm]["hits"] += hits
                for index, (n, h) in enumerate(arms[arm]["alternations"]):
                    alt_coverage[arm, index]["opportunities"] += n
                    alt_coverage[arm, index]["hits"] += h
                    alt_coverage[arm, index]["covered_packets"] += n > 0
                row[arm] = [opportunity, hits]
            witnesses = []
            for alt, _, a, b, left, right, role in authentic["witnesses"]:
                witness = [alt, fi[a], fi[b], fi_sites[a], fi_sites[b], left, right, role]
                witnesses.append(witness)
            selected.append({"scores": row, "mobility": mobility, "witnesses": witnesses})
        result["settings"][f"{widths[0]}/{widths[1]} {policy}"] = {
            "outcomes": outcomes, "alternations": [[*key, value] for key, value in sorted(alt_coverage.items())],
            "pool_edges": edges, "pool_edges_with_cross_rune_closest_witness": cross, "packets": selected,
        }
        print(widths, policy, len(layout), len(edges), outcomes, flush=True)
    result["finished_utc"] = utc()
    result["seconds"] = round(time.monotonic() - begin, 4)
    write(RESULTS / "dispersed.json", result)


if __name__ == "__main__":
    run()
