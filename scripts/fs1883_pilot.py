"""Freeze and test a single window-geometry reading on held-out controls."""

from collections import Counter
from itertools import product
from pathlib import Path
import resource
import subprocess
import time

from fs1883_fields import optimum
from fs1883_geometry import Detector, EDGE, LENGTHS, OUT, forks, order, scan, triangles, trim
from fs1883_run import check, digest, event, pin, read, write
from fs1883_sources import BOOKS, LAWS, encode, load_books, make_pair, rng

ARMS = ("FORM", "QUOTE")
COUNT_RANGE = (14, 22)
DEV_PER_CELL = 18
HELDOUT_PER_CELL = 36
ATTEMPTS_PER_CELL = 512
DEV_NULLS = 192
HELDOUT_NULLS = 600
BALANCED_BAR = .75
NULL_BAR = .95


def cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def frame():
    data = read(OUT / "CONTROL_FRAME.json")
    return [tuple(row) for row in data["opening_pairs"]], data["null_partners_and_widths"]


def statistics(windows, witness=False):
    a, a_n, orders = order(windows)
    b, b_n, cycles = triangles(windows)
    c = optimum(windows, LENGTHS, witness)
    if c["status"] not in ("OPTIMAL", "INFEASIBLE"):
        raise RuntimeError(f"Exact field optimization failed: {c}")
    row = dict(order=[a, a_n], additivity=[b, b_n], fields=c)
    if witness:
        row["order_by_pair"] = [[*k, value] for k, value in orders.items()]
        row["triangle_votes"] = [[*k, v] for k, v in cycles.items()]
    return row


def features(row):
    a, n = row["order"]
    b, m = row["additivity"]
    fields = row["fields"]
    if fields["status"] == "INFEASIBLE":
        return None
    c, k = fields["differences"], fields["candidate_gaps"]
    return a / n if n else 0, b / m if m else 0, 1 - c / k if k else 0


def score(row, weights):
    vector = features(row)
    return -1 if vector is None else sum(w * v for w, v in zip(weights, vector, strict=True))


def positive(row, rule):
    return score(row, rule["weights"]) >= rule["cut"]


def hit(plant, hit):
    i, s, j, t, width = plant
    a, p, b, q, count = hit
    return ((i, j, t - s) == (a, b, q - p) and
            min(s + width, p + count) - max(s, p) >= 24)


def brute(windows, cap):
    """Independent tiny oracle based on explicit position to clock injection."""
    answer = None
    for origins in product(range(cap + 1), repeat=len(windows)):
        by_message = [{}, {}, {}]
        for start, (i, s, j, t, width) in zip(origins, windows, strict=True):
            for m, p in ((i, s), (j, t)):
                for k in range(width):
                    by_message[m].setdefault(p + k, set()).add(start + k)
        if any(len(v) != 1 for row in by_message for v in row.values()):
            continue
        cost, okay = 0, True
        for m, row in enumerate(by_message):
            prev_p = prev_c = -1
            for p, clocks in sorted(row.items()):
                c, = clocks
                if c <= prev_c:
                    okay = False
                    break
                fixed = any((i == m and s < p < s + w) or (j == m and t < p < t + w)
                            for i, s, j, t, w in windows)
                if not fixed:
                    cost += p - prev_p != c - prev_c
                prev_p, prev_c = p, c
        if okay and (answer is None or cost < answer):
            answer = cost
    return answer


