"""Measure glyph-rebuilt supply on fresh FORM, QUOTE, and shuffled plants."""

from collections import Counter, defaultdict
from dataclasses import replace
from itertools import product
from math import sqrt
from statistics import median
from unittest.mock import patch

import fs1883_sources
from es1884_build import WINDOW_FIELDS, check, cpu, event, json_ready, partition_report, write
from es1884_load import CLASSES, INDEX, LENGTHS, OUT, ROOT, WORK, crib_reach, digest, labels_for, pin, read
from es1884_rebuild import Detectors, opening_records, offset_guards, rebuild
from fs1883_geometry import forks, scan
from fs1883_sources import ALPHABET, LAWS, Book, encode, load_books, make_pair, rng
from fm1577_common import decrypt, encrypt, legal
from el1774_model import proposal, universal_no_double
from nj1775_model import bank

N = 83
CASES = 40
ARMS = ("FORM", "QUOTE")
BOOK_LANG = {3361: "English", 49600: "Finnish"}
PREFIX = "es1884/v3"
OLD = ROOT / "results/fieldshift_1883_20261127"
THRESHOLD = .99
LOWER = .97
Z95 = 1.959963984540054


def merged(ranges):
    result = []
    for start, end in sorted(map(tuple, ranges)):
        if result and start <= result[-1][1]:
            result[-1] = result[-1][0], max(end, result[-1][1])
        else:
            result.append((start, end))
    return result


class AvailableBook(Book):
    """Draw uniformly over available starts, without a rejection limit."""

    def draw(self, generator, width, used):
        if width == 0:
            return ""
        cursor, stop = len(self.text) // 10, len(self.text) * 9 // 10
        starts = []
        for a, b in [*merged(self.forbidden + tuple(used)), (stop, stop)]:
            count = min(a, stop) - cursor - width + 1
            if count > 0:
                starts.append((cursor, count))
            cursor = max(cursor, b)
            if cursor >= stop:
                break
        total = sum(n for _, n in starts)
        if not total:
            raise RuntimeError(f"No available {width}-letter span in PG{self.number}")
        draw = generator.randrange(total)
        for low, n in starts:
            if draw < n:
                start = low + draw
                used.append((start, start + width))
                return self.text[start:start + width]
            draw -= n
        raise AssertionError("Available ranges did not cover the draw")


def source_books(pairs):
    with patch.dict(fs1883_sources.BOOKS, {"es1884": tuple(BOOK_LANG)}):
        books = load_books("es1884", read, pin)
    previous = read(OLD / "STAGE2.json")["inventory"]
    source_pin = read(OLD / "STAGE1.json")["sources"]
    heldout = read(OLD / "HELDOUT.json")["arms"]
    accepted = {r["seed_label"].rsplit("/", 1)[0]: r["source_coordinates_sha256"]
                for arm in heldout.values() for r in arm}
    results = []
    for book in books:
        prior_book = next((a for a in source_pin if a["book"] == book.audit["book"]), None)
        if prior_book is not None:
            assert dict(book.audit, split=prior_book["split"]) == prior_book
        forbidden = list(book.forbidden)
        old_1883 = []
        rejected_1883 = []
        attempts = {}
        for row in previous:
            if row["book"] != book.number:
                continue
            law = row["law"]
            attempts[law] = max(sum(h.values()) for h in row["detection_histograms"].values())
            for i in range(attempts[law]):
                label = f"heldout/PG{book.number}/{law}/{i}"
                _, used = make_pair(book, label, pairs)
                if label in accepted:
                    assert digest(used) == accepted[label]
                    old_1883.extend(used)
                else:
                    rejected_1883.extend(used)
        forbidden = merged(forbidden + old_1883)
        audit = dict(book.audit, language=BOOK_LANG[book.number], prior_1883_attempts=attempts,
                     previously_drawn_in_1883=prior_book is not None,
                     accepted_1883_draw_intervals=len(old_1883),
                     discarded_1883_draw_intervals=len(rejected_1883),
                     blocked_union_intervals=len(forbidden),
                     blocked_union_chars=sum(b - a for a, b in forbidden),
                     blocked_union_sha256=digest(forbidden),
                     prior_1881_scope="Edition-level overlap. The 1881 classifier sampled natural units from these editions and did not reserve normalized character intervals.")
        results.append((AvailableBook(book.number, book.text, tuple(forbidden), book.audit),
                        audit, merged(rejected_1883)))
    return results


