"""Replicate the pairwise naming result in an independent Finnish novel."""

import argparse
from collections import Counter
import itertools
from math import fsum
import re
import unicodedata

from common import (
    ALPHABET, LENGTHS, NAME_NONE, NOTE, OUT, RESULTS, ROOT,
    TicketCap, dump, load, pack, phase, pin, stream, unpack, utc,
)
from interaction import PERMUTATIONS, check_numbers, forecasts, literal_call, selectors
from orders import audit_domain, indicator_bases, operators, stored_operators
from packets import WindowDraws, bodies, disclose, encode_source, hidden_names, historical
from decoys import book_runes, tokenize
from replay import (
    Literal, StartReplay, decode_rows, epic, naming_menu, normalize, plans, replay_cipher, sign_test,
)
from score import Tetragrams, tables_for


DATA = OUT.parent / "novel"
TEXT = DATA.parent / "pg11940.txt"
SOURCE = "https://www.gutenberg.org/cache/epub/11940/pg11940.txt"
EXPECTED_SHA256 = "b87d2858e94d87c346b99efc3a8346c8344d2a0a99ed0ca2eb04cba82e313db7"
HEADS = ("ENSIMMÄINEN", "TOINEN", "KOLMAS", "NELJÄS", "VIIDES", "KUUDES", "SEITSEMÄS", "KAHDEKSAS",
         "YHDEKSÄS", "KYMMENES", "YHDESTOISTA", "KAHDESTOISTA", "KOLMASTOISTA", "NELJÄSTOISTA")


def file(kind, ticket):
    return DATA / f"{ticket:02d}.{kind}.json.gz"


def ledger(kind):
    return OUT / f"novel_{kind}.json"


def source_chunks():
    metadata = pin(TEXT)
    assert metadata["sha256"] == EXPECTED_SHA256 and metadata["bytes"] == 691477
    raw = unicodedata.normalize("NFC", TEXT.read_text(encoding="utf-8-sig"))
    segment = raw.split("*** START OF THE PROJECT GUTENBERG EBOOK", 1)[1]
    segment = segment.split("*** END OF THE PROJECT GUTENBERG EBOOK", 1)[0]
    split = re.split(r"^([A-ZÄÖ]+) LUKU$", segment, flags=re.MULTILINE)
    assert tuple(split[1::2]) == HEADS
    return [" ".join(tokenize(body)) for body in split[2::2]]


