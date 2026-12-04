"""Fresh test of the interaction order needed for same-window naming."""

import argparse
from collections import Counter
from fractions import Fraction
import itertools
from math import comb, fsum, sqrt

from common import (
    ALPHABET, DOMAINS, LENGTHS, NAME_NONE, NOTE, OUT, RESULTS, ROOT,
    TicketCap, dump, load, pack, phase, pin, stream, unpack, utc,
)
from interaction import (
    PERMUTATIONS, PERM_IDS, check_numbers, forecasts, literal_call,
)
from decoys import book_runes
from experiment import read_tales, split_chapters
from packets import WindowDraws, bodies, disclose, encode_source, hidden_names, historical
from replay import Literal, decode_rows, epic, naming_menu, replay_cipher, sign_test, source_replay
from score import Tetragrams, tables_for


DATA = OUT.parent / "orders"
LEVELS = (1, 2, 3)


def file(kind, ticket):
    return DATA / f"{ticket:02d}.{kind}.json.gz"


def ledger(kind):
    return OUT / f"orders_{kind}.json"


def earlier_starts():
    rows = [load(RESULTS / f"{source}.json")["tickets"] for source in ("primary", "interaction")]
    return {d: [position for cohort in rows for row in cohort for position in row["positions"][d]]
            for d in DOMAINS}


def relative_indices():
    inverse = [tuple(p.index(i) for i in range(5)) for p in PERMUTATIONS]
    return [[PERM_IDS[tuple(back[i] for i in p)] for p in PERMUTATIONS] for back in inverse]


def convolution(left, right, relative):
    return [sum(c * right[section[i]] for c, section in zip(left, relative) if c)
            for i in range(len(PERMUTATIONS))]


def exact_fit(columns, target):
    """Solve an overdetermined system over the rationals, or return no solution."""
    work = [[Fraction(col[i]) for col in columns] + [Fraction(value)] for i, value in enumerate(target)]
    for j in range(len(columns)):
        pivot = next(r for r in range(j, len(work)) if work[r][j])
        work[j], work[pivot] = work[pivot], work[j]
        row = work[j]
        work[j] = [v / row[j] for v in row]
        for r, values in enumerate(work):
            if r != j and values[j]:
                work[r] = [a - values[j] * b for a, b in zip(values, work[j])]
    if any(row[-1] for row in work[len(columns):]):
        return None
    return [row[-1] for row in work[:len(columns)]]


def operators():
    relative = relative_indices()
    result = {}
    identity = [int(i == 0) for i in range(len(PERMUTATIONS))]
    for level in LEVELS:
        kernel = [comb(sum(i == a for i, a in enumerate(p)), level) for p in PERMUTATIONS]
        powers = [kernel]
        for _ in range(7):
            future = convolution(powers[-1], kernel, relative)
            relation = exact_fit(powers, future)
            if relation is not None:
                break
            powers.append(future)
        else:
            raise AssertionError("agreement kernel exceeded the dimension of class functions")
        assert relation[0]
        projection = [(powers[-1][i] - sum(c * p[i] for c, p in zip(relation[1:], powers[:-1]))) / relation[0]
                      for i in range(len(PERMUTATIONS))]
        assert convolution(projection, projection, relative) == projection
        assert convolution(projection, kernel, relative) == kernel
        assert all(projection[relative[i][0]] == projection[i] for i in range(len(relative)))
        for earlier in result.values():
            assert convolution(earlier["kernel"], projection, relative) == earlier["kernel"]
        assert convolution(projection, identity, relative) == projection
        result[level] = dict(kernel=projection, relation=relation, rank=projection[0] * len(PERMUTATIONS))
    return result, relative


def stored_operators(projectors):
    return {str(level): dict(rank=int(row["rank"]), kernel=list(map(str, row["kernel"])),
                             relation=list(map(str, row["relation"])))
            for level, row in projectors.items()}