def shuffle_text(text, pairs, label):
    keep = [max(n for i, j, n in pairs if m in (i, j)) + 1 for m in range(len(text))]
    generator = rng(f"{label}/shuffle")
    shuffled = []
    for row, cut in zip(text, keep, strict=True):
        tail = list(row[cut:])
        generator.shuffle(tail)
        shuffled.append(row[:cut] + "".join(tail))
    assert forks(shuffled) == pairs
    return shuffled


def literal(text, w):
    i, s, j, t, width = (w[k] for k in WINDOW_FIELDS)
    return text[i][s:s+width] == text[j][t:t+width]


def common_move(law, reader_sites, generator):
    """Use a single legal pull row for nine distinct header letters."""
    row = list(range(N))
    if law == "free":
        occupied = sorted(reader_sites)
        remote = sorted(set(range(N)) - set(occupied))
        for sites in (occupied, remote):
            for dest, source in zip(sites, generator.sample(sites, len(sites)), strict=True):
                row[dest] = source
    else:
        a, b, c, d = generator.sample(sorted(set(range(N)) - set(reader_sites)), 4)
        row[a], row[b], row[c], row[d] = b, a, d, c
    return row


def conditioned_companion(text, law, label):
    """Positive physical control for nine encrypted first glyphs and both gap guards."""
    generator = rng(f"{label}/physical-control")
    reader_sites = bank("no-adjacent", generator.getrandbits(64), k=len(ALPHABET))
    reset = generator.sample(range(N), N)
    first_letters = generator.sample(range(1, len(reader_sites)), len(LENGTHS))
    shared_move = common_move(law, reader_sites, generator)
    moves = []
    for letter in range(len(reader_sites)):
        if letter in first_letters:
            row = shared_move
        else:
            for _ in range(256):
                row = proposal("C0nd" if law == "free" else law, letter, generator)
                if universal_no_double(row, letter, reader_sites):
                    break
            else:
                raise RuntimeError("Could not draw a legal companion row")
        assert legal(row, letter, reader_sites, law, N) and universal_no_double(row, letter, reader_sites)
        moves.append(row)

    plain = [[ALPHABET.index(c) for c in row] for row in text]
    different = [v for v in first_letters if v != plain[2][24]][:2]
    for p in (*range(24, 28), *range(32, 36), 49):
        plain[0][p], plain[1][p] = different
    for a, b in ((28, 32), (36, 49)):
        plain[1][a:b] = plain[0][a:b]
    full = [[h, *row] for h, row in zip(first_letters, plain, strict=True)]
    cipher = encrypt(full, reset, moves, reader_sites)
    assert decrypt(cipher, reset, moves, reader_sites) == full
    assert len({r[0] for r in cipher}) == len(LENGTHS)
    assert all(a != b for row in cipher for a, b in zip(row, row[1:]))
    bodies = [r[1:] for r in cipher]
    assert forks(bodies) == forks(plain) == forks(text)
    return plain, bodies, [r[0] for r in cipher], (reset, moves, reader_sites, first_letters)


def physical_evaluators(plain, key):
    reset, moves, readers, first_letters = key
    states = []
    for header, body in zip(first_letters, plain, strict=True):
        deck = reset
        row_states = []
        for letter in [header, *body]:
            deck = [deck[(old + 1) % N] for old in moves[letter]]
            row_states.append(deck)
        states.append(row_states)

    def chart(i, j, clock):
        return dict(zip(states[i][clock], states[j][clock], strict=True))

    def header_at(i, j, t):
        if plain[i][:t+1] != plain[j][:t+1]:
            return None
        site = readers[plain[i][t]]
        for letter in reversed(plain[i][:t]):
            site = (moves[letter][site] + 1) % N
        return moves[first_letters[i]][site] == moves[first_letters[j]][site]

    return chart, header_at


