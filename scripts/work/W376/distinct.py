"""A shared-source comparison with adjacent and unrelated distinct shifts."""

from replay import (audit_selection, deck_rows, graded_rows, half_scores, independent_books,
                    literal_starts, normalized_pairs, origins, phase_order, plant_wire, rng)

from collections import Counter, defaultdict
from itertools import combinations
from statistics import mean, median
import sys
from time import perf_counter

from protocol import (ANCHOR, BULK, LABELS, LENGTHS, OFFSET, PACKETS, PHASES, PREFIX, PROPOSALS,
                      RESULTS, Rune, canonical, chart_rows, distribute, english_runes, finnish_runes,
                      kth_bit, legal_offsets, pairing, popcount, read, seeded, store, ticket, write_packets)

NAMESPACE = "W376|distinct-shifts"
RUNES = range(17, 24)
ARMS = ("paired", "neighbor", "distinct")


def line_choices(cells, members):
    """Maps compressed coordinate draws bijectively to spaced line choices."""
    lo, end = cells
    return range(lo, end - members + 1)


def expand(compressed):
    return [value + index for index, value in enumerate(sorted(compressed))]


def draw_anchors(stream, n=LABELS, count=PHASES // 2):
    if stream.randrange(n) < count:
        picked = [0] + expand(stream.sample(line_choices((2, n - 1), count - 1), count - 1))
    else:
        picked = expand(stream.sample(line_choices((1, n), count), count))
    stream.shuffle(picked)
    return picked


def propose(runes, occupied, language, index, attempt):
    def stream(*parts):
        return seeded(NAMESPACE, language, index, attempt, *parts)

    assigned = pairing(stream("phase-pairs"))
    anchors = draw_anchors(stream("anchors"))
    shifts = {"paired": [0] * PHASES, "neighbor": [0] * PHASES,
              "distinct": stream("distinct-shifts").sample(range(LABELS), PHASES)}
    for (a, b), anchor in zip(assigned, anchors):
        shifts["paired"][a] = shifts["paired"][b] = anchor
        shifts["neighbor"][a], shifts["neighbor"][b] = anchor, (anchor + 1) % LABELS
    charts = {arm: chart_rows(rows) for arm, rows in shifts.items()}
    deltas = {arm: [(s[i] - s[(i + 1) % PHASES]) % LABELS for i in range(PHASES)]
              for arm, s in shifts.items()}
    mask = stream("phase-mask").randrange(1, 256)
    deck = list(range(LABELS))
    stream("glyph-order").shuffle(deck)
    anchor_rank = deck.index(ANCHOR)
    pick_runes = stream("runes")
    numbers = [pick_runes.choice(RUNES) for _ in LENGTHS]
    windows, provisional = [], defaultdict(list)
    wires = {arm: [] for arm in ARMS}
    for body, (number, full, phase) in enumerate(zip(numbers, LENGTHS, origins(mask, OFFSET))):
        rune, length = runes[number], full - 1
        used = occupied[number] + provisional[number]
        legal = -1
        for arm in ARMS:
            legal &= legal_offsets(rune, length, charts[arm][phase].index(anchor_rank),
                                   deltas[arm][phase:] + deltas[arm][:phase], used)
        count = popcount(legal)
        if not count:
            return f"empty_body_{body}", None
        draw = stream("start", body).randrange(count)
        start = kth_bit(legal, draw)
        end = start + length
        provisional[number].append((start, end))
        windows.append([number, start, end, count, draw])
        for arm in ARMS:
            chart = charts[arm]
            row = [ANCHOR] + [deck[chart[(phase + j) % PHASES][plain]]
                              for j, plain in enumerate(rune.source[start:end])]
            assert all(a != b for a, b in zip(row, row[1:]))
            wires[arm].append(row)
    missing = [LABELS - len({c for panel in wires[arm] for c in panel[1:]}) for arm in ARMS]
    if any(missing):
        return "missing_" + "_".join(map(str, missing)), None
    return "accepted", {"mask": mask, "glyph_order": deck, "windows": windows, "shifts": shifts,
                        "pairing": canonical(assigned), "wires": wires}


def generate():
    began = perf_counter()
    training, holdout, cases = [], [], []
    for language, load_book in (("EN", english_runes), ("FI", finnish_runes)):
        book = load_book()
        runes = {n: Rune(book[n - 1]) for n in RUNES}
        occupied = defaultdict(list)
        for index in range(PACKETS):
            case = {"language": language, "index": index, "attempts": []}
            cases.append(case)
            for attempt in range(1, PROPOSALS + 1):
                outcome, frame = propose(runes, occupied, language, index, attempt)
                case["attempts"].append(outcome)
                if frame is not None:
                    break
            if frame is None:
                case["status"] = "proposal_cap"
                continue
            case.update(frame, status="complete")
            for number, lo, hi, *_ in frame["windows"]:
                occupied[number].append((lo, hi))
            case["tickets"] = {arm: ticket(NAMESPACE, language, index, arm) for arm in ARMS}
            distribute(training, holdout, case["tickets"], frame["wires"])
    write_packets(NAMESPACE, "distinct", training, holdout, cases, began)


def independent_anchors(stream):
    contains_zero = stream.randrange(LABELS) < 17
    compressed_cells = range(2, 67) if contains_zero else range(1, 67)
    samples = sorted(stream.sample(compressed_cells, 16 if contains_zero else 17))
    bases = [r + p for p, r in enumerate(samples)]
    if contains_zero:
        bases.insert(0, 0)
    stream.shuffle(bases)
    assert len(set(bases)) == 17 and set(bases).isdisjoint((r + 1) % LABELS for r in bases)
    return bases


def replay_case(books, occupied, case):
    for attempt, outcome in enumerate(case["attempts"], 1):
        def stream(*parts):
            return rng(NAMESPACE, case["language"], case["index"], attempt, *parts)

        order = phase_order(stream("phase-pairs"))
        bases = independent_anchors(stream("anchors"))
        parent = {r: (base, j) for pair, base in zip(order, bases) for j, r in enumerate(pair)}
        shifts = {"paired": [parent[r][0] for r in range(PHASES)],
                  "neighbor": [sum(parent[r]) % LABELS for r in range(PHASES)],
                  "distinct": stream("distinct-shifts").sample(list(range(LABELS)), PHASES)}
        assert [len(set(shifts[arm])) for arm in ARMS] == [17, 34, 34]
        assert set(Counter(shifts["paired"]).values()) == {2}
        glyphs = list(range(LABELS))
        stream("glyph-order").shuffle(glyphs)
        mask = stream("phase-mask").randrange(1, 256)
        phases = origins(mask, OFFSET)
        charts = {arm: deck_rows(rows, glyphs) for arm, rows in shifts.items()}
        rune_stream = stream("runes")
        numbers = [rune_stream.randrange(17, 24) for _ in LENGTHS]
        provisional, windows = defaultdict(list), []
        for body, (number, length, phase) in enumerate(zip(numbers, LENGTHS, phases)):
            used = occupied[number] + provisional[number]
            supports = [set(literal_starts(books[number - 1], length - 1, charts[arm][phase].index(66),
                                           shifts[arm][phase:] + shifts[arm][:phase], used)) for arm in ARMS]
            eligible = sorted(set.intersection(*supports))
            if not eligible:
                assert outcome == f"empty_body_{body}"
                break
            draw = stream("start", body).randrange(len(eligible))
            lo = eligible[draw]
            hi = lo + length - 1
            provisional[number].append((lo, hi))
            windows.append([number, lo, hi, len(eligible), draw])
        if len(windows) != len(LENGTHS):
            continue
        wires = {arm: plant_wire(books, windows, shifts[arm], glyphs, phases) for arm in ARMS}
        missing = [LABELS - len({c for panel in wires[arm] for c in panel[1:]}) for arm in ARMS]
        if any(missing):
            assert outcome == "missing_" + "_".join(map(str, missing))
            continue
        assert outcome == "accepted" and attempt == len(case["attempts"])
        fields = normalized_pairs(order), windows, shifts, glyphs, mask, wires
        assert fields == tuple(case[key] for key in ("pairing", "windows", "shifts", "glyph_order", "mask", "wires"))
        for number, lo, hi, *_ in windows:
            assert all(lo >= v or hi <= u for u, v in occupied[number])
            occupied[number].append((lo, hi))
        return wires
    assert case["status"] == "proposal_cap" and len(case["attempts"]) == PROPOSALS
    return None


def check_sampler():
    sizes, choices = 0, 0
    for n in range(5, 15):
        for k in range(1, (n + 1) // 2):
            expected = {group for group in combinations(range(n), k)
                        if set(group).isdisjoint((r + 1) % n for r in group)}
            with_zero = {tuple([0] + expand(seq)) for seq in combinations(line_choices((2, n - 1), k - 1), k - 1)}
            without_zero = {tuple(expand(seq)) for seq in combinations(line_choices((1, n), k), k)}
            assert not with_zero & without_zero
            assert with_zero | without_zero == expected
            assert n * len(with_zero) == k * len(expected)
            sizes += 1
            choices += len(expected)
    return {"size_count_cases": sizes, "checked_subsets": choices}


def audit():
    began = perf_counter()
    train, test, picks, scores = graded_rows("distinct", OFFSET)
    books = {lang: independent_books(lang) for lang in ("EN", "FI")}
    occupied = {lang: defaultdict(list) for lang in books}
    results = []
    used = set()
    for case in read(BULK / "distinct_answers.json"):
        lang, index = case["language"], case["index"]
        wire = replay_case(books[lang], occupied[lang], case)
        out = {"language": lang, "index": index, "status": case["status"], "proposals": len(case["attempts"])}
        results.append(out)
        if wire is None:
            continue
        out["true_mask"] = case["mask"]
        out["scaffold"] = case["pairing"]
        for arm in ARMS:
            token = case["tickets"][arm]
            assert token == ticket(NAMESPACE, lang, index, arm)
            for row, left, right in zip(wire[arm], train[token], test[token]):
                assert row[PREFIX:] == left + right
                assert len(left) == (len(row) - PREFIX) // 2
            r = audit_selection(train[token], test[token], picks[token], scores[token], OFFSET)
            out[arm] = r
            used.add(token)
            if r["status"] == "complete":
                count = r["heldout"]
                oracle, _ = half_scores(train[token], test[token], origins(case["mask"], OFFSET), case["pairing"])
                r.update(scaffold_gain=(oracle[1] - oracle[0]) / count, correct_scaffold_pairs=len(
                    set(map(tuple, case["pairing"])) & set(map(tuple, r["pairs"]))),
                    starts_correct=8 - bin(r["mask"] ^ case["mask"]).count("1"),
                    distinct_shifts=len(set(case["shifts"][arm])))
    assert len(results) == 2 * PACKETS and used == train.keys()
    summary = {}
    for lang in books:
        arms = {}
        for arm in ARMS:
            rows = [r[arm] for r in results if r["language"] == lang and r.get(arm, {}).get("status") == "complete"]
            arms[arm] = {"complete": len(rows)}
            if rows:
                gains = [r["gain"] for r in rows]
                arms[arm].update(mean_gain=mean(gains), gain_range=[min(gains), max(gains)],
                                 scaffold_gain=mean(r["scaffold_gain"] for r in rows),
                                 exact_starts=sum(r["starts_correct"] == 8 for r in rows),
                                 scaffold_median=median(r["correct_scaffold_pairs"] for r in rows),
                                 at_least_12=sum(r["correct_scaffold_pairs"] >= 12 for r in rows))
        summary[lang] = arms
        paired = arms["paired"]
        arms["plant_qualifies"] = (paired["complete"] == PACKETS and
                                  paired["mean_gain"] >= .02 and paired["at_least_12"] >= 8)
    store(RESULTS / "distinct_audit.json",
          {"summary": summary, "cases": results, "anchor_sampler": check_sampler(), "seconds": perf_counter() - began})
    print(summary)


if __name__ == "__main__":
    {"generate": generate, "audit": audit, "tiny": lambda: print(check_sampler())}[sys.argv[1]]()
