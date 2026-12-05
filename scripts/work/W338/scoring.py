"""Rank every joint candidate without opening the evaluator."""

from itertools import permutations
from math import fsum
import sys

from core import ALPHABET, ARMS, DONOR, HOLDOUT, OUT, ROOT, TOL, file, ledger, load, pack, phase, pin, stream, unpack
sys.path.insert(0, str(ROOT / "scripts/work/W305"))
from orders import operators
from score import Tetragrams, tables_for


def projections(levels=(2,)):
    projectors, relative = operators()
    return {level: [[projectors[level]["kernel"][i] for i in row] for row in relative]
            for level in levels}


def derangement(ticket, domain, hidden):
    allowed = [row for row in permutations(hidden) if all(a != b for a, b in zip(row, hidden))]
    return stream("chart", domain, ticket).choice(allowed)


def chart_donor(crop, hidden, wrong):
    translate = bytearray(range(256))
    for site, changed in zip(hidden, wrong):
        translate[site] = changed
    return crop.translate(bytes(translate))


def full_scores(donor, tables, model):
    grams = [donor[p:p + 4] for p in range(len(donor) - 3)]
    return [fsum(model.log(gram.translate(table)) for gram in grams) / len(grams) for table in tables]


def project(scores, matrix):
    return [fsum(a * b for a, b in zip(row, scores)) for row in matrix]


def pick(matrix, named, holdout=HOLDOUT):
    best = max(map(max, matrix))
    winners = [[i, j] for i, row in enumerate(matrix) for j, score in enumerate(row) if best - score <= TOL]
    entries = [named[i][j] for i, j in winners]
    reference = entries[0]
    calls = bytes(reference[p] if all(row[p] == reference[p] for row in entries) else 255 for p in holdout)
    return dict(best=best, winners=winners, calls=calls.hex())


def rank(packet, ticket, domain, model, projector):
    hidden, tables = tables_for(packet)
    wrong = derangement(ticket, domain, hidden)
    scores = {arm: [] for arm in ARMS}
    vectors = list(map(bytes.fromhex, packet["vectors"]))
    for vector in vectors:
        donor = vector[DONOR]
        full = full_scores(donor, tables, model)
        wrong_full = full_scores(chart_donor(donor, hidden, wrong), tables, model)
        scores["full"].append(full)
        scores["wrong_full"].append(wrong_full)
        scores["pairwise"].append(project(full, projector))
        scores["wrong_pairwise"].append(project(wrong_full, projector))
    named = [[vector.translate(table) for table in tables] for vector in vectors]
    return dict(scores=scores, picks={arm: pick(matrix, named) for arm, matrix in scores.items()}, wrong=wrong)


def score():
    freeze = load(ledger("freeze"))
    for entry in freeze["inputs"]:
        path = ROOT / entry["path"]
        if pin(path) == entry:
            continue
        if path.name in ("scoring.py", "audit.py") and path.parent.name == "W338":
            archived = pin(OUT / "preflight" / path.name)
            assert dict(archived, path=entry["path"]) == entry
        else:
            raise AssertionError(f"changed frozen input: {path}")
    model = Tetragrams(unpack(OUT / "train.json.gz"), ALPHABET)
    projector = [[float(v) for v in row] for row in projections()[2]]
    previous = {row["ticket"]: row for row in load(ledger("prepare"))["tickets"]}

    def work(ticket, _deadline):
        inp = file("input", ticket)
        assert pin(inp) == previous[ticket]["input"]
        packets = unpack(inp)
        report = {domain: rank(packet, ticket, domain, model, projector) for domain, packet in packets.items()}
        target = file("forecast", ticket)
        pack(target, report)
        return dict(input=pin(inp), forecast=pin(target))

    phase("seal", "prepare", work)


if __name__ == "__main__":
    score()