def measure(text, rows, rebuilt, key=None, include_classes=CLASSES):
    windows = {w["id"]: w for w in rebuilt["windows"]}
    truth = {i: literal(text, w) for i, w in windows.items()}
    chart, header = physical_evaluators(text, key) if key is not None else (None, None)
    totals = {c: Counter() for c in include_classes}
    endpoints = {c: defaultdict(list) for c in include_classes}
    subtypes = defaultdict(Counter)
    for row in rebuilt["records"]:
        cls, rel = row["class"], row["relation"]
        if cls not in totals:
            continue
        (i, p), (j, q) = row["cells"]
        result = None
        if rel in ("letter_equal", "letter_different"):
            result = (text[i][p] == text[j][q]) == (rel == "letter_equal")
        elif rel == "first_move_pull_equal" and header is not None:
            result = header(i, j, p)
        elif rel == "not_all_literal_windows":
            result = not all(truth[w] for w in row["window_ids"])
        elif rel.startswith("offset0_") and chart is not None:
            flanks = row["flanks"]
            if all(text[i][s:e] == text[j][s:e] for s, e in flanks):
                outgoing = chart(i, j, flanks[-1][0])
                if rel == "offset0_gap_fixed_points":
                    incoming = chart(i, j, flanks[0][1])
                    inverse = {b: a for a, b in incoming.items()}
                    result = all(outgoing[inverse[g]] == g for g in row["observed_glyphs"])
                else:
                    result = all(outgoing[g] == g for g in row["observed_glyphs"])
        for count in (totals[cls], subtypes[rel]):
            count["produced"] += 1
            count["graded"] += result is not None
            count["correct"] += result is True
        if result is not None:
            for cell in set(map(tuple, row["cells"])):
                endpoints[cls][cell].append(result)

    for cls, cells in endpoints.items():
        totals[cls]["cell_appearances"] = len(cells)
        totals[cls]["correct_cells"] = sum(all(v) for v in cells.values())
    return totals, {c: {idx: all(v) for idx, v in cells.items()} for c, cells in endpoints.items()}, subtypes


def wilson(correct, count):
    if not count:
        return None
    p = correct / count
    scale = 1 + Z95**2 / count
    center = (p + Z95**2 / (2 * count)) / scale
    radius = Z95 * sqrt((p * (1-p) + Z95**2 / (4 * count)) / count) / scale
    return max(0, center - radius), min(1, center + radius)


def describe(count):
    n, good = count["graded"], count["correct"]
    m, cells = count["cell_appearances"], count["correct_cells"]
    interval = wilson(good, n)
    accuracy = good / n if n else None
    return dict(produced=count["produced"], graded=n, correct=good, false=n-good,
                precision=accuracy, wilson95=interval,
                numeric_hard_bar=bool(interval and accuracy >= THRESHOLD and interval[0] >= LOWER),
                cell_appearances=m, correct_cells=cells, cell_precision=cells / m if m else None)


def brief_partition(rebuilt):
    counts = []
    for classes in ({"opening"}, {"opening", "soft"}, {"opening", "window"}, {"opening", "window", "soft"}):
        rows = [r for r in rebuilt["records"] if r["class"] in classes]
        labels = labels_for(rows)
        counts.append([len(set(labels)), sum(
            labels[INDEX[r["cells"][0]]] == labels[INDEX[r["cells"][1]]]
            for r in rebuilt["records"] if r["relation"] == "letter_different")])
    return counts