def prepare():
    DATA.mkdir(exist_ok=False)
    previous = earlier_starts()
    runes, _ = book_runes("FI")
    anthology, _ = read_tales()
    parts = dict(prose=split_chapters(anthology)["eval"],
                 verse=[(i, 0, text) for i, text in enumerate(runes, 1) if i >= 26])
    draws, states = {}, {}
    for d, chunks in parts.items():
        by_section = {section: (i, start) for i, (section, start, _) in enumerate(chunks)}
        reserved = []
        for number, start, width in previous[d]:
            i, origin = by_section[number]
            reserved.append((i, start - origin, width))
        draws[d] = WindowDraws([text for _, _, text in chunks], occupied=reserved)
        states[d] = stream("follow5", "windows", d)
    encoder = historical()
    withheld = hidden_names(runes[:16], ALPHABET)
    projectors, _ = operators()
    training = DATA / "train.json.gz"
    pack(training, runes[:16])
    dump(DATA / "freeze.json", dict(utc=utc(), note=pin(ROOT / NOTE),
                                    runner=pin(ROOT / "scripts/work/W305/orders.py"),
                                    training=pin(training), operators=stored_operators(projectors)))

    def work(ticket):
        law = encoder["single83"](stream("follow5", "key", ticket), len(ALPHABET))
        ring = encoder["ring_key"](law)
        assert encoder["ring_legal"](ring)
        by_name = {v: i for i, v in enumerate(ring["lambda_"]) if v >= 0}
        public = dict(language="FI", sites=sorted(by_name.values()), hidden_names=withheld,
                      mapping=disclose(ring, withheld))
        packets, answer = {}, {}
        missing = []
        for d in DOMAINS:
            text, positions = [], []
            try:
                for width in LENGTHS:
                    body, (part, at, n) = draws[d].draw(width, states[d])
                    section, start, _ = parts[d][part]
                    text.append(body)
                    positions.append((section, at + start, n))
            except RuntimeError as err:
                missing.append(str(err))
                continue
            vector = encode_source(text, ALPHABET, by_name)
            encrypted = encoder["encrypt_ring"](ring, list(bodies(vector)))
            assert all(a != b for row in encrypted for a, b in zip(row, row[1:]))
            packets[d] = dict(vector=vector.hex(), **public)
            answer[d] = dict(text=text, positions=positions, ciphertext=encrypted)
        if missing:
            raise TicketCap("; ".join(missing))
        inp, gold = file("input", ticket), file("answer", ticket)
        pack(inp, packets)
        pack(gold, dict(key=law, ring=ring, **answer))
        return dict(disclosure=pin(inp), evaluator=pin(gold))

    phase("orders_prepare", None, work)


def score():
    reference = {row["ticket"]: row for row in load(ledger("prepare"))["tickets"]}
    model = Tetragrams(unpack(DATA / "train.json.gz"), ALPHABET)
    operators_by_order, relative = operators()
    assert stored_operators(operators_by_order) == load(DATA / "freeze.json")["operators"]
    matrices = {str(level): [[float(row["kernel"][u]) for u in section] for section in relative]
                for level, row in operators_by_order.items()}

    def work(ticket):
        source = file("input", ticket)
        assert pin(source) == reference[ticket]["disclosure"]
        report = {}
        for d, packet in unpack(source).items():
            hidden, tables = tables_for(packet)
            rows = decode_rows(packet["vector"])
            folds = []
            for target, row in enumerate(rows):
                donor = rows[(target + 1) % 9][32:64]
                grams = [donor[p:p + 4] for p in range(29)]
                sites = [s for s in row if s in hidden]
                calls = [bytes(table[s] for s in sites) for table in tables]
                true_scores = [fsum(model.log(gram.translate(table)) for gram in grams) / len(grams)
                               for table in tables]
                orders = dict(full=dict(scores=true_scores, **forecasts(true_scores, calls)))
                for name, kernel in matrices.items():
                    means = [fsum(v * w for v, w in zip(basis, true_scores)) for basis in kernel]
                    orders[name] = dict(scores=means, **forecasts(means, calls))
                shape = Counter(len(set(gram) & set(hidden)) for gram in grams)
                folds.append(dict(shape=shape, orders=orders))
            report[d] = folds
        target = file("forecast", ticket)
        pack(target, report)
        return dict(forecast=pin(target), disclosure=pin(source))

    phase("orders_seal", "orders_prepare", work)


def literal_indicators():
    for level in LEVELS:
        for sites in itertools.combinations(range(5), level):
            classes = {}
            for i, p in enumerate(PERMUTATIONS):
                bindings = tuple(p[s] for s in sites)
                classes.setdefault(bindings, set()).add(i)
            yield level, sites, classes