def independent_source():
    lines = TEXT.read_text(encoding="utf-8-sig").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("*** START OF THE PROJECT GUTENBERG EBOOK"))
    end = next(i for i, line in enumerate(lines) if line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK"))
    markers = {heading + " LUKU" for heading in HEADS}
    heads = [i for i in range(start, end) if lines[i].strip() in markers]
    assert tuple(lines[i].strip() for i in heads) == tuple(h + " LUKU" for h in HEADS)
    return [normalize(lines[a + 1:b]) for a, b in zip(heads, heads[1:] + [end])]


def prepare():
    DATA.mkdir(exist_ok=False)
    chunks = source_chunks()
    minimum = 2 * sum(map(len, chunks)) // 3
    cursor = 0
    eligible = []
    for i, text in enumerate(chunks, 1):
        split = max(0, minimum - cursor)
        if split < len(text):
            eligible.append((i, split, text[split:]))
        cursor += len(text)
    rng = stream("follow7", "windows")
    draws = WindowDraws([body for _, _, body in eligible])
    train = book_runes("FI")[0][:16]
    table_path = DATA / "train.json.gz"
    pack(table_path, train)
    hidden = hidden_names(train, ALPHABET)
    projectors, _ = operators()
    dump(DATA / "freeze.json", dict(utc=utc(), note=pin(ROOT / NOTE), script=pin(ROOT / "scripts/work/W305/novel.py"),
                                    source=pin(TEXT), url=SOURCE, training=pin(table_path),
                                    chapters=list(map(len, chunks)), heldout=[(n, at, len(body)) for n, at, body in eligible],
                                    operators=stored_operators(projectors)))
    encoder = historical()

    def work(ticket):
        law = encoder["single83"](stream("follow7", "key", ticket), len(ALPHABET))
        ring = encoder["ring_key"](law)
        assert encoder["ring_legal"](ring)
        by_name = {v: i for i, v in enumerate(ring["lambda_"]) if v >= 0}
        text, positions = [], []
        for width in LENGTHS:
            try:
                line, (part, at, span) = draws.draw(width, rng)
            except RuntimeError as err:
                raise TicketCap(str(err)) from err
            chapter, origin, _ = eligible[part]
            text.append(line)
            positions.append((chapter, origin + at, span))
        vector = encode_source(text, ALPHABET, by_name)
        cipher = encoder["encrypt_ring"](ring, list(bodies(vector)))
        assert all(a != b for row in cipher for a, b in zip(row, row[1:]))
        packet = dict(language="FI", sites=sorted(by_name.values()), hidden_names=hidden,
                      mapping=disclose(ring, hidden), vector=vector.hex())
        path, target = file("input", ticket), file("answer", ticket)
        pack(path, packet)
        pack(target, dict(key=law, ring=ring, text=text, positions=positions, ciphertext=cipher))
        return dict(disclosure=pin(path), evaluator=pin(target))

    phase("novel_prepare", None, work)


def derangement(ticket, hidden):
    menu = [p for p in itertools.permutations(hidden) if all(a != b for a, b in zip(p, hidden))]
    return stream("follow7", "chart", ticket).choice(menu)


def score():
    reference = {row["ticket"]: row for row in load(ledger("prepare"))["tickets"]}
    train = unpack(DATA / "train.json.gz")
    model = Tetragrams(train, ALPHABET)
    projectors, relative = operators()
    matrices = {str(k): [[float(v["kernel"][u]) for u in row] for row in relative] for k, v in projectors.items()}

    def work(ticket):
        src = file("input", ticket)
        assert pin(src) == reference[ticket]["disclosure"]
        packet = unpack(src)
        hidden, tables = tables_for(packet)
        wrong = derangement(ticket, hidden)
        donor_swap = bytes.maketrans(bytes(hidden), bytes(wrong))
        rows = decode_rows(packet["vector"])
        recorded = []
        masks = ("full", "exact_single", "exact_multi")
        for target, row in enumerate(rows):
            donor = rows[(target + 1) % 9][32:64]
            grams, mask_table = selectors(donor, hidden)
            held_sites = [s for s in row if s in hidden]
            held = [bytes(table[s] for s in held_sites) for table in tables]
            terms = [[model.log(gram.translate(table)) for gram in grams] for table in tables]
            wrong_grams = [gram.translate(donor_swap) for gram in grams]
            crossed = [[model.log(gram.translate(table)) for gram in wrong_grams] for table in tables]
            base, controls = {}, {}
            for name in masks:
                offsets = mask_table[name]
                for columns, result in ((terms, base), (crossed, controls)):
                    values = [fsum(column[i] for i in offsets) / len(offsets) for column in columns] if offsets else []
                    result[name] = dict(scores=values, **forecasts(values, held))
            full = base["full"]["scores"]
            orders = dict(full=base["full"])
            for name, matrix in matrices.items():
                scores = [fsum(v * w for v, w in zip(row, full)) for row in matrix]
                orders[name] = dict(scores=scores, **forecasts(scores, held))
            shape = Counter(len(set(gram) & set(hidden)) for gram in grams)
            recorded.append(dict(orders=orders, shape=shape, exact={k: base[k] for k in masks[1:]},
                                 wrong=controls, starts={k: mask_table[k] for k in masks}))
        target = file("forecast", ticket)
        pack(target, dict(folds=recorded, wrong_chart=wrong))
        return dict(forecast=pin(target), disclosure=pin(src))

    phase("novel_seal", "novel_prepare", work)


def audit_masks(packet, report, ticket, model):
    hidden, chart = naming_menu(packet)
    rows = decode_rows(packet["vector"])
    order = derangement(ticket, hidden)
    assert list(order) == report["wrong_chart"]
    changed = dict(zip(hidden, order))
    branches = Counter()
    largest = 0.0
    for target, (row, selected) in enumerate(zip(rows, report["folds"])):
        donor = rows[(target + 1) % 9][32:64]
        _, _, replayed = plans(donor, hidden, stream("follow7", "audit", target))
        starts = {k: replayed[k][0] for k in ("full", "exact_single", "exact_multi")}
        assert starts == selected["starts"]
        for label in ("exact", "wrong"):
            names = chart if label == "exact" else [{s: t[changed.get(s, s)] for s in packet["sites"]} for t in chart]
            for arm, outcome in selected[label].items():
                offsets = starts[arm]
                scores = []
                if offsets:
                    for assignment in names:
                        named = "".join(ALPHABET[assignment[s]] for s in donor)
                        scores.append(sum(model.weight(named[p:p + 4]) for p in offsets) / len(offsets))
                largest = max(largest, check_numbers(scores, outcome["scores"]))
                assert literal_call(scores, chart, row, hidden) == {k: outcome[k] for k in ("picks", "calls")}
                branches.update(scores=len(scores), calls=sum(s in hidden for s in row))
    return dict(checks=branches, maximum_error=largest)


def audit(digest):
    assert pin(ledger("seal"))["sha256"] == digest
    sealed = {row["ticket"]: row for row in load(ledger("seal"))["tickets"]}
    train = epic()[:16]
    assert train == unpack(DATA / "train.json.gz")
    model = Literal(train)
    projectors, relative = operators()
    matrices = {k: [[proj["kernel"][p] for p in row] for row in relative] for k, proj in projectors.items()}
    bases, checked, error = indicator_bases(matrices)
    ranks = {k: len(v) for k, v in bases.items()}
    assert ranks == {k: row["rank"] for k, row in projectors.items()}
    dump(DATA / "certificate.json", dict(ranks=ranks, indicators=checked, residual_error=error))

    def work(ticket):
        src, result = file("input", ticket), file("forecast", ticket)
        assert pin(src) == sealed[ticket]["disclosure"] and pin(result) == sealed[ticket]["forecast"]
        packet, report = unpack(src), unpack(result)
        return dict(orders=audit_domain(packet, report["folds"], model, bases),
                    masks=audit_masks(packet, report, ticket, model))

    phase("novel_audit", "novel_seal", work)


def draw_independently():
    chunks = independent_source()
    freeze = load(DATA / "freeze.json")
    assert list(map(len, chunks)) == freeze["chapters"]
    boundary = 2 * sum(map(len, chunks)) // 3
    positions = []
    for chapter, row in enumerate(chunks, 1):
        offset = max(0, boundary)
        if offset < len(row):
            positions.append((chapter, offset, len(row), row))
        boundary -= len(row)
    assert [[i, start, end - start] for i, start, end, _ in positions] == freeze["heldout"]
    schedule = StartReplay("prose", positions)
    schedule.rng = stream("follow7", "windows")
    cases = {}
    for ticket in range(1, 25):
        draws = []
        for width in LENGTHS:
            selected = schedule.draw(width)
            if selected is None:
                break
            draws.append(selected)
        cases[ticket] = draws
    return cases


def grade(packet, answer, report):
    hidden, _ = naming_menu(packet)
    accurate, shape, exposed = {}, Counter(), Counter()
    for row, text, fold in zip(decode_rows(packet["vector"]), answer["text"], report["folds"]):
        expected = [ALPHABET.index(name) for token, name in zip(row, text) if token in hidden]
        assert expected == [answer["ring"]["lambda_"][s] for s in row if s in hidden]
        shape.update(fold["shape"])
        exact = bool(fold["starts"]["exact_single"])
        if exact:
            exposed.update(folds=1)
        entries = fold["orders"] | fold["exact"] | {"wrong_" + k: v for k, v in fold["wrong"].items()}
        for name, record in entries.items():
            if "exact" in name and not exact:
                continue
            calls = bytes.fromhex(record["calls"])
            assert len(calls) == len(expected)
            accurate.setdefault(name, Counter()).update(cells=len(expected), called=sum(a != NAME_NONE for a in calls),
                                                         correct=sum(a == b for a, b in zip(calls, expected)))
    return dict(arms=accurate, shape=shape, matched=exposed)


def reveal(digest):
    assert pin(ledger("audit"))["sha256"] == digest
    prepared = {r["ticket"]: r for r in load(ledger("prepare"))["tickets"]}
    sealed = {r["ticket"]: r for r in load(ledger("seal"))["tickets"]}
    expected = draw_independently()

    def work(ticket):
        src, gold, predictions = (file(k, ticket) for k in ("input", "answer", "forecast"))
        assert pin(src) == sealed[ticket]["disclosure"] == prepared[ticket]["disclosure"]
        assert pin(gold) == prepared[ticket]["evaluator"] and pin(predictions) == sealed[ticket]["forecast"]
        pkt, answer, forecast = unpack(src), unpack(gold), unpack(predictions)
        assert expected[ticket] == list(zip(answer["positions"], answer["text"]))
        checked = replay_cipher(answer["key"], answer["ring"], pkt, answer)
        return dict(grades=grade(pkt, answer, forecast), cells=checked, positions=answer["positions"])

    tickets = phase("novel_reveal", "novel_audit", work)
    complete = [r for r in tickets if r["status"] == "complete"]
    arms, shape, pair, differences = {}, Counter(), Counter(), []
    for row in complete:
        grade_row = row["grades"]
        pair.update(grade_row["matched"])
        shape.update(grade_row["shape"])
        for arm, tally in grade_row["arms"].items():
            arms.setdefault(arm, Counter()).update(tally)
        differences.append(grade_row["arms"]["2"]["correct"] - grade_row["arms"]["1"]["correct"])
    gain = sum(differences) / arms["2"]["cells"]
    shortfall = (arms["full"]["correct"] - arms["2"]["correct"]) / arms["2"]["cells"]
    tail = sign_test(differences)
    qualifies = len(complete) >= 18 and gain >= .04 and shortfall <= .02 and tail["p"] <= .05
    dump(RESULTS / "novel.json", dict(
        complete=len(complete), gain=gain, shortfall=shortfall, qualifies=qualifies, arms=arms, shape=shape,
        matched=pair, tail=tail, differences=differences, tickets=tickets, audit=load(ledger("audit"))["tickets"],
        source=load(DATA / "freeze.json"), certificate=load(DATA / "certificate.json"),
        records=[pin(ledger(kind)) for kind in ("prepare", "seal", "audit", "reveal")]))
    print("gain", gain, "gap", shortfall, "qualifies", qualifies, tail, flush=True)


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