def freeze():
    event("stage2_start", 2)
    initial = cpu()
    build = read(OUT / "STAGE1.json")
    assert all(build["checks"].values())
    files = [f"scripts/es1884_{stem}.py" for stem in ("load", "rebuild", "build", "practice")]
    files += [f"scripts/{stem}" for stem in ("eg1279_detect.cpp", "oc1251_fast.cpp", "fs1883_geometry.py",
              "fs1883_sources.py", "el1774_model.py", "fm1577_common.py", "nj1775_model.py",
              "cr1768_geometry.py", "ts1875_sources.py", "ts1875_tree.py")]
    files += [f"{OUT.relative_to(ROOT)}/STAGE1.json", f"{OLD.relative_to(ROOT)}/STAGE1.json",
              f"{OLD.relative_to(ROOT)}/STAGE2.json", f"{OLD.relative_to(ROOT)}/HELDOUT.json"]
    write("FREEZE.json", dict(
        version=3, pins=[pin(p) for p in files], bundle_draft=pin(WORK / "bundle_draft.json"),
        source_corrections=["Normalize JSON lists and regenerated tuples before sorting.",
                            "The v1 and v2 PG3152 allocations ran out of long spans after one and two full English strata. Freeze v3 with the longer pinned PG3361 prose volume and fresh seeds. No v1/v2 results contribute. Detector and grading stay fixed."],
        namespace=PREFIX, keys="Step 1883 independent law-specific no-double common-reset draws.",
        plan="40 fresh independent draws per language/law, alternating 20 FORM and 20 QUOTE; keep all detector counts. For every draw, independently permute each suffix retaining the exact opening/fork tree. Round trip each packet before grading.",
        source_audit="Pinned 1875/1877 books PG3361 and PG49600. Exclude previous normalized selection ranges from steps 1875/1877, 1883 published held-out draws and every earlier v3 draw. Audit discarded 1883 draws and the 1881 edition overlap separately.",
        hard_bar=dict(precision=THRESHOLD, wilson95_lower=LOWER, unit="pooled direct assertions by class"),
        scoring="Distinct endpoint coordinate within a deck/class counts as correct only if every graded incident record is correct. Guard precision measures active key/chart implications or literal flag prohibitions.",
        companion="Every case also has a constructed positive control with nine genuinely encrypted distinct headers sharing one legal move, and two literal E1/W1 offset-zero flanks around two four-letter gaps. Calibrates conditional header and fixed-point correctness, not natural frequency.",
        forbidden_arities=[1, 2, 3, 4], soft_band=[1, 8], trims=[9, 9], max_workers=1,
        practice_case_count=len(BOOK_LANG) * len(LAWS) * CASES,
        eye_solver_calls=0, eye_plaintext_known_letters=0))
    event("stage2_freeze", 2, cpu_seconds=round(cpu()-initial, 4))