def exact_controls():
    examples = [
        ([(0, 2, 1, 2, 3), (0, 9, 1, 9, 3)], 0),
        ([(0, 2, 1, 3, 3)], 1),
        ([(0, 2, 1, 3, 3), (0, 9, 1, 11, 3)], 2),
        ([(0, 2, 1, 7, 2), (0, 7, 1, 2, 2)], None),
        ([(0, 2, 1, 4, 5), (0, 3, 1, 6, 5)], None),
        ([(0, 3, 1, 5, 6), (1, 5, 2, 6, 6), (0, 3, 2, 6, 6)], 2),
        ([(0, 3, 1, 5, 6), (1, 5, 2, 6, 6), (0, 3, 2, 7, 6)], None),
        ([(0, 0, 1, 0, 2), (0, 2, 1, 3, 2)], 1),
    ]
    for windows, known in examples:
        assert optimum(windows, (20, 20, 20), witness=True)["differences"] == known
        assert brute(windows, 20) == known
    assert order(examples[0][0])[:2] == (1, 1)
    assert order(examples[3][0])[:2] == (0, 1)
    assert triangles(examples[5][0])[:2] == (1, 1)
    assert triangles(examples[6][0])[:2] == (0, 1)
    generator = rng("tiny/exhaustive")
    for k in range(108):
        windows = []
        for _ in range(k % 3 + 1):
            i, j = sorted(generator.sample(range(3), 2))
            windows.append((i, generator.randrange(5), j, generator.randrange(5),
                            generator.randint(1, 3)))
        actual = optimum(windows, (8, 8, 8))["differences"]
        assert actual == brute(windows, 15), (windows, actual)
    return dict(hand_exact=len(examples), exhaustive=108, order_checks=2, triangle_checks=2)


def detector_controls(books, pairs, detector):
    rows = []
    for case in range(10):
        law = LAWS[case % len(LAWS)]
        arm = ARMS[case % len(ARMS)]
        label = f"toy/{case}"
        text, planted = make_pair(books[case % len(books)], label, pairs, toy=True)[0][arm]
        cipher = encode(text, law, label)
        assert forks(cipher) == pairs
        native = detector(cipher)
        assert native == scan(cipher)
        assert len(trim(native)) == len(native)
        recovered = sum(any(hit(w, h) for h in native) for w in planted)
        rows.append(dict(case=case, law=law, arm=arm, detected=len(native), recovered=recovered,
                         planted=len(planted), after_trim_copy=sum(
                             any(p[0] == h[0] and p[2] == h[2] and p[3] - p[1] == h[3] - h[1]
                                 and h[1] >= p[1] and h[1] + h[4] <= p[1] + p[4] for h in trim(native))
                             for p in planted)))
    assert sum(row["recovered"] for row in rows) >= 9
    return rows


def cohort(split, books, pairs, detector, need, stage):
    rows = {arm: [] for arm in ARMS}
    inventory = []
    for book in books:
        for law in LAWS:
            accepted = Counter()
            hist = {arm: Counter() for arm in ARMS}
            for attempt in range(ATTEMPTS_PER_CELL):
                check(stage)
                if all(accepted[arm] == need for arm in ARMS):
                    break
                label = f"{split}/PG{book.number}/{law}/{attempt}"
                draws, used = make_pair(book, label, pairs)
                for arm in ARMS:
                    if accepted[arm] == need:
                        continue
                    text, planted = draws[arm]
                    cipher = encode(text, law, f"{label}/{arm}")
                    assert forks(cipher) == pairs
                    native = detector(cipher)
                    windows = trim(native)
                    hist[arm][len(windows)] += 1
                    if not COUNT_RANGE[0] <= len(windows) <= COUNT_RANGE[1]:
                        continue
                    row = statistics(windows)
                    row.update(book=book.number, law=law, seed_label=f"{label}/{arm}", count=len(windows),
                               planted_parents=len(planted), recovered_parents=sum(
                                   any(hit(w, h) for h in native) for w in planted),
                               layout_sha256=digest(planted), windows_sha256=digest(windows),
                               source_coordinates_sha256=digest(used),
                               false_core_windows=sum(text[i][s:s+w] != text[j][t:t+w]
                                                      for i, s, j, t, w in windows))
                    rows[arm].append(row)
                    accepted[arm] += 1
            entry = dict(book=book.number, law=law, accepted=dict(accepted),
                         detection_histograms={a: dict(h) for a, h in hist.items()})
            inventory.append(entry)
            print(split, entry, flush=True)
    return rows, inventory


def shifts(split, placements, pairs, count, stage):
    cuts = [0] * len(LENGTHS)
    for _, j, depth in pairs:
        cuts[j] = max(cuts[j], depth)
    output = []
    for case in range(count):
        check(stage)
        generator = rng(f"{split}/shifted/{case}")
        windows = [(i, generator.randint(cuts[i] + EDGE, LENGTHS[i] - EDGE - w),
                    j, generator.randint(cuts[j] + EDGE, LENGTHS[j] - EDGE - w), w)
                   for i, j, w in placements]
        output.append(statistics(windows))
    return output