def indicator_bases(matrices):
    """Independent Gram–Schmidt on literal partial-binding indicator vectors."""
    basis, by_level = [], {}
    checked, maximum = 0, 0.0
    current = 1
    for level, sites, classes in literal_indicators():
        if level != current:
            by_level[current] = basis[:]
            current = level
        for indices in classes.values():
            actual = [float(i in indices) for i in range(len(PERMUTATIONS))]
            # This exact check certifies the numerical basis against the rational map.
            exact = [sum(section[i] for i in indices) for section in matrices[level]]
            assert exact == actual
            values = actual[:]
            for _ in range(2):
                for earlier in basis:
                    multiplier = fsum(a * b for a, b in zip(values, earlier))
                    values = [a - multiplier * b for a, b in zip(values, earlier)]
            norm = sqrt(fsum(v * v for v in values))
            if norm > 1e-8:
                basis.append([v / norm for v in values])
            else:
                maximum = max(maximum, norm)
            checked += 1
    by_level[current] = basis
    return by_level, checked, maximum


def audit_domain(packet, folds, model, bases):
    hidden, chart = naming_menu(packet)
    rows = decode_rows(packet["vector"])
    check = Counter()
    largest = 0.0
    for target, (row, selected) in enumerate(zip(rows, folds)):
        donor = rows[(target + 1) % 9][32:64]
        texts = ["".join(ALPHABET[t[s]] for s in donor) for t in chart]
        weights = [[model.weight(text[start:start + 4]) for text in texts] for start in range(29)]
        raw = [sum(terms) / len(terms) for terms in zip(*weights)]
        shape = Counter()
        for start, terms in enumerate(weights):
            support = [i for i, s in enumerate(hidden) if s in donor[start:start + 4]]
            shape[str(len(support))] += 1
            by_bindings = {}
            for i, p in enumerate(PERMUTATIONS):
                key = tuple(p[j] for j in support)
                assert by_bindings.setdefault(key, terms[i]) == terms[i]
            # Each key is the indicator audited by the independent basis check.
            check.update(window_membership=sum(len(support) <= level for level in LEVELS))
        assert dict(shape) == selected["shape"]
        for level, saved in selected["orders"].items():
            if level == "full":
                scores = raw
            else:
                basis = bases[int(level)]
                coefficients = [sum(a * b for a, b in zip(v, raw)) for v in basis]
                scores = [sum(a * b[i] for a, b in zip(coefficients, basis))
                          for i in range(len(raw))]
            largest = max(largest, check_numbers(scores, saved["scores"]))
            assert literal_call(scores, chart, row, hidden) == {k: saved[k] for k in ("picks", "calls")}
            check.update(scores=len(scores), calls=sum(s in hidden for s in row))
    return dict(checks=check, maximum_error=largest)


def audit(digest):
    assert pin(ledger("seal"))["sha256"] == digest
    references = {r["ticket"]: r for r in load(ledger("seal"))["tickets"]}
    freeze = load(DATA / "freeze.json")
    full_training = epic()[:16]
    assert full_training == unpack(DATA / "train.json.gz") and freeze["training"] == pin(DATA / "train.json.gz")
    model = Literal(full_training)
    projections, indices = operators()
    matrices = {k: [[proj["kernel"][p] for p in row] for row in indices] for k, proj in projections.items()}
    bases, checked, residual = indicator_bases(matrices)
    ranks = {k: len(v) for k, v in bases.items()}
    assert ranks == {k: a["rank"] for k, a in projections.items()}
    dump(DATA / "certificate.json", dict(ranks=ranks, indicators=checked, residual=residual,
                                         projectors=stored_operators(projections)))

    def work(ticket):
        src, target = file("input", ticket), file("forecast", ticket)
        assert pin(src) == references[ticket]["disclosure"] and pin(target) == references[ticket]["forecast"]
        packets, report = unpack(src), unpack(target)
        return dict(audit={d: audit_domain(packets[d], report[d], model, bases) for d in DOMAINS})

    phase("orders_audit", "orders_seal", work)


