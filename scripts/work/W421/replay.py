"""Rebuild W421 sources, draws, decisions and paired statistics independently."""

from collections import Counter, defaultdict
from itertools import groupby
import math
import random
import time
import unicodedata

from protocol import (
    ARMS, BULK, EPS, METHODS, OUT, PHASES, QUOTA, ROOT, SOURCE_PATHS, digest,
    phase_path, pins, read, utc, verify, verify_freeze, write,
)

ALPHABETS = {"epic_en": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
             "epic_fi": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"}


def parse():
    books = {}
    for source, relative in SOURCE_PATHS.items():
        lines = (ROOT / relative).read_bytes().decode("utf-8-sig").splitlines()
        if source == "epic_en":
            end = lines.index("EPILOGUE")
            bounds = [i for i, line in enumerate(lines[:end])
                      if line.rstrip().startswith("RUNE ") and line.rstrip().endswith(".")]
            starts = [i + 2 for i in bounds]
        elif source == "epic_fi":
            end = next(i for i, line in enumerate(lines) if line.startswith("*** END OF THE PROJECT GUTENBERG"))
            bounds = []
            for i, line in enumerate(lines[:end]):
                mark = line.split()
                indent = len(line) - len(line.lstrip(" "))
                if 2 <= indent <= 4 and len(mark) == 2 and mark[-1] == "runo" and mark[0].istitle():
                    bounds.append(i)
            starts = [i + 1 for i in bounds]
        else:
            end = next(i for i, line in enumerate(lines) if line.startswith("End of Project Gutenberg's "))
            bounds = [lines.index(f"{n}.", 0, end) for n in range(1, 51)]
            starts = []
            for i in bounds:
                i += 1
                while not lines[i].strip():
                    i += 1
                while lines[i].strip():
                    i += 1
                starts.append(i)
        assert len(bounds) == len(starts) == 50 and sorted(bounds) == bounds
        book = {}
        for n, (lo, hi) in enumerate(zip(starts, bounds[1:] + [end]), 1):
            body = unicodedata.normalize("NFC", "\n".join(lines[lo:hi]))
            upper = unicodedata.normalize("NFC", body.upper())
            book[n] = ["".join(run) for is_letter, run in groupby(
                upper, lambda c: unicodedata.category(c).startswith("L")
            ) if is_letter]
        books[source] = book
    return books


def shape(tokens):
    lengths = Counter(map(len, tokens))
    return lengths[1], lengths[2], lengths[3], sum(lengths[i] for i in range(4, 9)), sum(
        count for size, count in lengths.items() if size >= 9
    )


def rng(*parts):
    return random.Random("20261205:W421:" + ":".join(map(str, parts)))


def replay_enrollment(book, phase, source):
    geometry, donor_groups = {}, defaultdict(list)
    for section in PHASES[phase]:
        tokens = book[section]
        for cut in range(len(tokens) - 19):
            tail = tokens[cut:cut + 20]
            tail_shape = (tail[0][0], shape(tail))
            donor_groups[section, tail_shape].append((cut, "".join(tail)))
            if cut >= 12:
                opening = tokens[cut - 12:cut]
                letters = "".join(opening)
                key = (letters[-3:], shape(opening), tail_shape)
                geometry[section, cut - 12] = (key, letters, "".join(tail))
    visit = list(geometry)
    rng("enroll", phase, source).shuffle(visit)
    grouped = defaultdict(list)
    for index, place in enumerate(visit):
        grouped[geometry[place][0]].append(index)
    taken = defaultdict(set)
    selected = []

    def available(place):
        section, index = place
        return taken[section].isdisjoint(range(index, index + 32))

    def donor(place, key, banned):
        section, index = place
        forbidden = taken[section] | set(range(index, index + 32))
        viable = [(cut, flat) for cut, flat in donor_groups[section, key[-1]]
                  if flat not in banned and forbidden.isdisjoint(range(cut, cut + 20))]
        return min(viable, default=None, key=lambda x: (abs(x[0] - index - 12), x[0]))

    for need_alternatives in (True, False):
        for i, a in enumerate(visit):
            if not available(a):
                continue
            key, opening, tail = geometry[a]
            for j in grouped[key]:
                b = visit[j]
                _, opening_b, tail_b = geometry[b]
                if i >= j or a[0] == b[0] or opening == opening_b or tail == tail_b or not available(b):
                    continue
                forbidden = {tail, tail_b}
                first = donor(a, key, forbidden)
                second = donor(b, key, forbidden | ({first[1]} if first else set()))
                donors = [[a[0], first[0]], [b[0], second[0]]] if first and second else None
                if need_alternatives and donors is None:
                    continue
                selected.append(([list(a), list(b)], donors))
                for n, start in (a, b):
                    taken[n].update(range(start, start + 32))
                if donors:
                    for n, start in donors:
                        taken[n].update(range(start, start + 20))
                break
            if len(selected) == 24:
                return selected
    return selected


def replay_offers(book, phase, source, slot, places, donors):
    originals = [book[n][start:start + 32] for n, start in places]
    openers = [row[:12] for row in originals]
    tails = [row[12:] for row in originals]
    assert shape(openers[0]) == shape(openers[1])
    seam = ["".join(h)[-3:] for h in openers]
    assert seam[0] == seam[1]
    assert tails[0][0][0] == tails[1][0][0]
    assert shape(tails[0]) == shape(tails[1])
    banned = {"".join(row) for row in tails}
    scrambled = []
    for j, tail in enumerate(tails):
        prefix = next(i for i in range(1, 4) if len("".join(tail[:i])) >= 3)
        randomizer = rng("shuffle", phase, source, slot, j)
        for _ in range(128):
            remainder = tail[prefix:]
            randomizer.shuffle(remainder)
            made = tail[:prefix] + remainder
            spelling = "".join(made)
            if spelling not in banned:
                assert Counter(made) == Counter(tail) and spelling[:3] == "".join(tail)[:3]
                scrambled.append(made)
                banned.add(spelling)
                break
    donor_tails = [book[n][start:start + 20] for n, start in donors] if donors else None
    by_arm = (tails, scrambled if len(scrambled) == 2 else None, donor_tails)
    offers, order = {}, {}
    for arm, pair in zip(ARMS, by_arm):
        offers[arm] = None
        if pair is not None:
            assert all(shape(tail) == shape(tails[0]) and tail[0][0] == tails[0][0][0] for tail in pair)
            reverse = rng("order", phase, source, slot, arm).randrange(2) == 0
            order[arm] = [1, 0] if reverse else [0, 1]
            offers[arm] = [pair[i] for i in order[arm]]
    return openers, offers, order


def lexical_sets(text, method):
    if method == "word":
        return frozenset(text)
    return frozenset(word[:4] for word in text if word[3:4])


def make_models(books):
    lexical, tetra = {}, {}
    for source, book in books.items():
        documents = list(book.values())[:16]
        lexical[source] = {}
        for method in ("word", "prefix4"):
            sets = [lexical_sets(doc, method) for doc in documents]
            lexical[source][method] = dict(Counter(key for types in sets for key in types))
        if source in ALPHABETS:
            alphabet = set(ALPHABETS[source])
            grams, prefixes = Counter(), Counter()
            for doc in documents:
                text = "".join(c for token in doc for c in token if c in alphabet)
                for i in range(len(text) - 3):
                    grams[text[i:i + 4]] += 1
                    prefixes[text[i:i + 3]] += 1
            tetra[source] = (alphabet, grams, prefixes)
    return lexical, tetra


def value(head, tail, model, method):
    if method == "w403":
        abc, grams, prefixes = model
        text = "".join(c for token in head + tail for c in token if c in abc)
        scores = [
            math.log((grams[text[i:i + 4]] + 1) / (prefixes[text[i:i + 3]] + len(abc)))
            for i in range(len(text) - 3)
        ]
        return math.fsum(scores) / len(scores)
    counts = defaultdict(lambda: [0, 0])
    for side, piece in enumerate((head, tail)):
        for word in lexical_sets(piece, method):
            counts[word][side] += 1
    weighted = [(sum(indicator), math.log(17 / (model.get(word, 0) + 1)) + 1)
                for word, indicator in counts.items()]
    denom = math.fsum(w for _, w in weighted)
    return math.fsum(w for times, w in weighted if times == 2) / denom if denom else 0


def maxima(values):
    top = max(values)
    return [i for i, candidate in enumerate(values) if abs(top - candidate) <= EPS]


def flipped_tail(wins, possible):
    return sum(math.comb(possible, i) for i in range(wins, possible + 1)) / (2 ** possible)


def collect(rows, cutoffs):
    aggregate = {}
    for phase in PHASES:
        aggregate[phase] = {}
        for source in SOURCE_PATHS:
            group = [r for r in rows[phase] if r["source"] == source]
            aggregate[phase][source] = {}
            for method in METHODS:
                result = Counter()
                valid_states = Counter()
                controls = {arm: Counter() for arm in ARMS[1:]}
                cutoff = cutoffs[source][method]
                for row in group:
                    col = row["true_col"]
                    arms = row["replay"][method]
                    natural = arms["natural"]
                    a, b = natural["picks"]
                    result["both_rows_true"] += a == [col] and b == [1 - col]
                    result["both_rows_crossed"] += a == [1 - col] and b == [col]
                    result["row_ties"] += (len(a) != 1) + (len(b) != 1)
                    result["joint_true"] += natural["winners"] == [col]
                    result["joint_crossed"] += natural["winners"] == [1 - col]
                    result["joint_tie"] += len(natural["winners"]) == 2
                    if cutoff is not None:
                        result["authentic_accept"] += natural["means"][col] >= cutoff - EPS
                        result["crossed_accept"] += natural["means"][1 - col] >= cutoff - EPS
                    for arm, counter in controls.items():
                        candidate = arms[arm]
                        if candidate is not None:
                            counter["available"] += 1
                            counter["joint_tie"] += len(candidate["winners"]) == 2
                            counter["row_ties"] += sum(len(x) == 2 for x in candidate["picks"])
                            if cutoff is not None:
                                counter["accept"] += max(candidate["means"]) >= cutoff - EPS
                    if arms["word_order"] is not None:
                        reorder = row["order"]["word_order"].index(0)
                        different = any(
                            abs(natural["matrix"][i][col ^ j]
                                - arms["word_order"]["matrix"][i][reorder ^ j]) > EPS
                            for i in range(2) for j in range(2)
                        )
                        valid_states["word_order_same_matrix"] += not different
                result["pairs"] = len(group)
                flippable = result["both_rows_true"] + result["both_rows_crossed"]
                result["opposite_strict_preferences"] = flippable
                result["orientation_tail"] = flipped_tail(result["both_rows_true"], flippable)
                aggregate[phase][source][method] = dict(result, **valid_states, controls={
                    arm: dict(counter, accept=counter["accept"] if cutoff is not None else None)
                    for arm, counter in controls.items()
                })
    return aggregate


def main():
    start = time.perf_counter()
    verify_freeze()
    input_seal = read(OUT / "input_seal.json")
    score_seal = read(OUT / "score_seal.json")
    decision_seal = read(OUT / "decision_seal.json")
    for record in (input_seal, score_seal, decision_seal):
        verify(record["bulk"])
    for record, field in ((input_seal, "freeze"), (score_seal, "input_seal"),
                          (decision_seal, "score_seal")):
        verify(record[field])
    books = parse()
    lexical, tetra = make_models(books)
    assert lexical == read(BULK / "document_frequencies.json.gz")
    assert {("EN" if source == "epic_en" else "FI"): sum(grams.values())
            for source, (_, grams, _) in tetra.items()} == score_seal["w403_training_terms"]
    training = read(BULK / "training.json.gz")
    for source, book in books.items():
        assert list(book.values())[:16] == training[source]
        assert {str(n): [len(seq), digest(" ".join(seq).encode())] for n, seq in book.items()
                } == input_seal["section_words"][source]
    audited = {}
    max_error, fields = 0.0, Counter()
    for phase in PHASES:
        menus, truths, scores = (read(phase_path(phase, content)) for content in ("menus", "truth", "scores"))
        assert len(menus) == len(truths) == len(scores)
        audited[phase] = []
        expected = {source: replay_enrollment(book, phase, source) for source, book in books.items()}
        assert len(menus) == sum(map(len, expected.values()))
        for menu, truth, score in zip(menus, truths, scores):
            uid, source = menu["id"], menu["source"]
            slot = int(uid.rsplit("/", 1)[1])
            assert uid == truth["id"] == score["id"] == f"{phase}/{source}/{slot:02d}"
            places, donors = expected[source][slot]
            assert truth["roots"] == places and truth["donors"] == donors
            heads, offers, order = replay_offers(books[source], phase, source, slot, places, donors)
            assert menu["openers"] == heads and menu["offers"] == offers and truth["column_order"] == order
            group = "epic_en" if source == "epic_en" else "epic_fi"
            replay = {method: {} for method in METHODS}
            true_col = order["natural"].index(0)
            for arm, tails in offers.items():
                for method in METHODS:
                    if tails is None:
                        assert score["arms"][arm] is None
                        replay[method][arm] = None
                        continue
                    model = tetra[group] if method == "w403" else lexical[source][method]
                    matrix = [[value(h, t, model, method) for t in tails] for h in heads]
                    picked = list(map(maxima, matrix))
                    means = [math.fsum((matrix[0][j], matrix[1][1 - j])) / 2 for j in range(2)]
                    winners = maxima(means)
                    old = score["arms"][arm][method]
                    errors = [abs(x - y) for a, b in zip(matrix, old["matrix"]) for x, y in zip(a, b)]
                    max_error = max(max_error, *errors)
                    assert max(errors) < 1e-14 and old["row_picks"] == picked and old["assignments"] == winners
                    assert abs(old["best"] - max(means)) < 1e-14
                    assert all(abs(a - b) < 1e-14 for a, b in zip(old["assignment_means"], means))
                    fields["cells"] += 4
                    fields["menus_by_method"] += 1
                    replay[method][arm] = {"picks": picked, "winners": winners, "means": means, "matrix": matrix}
            audited[phase].append({"id": uid, "source": source, "true_col": true_col, "replay": replay,
                                   "order": order})
    cutoffs = {}
    locked = decision_seal["cutoffs"]
    for source in SOURCE_PATHS:
        cutoffs[source] = {}
        for method in METHODS:
            values = [entry["replay"][method]["natural"]["means"][entry["true_col"]]
                      for entry in audited["development"] if entry["source"] == source]
            cutoff = sorted(values)[math.ceil(len(values) / 4) - 1] if len(values) == QUOTA else None
            cutoffs[source][method] = cutoff
            assert (cutoff is None and locked[source][method] is None
                    or abs(cutoff - locked[source][method]) < 1e-14)
    for row, decision in zip(audited["validation"], read(phase_path("validation", "decisions"))):
        assert row["id"] == decision["id"] and row["source"] == decision["source"]
        for method, scored in row["replay"].items():
            cutoff = cutoffs[row["source"]][method]
            for arm, metrics in scored.items():
                if metrics is None:
                    assert decision["arms"][arm] is None
                    continue
                old = decision["arms"][arm][method]
                checks = [x >= cutoff - EPS for x in metrics["means"]] if cutoff is not None else None
                assert old["accepts"] == checks and old["max_accept"] == (any(checks) if checks is not None else None)
                assert metrics["winners"] == old["assignments"] and metrics["picks"] == old["row_picks"]
    result = collect(audited, cutoffs)
    eligible = {}
    for method in METHODS:
        eligible[method] = {}
        for source in SOURCE_PATHS:
            val = result["validation"][source][method]
            control = val["controls"].values()
            complete = (val["pairs"] == result["development"][source][method]["pairs"] == QUOTA
                        and all(x.get("available", 0) == QUOTA for x in control))
            eligible[method][source] = (
                "unresolved" if not complete else
                "pass" if val["both_rows_true"] >= 18 and all(x["accept"] <= 1 for x in control)
                else "fail"
            )
    names = ("input_seal.json", "score_seal.json", "decision_seal.json")
    write(OUT / "replay.json", {
        "utc": utc(), "seals": pins(OUT / name for name in names), "scores_checked": dict(fields),
        "max_cell_error": max_error, "cutoffs": cutoffs, "results": result, "qualification": eligible,
        "wall_seconds": time.perf_counter() - start,
        "regenerate": "python3 -B scripts/work/W421/replay.py",
    })


if __name__ == "__main__":
    main()