def rates(rows, null, rule):
    form_hits = sum(positive(r, rule) for r in rows["FORM"])
    quote_alarms = sum(positive(r, rule) for r in rows["QUOTE"])
    null_alarms = sum(positive(r, rule) for r in null)
    form_count, quote_count = len(rows["FORM"]), len(rows["QUOTE"])
    return dict(form_hits=form_hits, form_count=form_count, quote_alarms=quote_alarms,
                quote_count=quote_count, null_alarms=null_alarms, null_count=len(null),
                balanced_accuracy=(form_hits / form_count + 1 - quote_alarms / quote_count) / 2,
                shifted_quote_fraction=1 - null_alarms / len(null))


def choose_rule(rows, null):
    candidates = []
    for weights in ((1, 1, 1), (3, 1, 1), (6, 1, 1), (3, 1, 3), (1, 1, 3)):
        # Frozen menu spacing equals one tenth of the total possible score.
        for tenth in range(1, 11):
            rule = dict(weights=weights, cut=sum(weights) * tenth / 10)
            result = rates(rows, null, rule)
            if result["shifted_quote_fraction"] >= NULL_BAR:
                candidates.append((result["balanced_accuracy"], -result["quote_alarms"],
                                   -result["null_alarms"], -sum(weights), tenth, rule, result))
    return max(candidates, key=lambda row: row[:5])[-2:]


def design():
    return dict(
        detector="Core751 as replayed in 1761, maximal >=24, >=3 repeated glyphs, <=1/4 literal. Trim nine glyphs off both edges; no target-specific pruning.",
        order="Pairs with at least two windows; compare every pair of window starts. Both messages must agree on the strict order or both tie.",
        additivity="All three local span intersections must be nonempty. Collapse redundant triplets at the same message and oriented-offset triple. Credit if d_ij + d_jk == d_ik.",
        field_model="Exact minimum number of message gaps with lengths unequal to a common monotone integer axis. Include the leading gap, omit the free trailing tail. Treat each overlapping run as rigid, permit a zero physical or reference gap, and treat unobserved span participation as unknown.",
        shifted="Independent uniform starts in each message's detector-eligible trimmed domain, preserving all Eye partners and trimmed widths.",
        form="Two blocks in each three- or four-message group, fixed order with common nominal field lengths and independent bounded jitter.",
        quote="Same paired source, widths, passages, partners and placement floors; independent uniform starts across windows/messages conditioned only on no within-message overlaps.",
        normalization="Lowercase letters, preserve Finnish accents, remove spaces and punctuation. Construct exact common-reset opening forks from natural fragments with distinct branch letters.",
        keys="Fresh independent reset, no-adjacent readers and moves per arm/law/draw. All three move priors conditioned on the same universal no-double rule.",
        selection="First in-band accepted packets per book/law/arm. No selection on statistics or planted recall.",
        rule_family="FORM only with exact geometry; weighted sum of order fraction, triangle fraction, and fraction of candidate gaps whose lengths match the inferred reference. Empty fractions contribute 0. Use one development-only menu cutoff.",
        books=BOOKS, laws=LAWS, count_range=COUNT_RANGE,
        dev_per_cell=DEV_PER_CELL, heldout_per_cell=HELDOUT_PER_CELL, attempts_per_cell=ATTEMPTS_PER_CELL,
        dev_nulls=DEV_NULLS, heldout_nulls=HELDOUT_NULLS, balanced_bar=BALANCED_BAR, null_bar=NULL_BAR,
        reading="One committed 18-window geometry score after freeze push. If either bar fails, publish raw statistics only. Otherwise apply the single classifier and report exploratory odds conditional on acceptance.",
        odds="FORM-vs-QUOTE and FORM-vs-shifted odds update conditional on controls. Use max(observed false alarm, 1/n) for FORM readings and the same floor in the complement for QUOTE readings, plus disclose the observed hit/miss counts. No combined multiplier.",
    )