def study():
    started = cpu()
    check(2)
    protocol = read(OUT / "FREEZE.json")
    assert all(pin(r["path"]) == r for r in protocol["pins"])
    assert pin(WORK / "bundle_draft.json") == protocol["bundle_draft"]
    bundle = read(WORK / "bundle_draft.json")
    pairs = [tuple(v) for v in bundle["header"]["opening_pairs"]]
    detectors = Detectors()
    texts = source_books(pairs)
    source_records, score_rows = [], []
    totals = defaultdict(lambda: defaultdict(Counter))
    subtype_totals = defaultdict(lambda: defaultdict(Counter))
    cells = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter)))
    independent_scans = independent_clauses = oracle_calls = 0

    def add(bucket, measures, lang, law, arm):
        stats, by_cell, subtypes = measures
        for label in (bucket, f"{bucket}/{lang}/{law}", f"{bucket}/{arm}"):
            for c, val in stats.items():
                totals[label][c].update(val)
            for rel, val in subtypes.items():
                subtype_totals[label][rel].update(val)
        for c, outcomes in by_cell.items():
            for (i, p), value in outcomes.items():
                cells[bucket][c][f"{i}/{p}"]["graded"] += 1
                cells[bucket][c][f"{i}/{p}"]["correct"] += value

    for book, audit, rejected_1883 in texts:
        lang = audit["language"]
        blocked = list(book.forbidden)
        used_all = []
        for law in LAWS:
            for k in range(CASES):
                check(2)
                if cpu() - started > 1420:
                    raise TimeoutError("Practice exhausted its share of the 1,500 CPU-second target")
                arm = ARMS[k % len(ARMS)]
                label = f"{PREFIX}/PG{book.number}/{law}/{k}"
                current = replace(book, forbidden=tuple(blocked))
                draws, used = make_pair(current, label, pairs)
                assert all(b <= s or e <= a for s, e in used for a, b in blocked)
                blocked = merged(blocked + used)
                used_all.extend(used)
                text, planted = draws[arm]
                cipher = encode(text, law, f"{label}/{arm}")
                assert forks(cipher) == pairs
                r = rebuild(cipher, detectors)
                if k in (0, 1):
                    assert scan(cipher) == r["hits"]
                    independent_scans += 1
                if k == 0:
                    raw, calls = detectors.minimal_clauses(cipher, r["windows"], pairs, prune=False)
                    assert raw == r["minimal"]
                    independent_clauses += 1
                    oracle_calls += calls
                stats, cs, rel = measure(text, cipher, r)
                add("natural", (stats, cs, rel), lang, law, arm)

                shuffled = shuffle_text(text, pairs, label)
                # Use the identical key with the shuffled plaintext.
                shuffled_cipher = encode(shuffled, law, f"{label}/{arm}")
                assert forks(shuffled_cipher) == pairs
                s = rebuild(shuffled_cipher, detectors)
                ns, nc, nr = measure(shuffled, shuffled_cipher, s)
                add("shuffle", (ns, nc, nr), lang, law, arm)
                oracle_calls += r["oracle_calls"] + s["oracle_calls"]

                plain, body, head, key = conditioned_companion(text, law, label)
                companion_guards, _ = offset_guards(body, pairs)
                assert sum(x["relation"] == "offset0_gap_fixed_points" for x in companion_guards) == 2
                auxiliary = dict(windows=[], records=opening_records(pairs, head) + companion_guards)
                hs, hc, hr = measure(plain, body, auxiliary, key, ("header", "guard"))
                assert hs["header"]["graded"] == 240
                assert all(h["correct"] == h["graded"] for h in hs.values())
                add("physical", (hs, hc, hr), lang, law, arm)

                score_rows.append(dict(
                    lang=lang, law=law, arm=arm, label=label, source_ranges=digest(used),
                    window_hits=len(r["hits"]), shuffle_hits=len(s["hits"]), planted_windows=len(planted),
                    plaintext_sha256=digest(text), glyph_sha256=digest(cipher),
                    shuffle_glyph_sha256=digest(shuffled_cipher), physical_glyph_sha256=digest([head, body]),
                    natural={c: [v[x] for x in ("produced", "graded", "correct", "cell_appearances", "correct_cells")]
                             for c, v in stats.items()},
                    shuffle={c: [v[x] for x in ("produced", "graded", "correct", "cell_appearances", "correct_cells")]
                             for c, v in ns.items()},
                    physical={c: [v[x] for x in ("produced", "graded", "correct", "cell_appearances", "correct_cells")]
                              for c, v in hs.items()},
                    natural_partitions=brief_partition(r), shuffle_partitions=brief_partition(s)))
            event("stage2_stratum", 2, language=lang, law=law, cases=CASES,
                  inclusive_cpu_seconds=round(cpu()-started, 4))
        source_records.append(dict(audit, accepted_ranges_count=len(used_all),
                                   accepted_ranges_sha256=digest(used_all),
                                   accepted_range_chars=sum(e-s for s, e in used_all),
                                   overlap_with_discarded_1883_chars=sum(
                                       max(0, min(e, b) - max(s, a))
                                       for s, e in used_all for a, b in rejected_1883)))
    assert len(score_rows) == protocol["practice_case_count"]

    primary = {c: totals["physical" if c == "header" else "natural"][c].copy() for c in CLASSES}
    primary["guard"].update(totals["physical"]["guard"])
    table = {c: describe(primary[c]) for c in CLASSES}
    for c, row in table.items():
        row["treatment"] = ("conditional_physical" if c in ("header", "guard")
                            else "soft" if c == "soft" or not row["numeric_hard_bar"] else "hard")
        row["definition"] = {
            "opening": "Known-key hidden-letter equality inside a shared reset prefix",
            "fork": "Known-key hidden-letter inequality at the first differing glyph",
            "window": "Hidden-letter equality for a unique deduplicated nine-per-end trimmed pair",
            "soft": "Hidden-letter equality for positions 1 through 8 after a fork that emit equal glyphs",
            "header": "Equal traced first-row pull values in the engineered encrypted-header companion",
            "guard": "True literal-flag prohibitions on natural plants plus active relative-chart implications in the companion",
        }[c]
    for r in bundle["constraints"]:
        r["treatment"] = table[r["class"]]["treatment"]

    hard = {c for c in CLASSES if table[c]["treatment"] == "hard"}
    eye_partition = partition_report(bundle["constraints"], hard)
    assert eye_partition["contradictions"] == 0
    bundle["header"].update(precision=table, hard_letter_partition=eye_partition,
                            controls={c: describe(totals["shuffle"][c]) for c in CLASSES},
                            guard_mode="A physical clause is conditional even when its practice precision passes the numeric hard bar.",
                            precision_scope="Descriptive model-conditional frequencies. Shared endpoints, repeated spans, and claims within a deck are dependent.")
    write("EYE_SUPPLY.json", bundle, compact=True)

    diagnostic = {k: {c: describe(v) for c, v in vals.items()} for k, vals in totals.items()}
    write("PRACTICE_CASES.json", dict(columns=["produced", "graded", "correct", "cell_appearances", "correct_cells"],
                                    partition_order=["opening", "+soft", "+window", "+window+soft"],
                                    rows=score_rows), compact=True)
    write("PRACTICE_CELLS.json", cells, compact=True)
    write("STAGE2.json", dict(
        decks=dict(natural=len(score_rows), shuffle=len(score_rows), physical=len(score_rows)),
        protected_prefix="Through each row's last shared fork letter. Independently permute all remaining letters within that row.",
        roundtrip_body_letters=3 * len(score_rows) * sum(LENGTHS),
        roundtrip_encrypted_header_letters=len(score_rows)*len(LENGTHS),
        source_audit=source_records, table=table, by_cohort=diagnostic,
        guard_breakdown=subtype_totals, independent_window_scans=independent_scans,
        unpruned_guard_replays=independent_clauses, copy_chart_oracle_calls=oracle_calls,
        contradiction_labels=["opening", "opening+soft", "opening+window", "opening+window+soft"],
        contradictions={name: [sum(r[f"{name}_partitions"][i][1] for r in score_rows) for i in range(4)]
                        for name in ("natural", "shuffle")},
        shuffle_detection={c: dict(decks_with_candidates=sum(r["shuffle"][c][0] > 0 for r in score_rows),
                                   candidates=totals["shuffle"][c]["produced"],
                                   per_deck=totals["shuffle"][c]["produced"]/len(score_rows),
                                   false=describe(totals["shuffle"][c])["false"])
                           for c in ("window", "soft")},
        hard_eye_partition=eye_partition), compact=True)
    event("stage2_checkpoint", 2, cpu_seconds=round(cpu()-started, 4),
          rates={c: (r["correct"], r["graded"], r["treatment"]) for c, r in table.items()},
          hard_classes=eye_partition["classes"], oracle_calls=oracle_calls)


if __name__ == "__main__":
    import sys
    {"freeze": freeze, "study": study}[sys.argv[1]]()