def draw_independently():
    parts, earlier = source_replay(), earlier_starts()
    for d in DOMAINS:
        picks = parts[d]
        picks.rng = stream("follow5", "windows", d)
        origin = {section: start for section, start, _, _ in picks.parts}
        for section, offset, width in earlier[d]:
            start = offset - origin[section]
            assert not any(picks.used[section][start:start + width])
            picks.used[section][start:start + width] = bytes([1]) * width
    expected = {}
    for ticket in range(1, 25):
        expected[ticket] = {}
        for d in DOMAINS:
            received = []
            for width in LENGTHS:
                draw = parts[d].draw(width)
                if draw is None:
                    break
                received.append(draw)
            expected[ticket][d] = received
    return expected


def grade(packet, answer, folds, ring):
    hidden, _ = naming_menu(packet)
    totals, shapes = {}, Counter()
    for row, body, fold in zip(decode_rows(packet["vector"]), answer["text"], folds):
        shapes.update(fold["shape"])
        truth = [ALPHABET.index(name) for name, site in zip(body, row) if site in hidden]
        assert truth == [ring["lambda_"][s] for s in row if s in hidden]
        for order, outcome in fold["orders"].items():
            prediction = bytes.fromhex(outcome["calls"])
            assert len(prediction) == len(truth)
            totals.setdefault(order, Counter()).update(cells=len(truth), called=sum(a != NAME_NONE for a in prediction),
                                                       correct=sum(a == b for a, b in zip(prediction, truth)))
    return dict(arms=totals, shape=shapes)


def reveal(digest):
    assert pin(ledger("audit"))["sha256"] == digest
    planned = draw_independently()
    prepared = {r["ticket"]: r for r in load(ledger("prepare"))["tickets"]}
    sealed = {r["ticket"]: r for r in load(ledger("seal"))["tickets"]}

    def work(ticket):
        inp, gold, predictions = (file(k, ticket) for k in ("input", "answer", "forecast"))
        assert pin(inp) == prepared[ticket]["disclosure"] == sealed[ticket]["disclosure"]
        assert pin(gold) == prepared[ticket]["evaluator"] and pin(predictions) == sealed[ticket]["forecast"]
        original, answers, forecast = unpack(inp), unpack(gold), unpack(predictions)
        checked, counts, positions = 0, {}, {}
        for d in DOMAINS:
            packet, answer = original[d], answers[d]
            assert planned[ticket][d] == list(zip(answer["positions"], answer["text"]))
            checked += replay_cipher(answers["key"], answers["ring"], packet, answer)
            counts[d] = grade(packet, answer, forecast[d], answers["ring"])
            positions[d] = answer["positions"]
        return dict(physical=checked, domains=counts, positions=positions)

    rows = phase("orders_reveal", "orders_audit", work)
    complete = [r for r in rows if r["status"] == "complete"]
    totals = {}
    for d in DOMAINS:
        arms, shape, differences = {}, Counter(), []
        for row in complete:
            grade_row = row["domains"][d]
            shape.update(grade_row["shape"])
            counts = grade_row["arms"]
            for order, item in counts.items():
                arms.setdefault(order, Counter()).update(item)
            differences.append(counts["2"]["correct"] - counts["1"]["correct"])
        totals[d] = dict(arms=arms, shape=shape, tail=sign_test(differences))
    prose = totals["prose"]["arms"]
    gain = (prose["2"]["correct"] - prose["1"]["correct"]) / prose["2"]["cells"]
    shortfall = (prose["full"]["correct"] - prose["2"]["correct"]) / prose["2"]["cells"]
    qualifies = len(complete) >= 18 and gain >= .04 and shortfall <= .02 and totals["prose"]["tail"]["p"] <= .05
    audit_path = ledger("audit")
    dump(RESULTS / "orders.json", dict(
        totals=totals, gain=gain, shortfall=shortfall, qualifies=qualifies, completed=len(complete),
        tickets=rows, audit=load(audit_path)["tickets"], certificate=load(DATA / "certificate.json"),
        records=[pin(ledger(k)) for k in ("prepare", "seal", "audit", "reveal")], freeze=pin(DATA / "freeze.json")))
    print("gain", gain, "gap", shortfall, "qualifies", qualifies, totals["prose"]["tail"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "score", "audit", "reveal"))
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    if args.step in ("prepare", "score"):
        {"prepare": prepare, "score": score}[args.step]()
    else:
        if not args.digest:
            parser.error("this stage requires a digest")
        {"audit": audit, "reveal": reveal}[args.step](args.digest)