def stage1():
    check(1)
    started = cpu()
    pairs, placements = frame()
    book_map = {split: load_books(split, read, pin) for split in BOOKS}
    detector = Detector()
    exact = exact_controls()
    toy = detector_controls(book_map["dev"], pairs, detector)
    dev, inventory = cohort("dev", book_map["dev"], pairs, detector, DEV_PER_CELL, 1)
    assert all(len(dev[arm]) == DEV_PER_CELL * len(LAWS) * len(BOOKS["dev"]) for arm in ARMS)
    null = shifts("dev", placements, pairs, DEV_NULLS, 1)
    rule, development = choose_rule(dev, null)
    write("STAGE1.json", dict(design=design(), exact_controls=exact, toy=toy, development=development,
                             inventory=inventory, sources=[b.audit for books in book_map.values() for b in books]))
    write("DEVELOPMENT.json", dict(arms=dev, shifted=null))
    write("FREEZE.json", dict(
        rule=rule, design=design(), development=development,
        pins=[pin(p) for p in (
            *sorted(Path("scripts").glob("fs1883_*.py")),
            Path("scripts/eg1279_detect.cpp"), Path("scripts/ts1875_sources.py"),
            Path("scripts/ts1875_tree.py"), Path("scripts/el1774_model.py"),
            Path("scripts/fm1577_common.py"), Path("scripts/nj1775_model.py"),
            Path("scripts/cr1768_geometry.py"), OUT / "STAGE0.json", OUT / "CONTROL_FRAME.json",
            OUT / "STAGE1.json", OUT / "DEVELOPMENT.json",
        )],
        eye_statistic_calls=0, heldout_draws=0))
    event(1, "checkpoint", cpu_seconds=round(cpu() - started, 3), rule=rule, development=development)


def verify_freeze(revision):
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "origin/main"], check=True)
    frozen = subprocess.check_output(["git", "show", f"{revision}:{OUT / 'FREEZE.json'}"])
    assert frozen == (OUT / "FREEZE.json").read_bytes()
    manifest = read(OUT / "FREEZE.json")
    assert all(pin(row["path"]) == row for row in manifest["pins"]
               if row["path"] != str(OUT / "STAGE0.json"))
    return manifest


def stage2(revision):
    event(2, "start", freeze_revision=revision)
    started = cpu()
    manifest = verify_freeze(revision)
    rule = manifest["rule"]
    pairs, placements = frame()
    books = load_books("heldout", read, pin)
    audits = read(OUT / "STAGE1.json")["sources"]
    assert all(book.audit in audits for book in books)
    rows, inventory = cohort("heldout", books, pairs, Detector(), HELDOUT_PER_CELL, 2)
    null = shifts("heldout", placements, pairs, HELDOUT_NULLS, 2)
    comparison = rates(rows, null, rule)
    expected = HELDOUT_PER_CELL * len(books) * len(LAWS)
    powered = (all(len(rows[arm]) == expected and expected >= 200 for arm in ARMS)
               and comparison["balanced_accuracy"] >= BALANCED_BAR
               and comparison["shifted_quote_fraction"] >= NULL_BAR)
    per_cell = []
    for book in books:
        for law in LAWS:
            cell = {arm: [r for r in rows[arm] if r["book"] == book.number and r["law"] == law] for arm in ARMS}
            per_cell.append(dict(book=book.number, law=law, **rates(cell, null, rule)))
    write("HELDOUT.json", dict(arms=rows, shifted=null))
    write("STAGE2.json", dict(powered=powered, rule=rule, comparison=comparison, per_cell=per_cell,
                             inventory=inventory, freeze_revision=revision, heldout_pin=pin(OUT / "HELDOUT.json"),
                             eye_statistic_calls=0))
    event(2, "checkpoint", cpu_seconds=round(cpu() - started, 3), powered=powered, comparison=comparison)


def main(args):
    if args == ["stage1"]:
        stage1()
    elif len(args) == 2 and args[0] == "stage2":
        stage2(args[1])
    elif len(args) == 2 and args[0] == "stage3":
        from fs1883_read import stage3
        stage3(args[1])
    else:
        raise SystemExit("Use stage0, stage1, stage2 FREEZE_REV, or stage3 FREEZE_REV")
