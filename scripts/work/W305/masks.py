"""Audit maximal exposure-mask ties and exactly match hidden donor positions."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import sys

from common import (
    ALPHABET, DOMAINS, NAME_NONE, NOTE, OUT, RESULTS, ROOT, TOL,
    dump, file, load, pack, phase, pin, unpack, utc,
)
from benchmark import score_fold
from decoys import book_runes
sys.path.insert(0, str(ROOT / "scripts/work/W305"))
from replay import Literal, decode_rows, epic, naming_menu, sign_test
from score import Tetragrams, tables_for


def leading_plans(donor, hidden):
    """Enumerate disjoint sets directly, indexing them by exposed offsets."""
    grain = [tuple(p for p in range(i, i + 4) if donor[p] in hidden) for i in range(29)]
    menus = []
    for singly in (True, False):
        eligible = [i for i, offsets in enumerate(grain) if (len(offsets) == 1 if singly else len(offsets) >= 2)]
        exact, positions = defaultdict(list), defaultdict(list)
        pending = [((), (), eligible)]
        while pending:
            starts, exposed, left = pending.pop()
            signature = tuple(sum(donor[p] == s for p in exposed) for s in hidden)
            exact[signature].append(starts)
            positions[exposed].append(starts)
            for i, start in enumerate(left):
                next_starts = [u for u in left[i + 1:] if u >= start + 4]
                pending.append(((*starts, start), exposed + grain[start], next_starts))
        menus.append((exact, positions))
    return menus


def literal_plans(donor, hidden):
    """Independent interval DP retains every set ending before each page offset."""
    masks = []
    for limit in (1, 2):
        prefix = [[()]]
        for hi in range(1, len(donor) + 1):
            start = hi - 4
            after = prefix[-1][:]
            if start >= 0:
                visible = len([p for p, token in enumerate(donor[start:hi]) if token in hidden])
                if min(visible, 2) == limit:
                    after.extend((*earlier, start) for earlier in prefix[start])
            prefix.append(after)
        exact, positions = defaultdict(list), defaultdict(list)
        for starts in prefix[-1]:
            flags = sum(1 << p for i in starts for p in range(i, i + 4) if donor[p] in hidden)
            cells = tuple(p for p in range(len(donor)) if (flags >> p) & 1)
            signature = Counter(donor[p] for p in cells)
            exact[tuple(signature[s] for s in hidden)].append(starts)
            positions[cells].append(starts)
        masks.append((exact, positions))
    return masks


def summarize_plans(menus):
    (left, left_positions), (right, right_positions) = menus
    exposure = left.keys() & right.keys()
    best_n = max(map(sum, exposure))
    exact = [[e, sorted(left[e]), sorted(right[e])] for e in sorted(exposure) if sum(e) == best_n]
    positions = left_positions.keys() & right_positions.keys()
    common = min(positions, key=lambda p: (-len(p), p))
    starts = [min(table[common]) for table in (left_positions, right_positions)]
    sets = dict(pos_single=[starts[0]], pos_multi=[starts[1]],
                reverse_single=[starts[0]], reverse_multi=[starts[1]])
    if best_n:
        sets["single"] = sorted({m for _, singles, _ in exact for m in singles})
        sets["multi"] = sorted({m for _, _, multiples in exact for m in multiples})
    return exact, common, sets


def json_lists(value):
    if isinstance(value, dict):
        return {key: json_lists(row) for key, row in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_lists(row) for row in value]
    return value


def score_domain(packet, model):
    hidden, tables = tables_for(packet)
    rows = decode_rows(packet["vector"])
    result = []
    for target, row in enumerate(rows):
        donor = rows[(target + 1) % 9][32:64]
        maxima, positions, groups = summarize_plans(leading_plans(donor, hidden))
        grams = [donor[i:i + 4] for i in range(29)]
        scores = score_fold(grams, groups, tables, model, bytes(range(256)), row, hidden)
        result.append(dict(maxima=maxima, positions=positions, scores=scores))
    return result


def generate():
    model = Tetragrams(book_runes("FI")[0][:16], ALPHABET)
    manifest = OUT / "mask_freeze.json"
    dump(manifest, dict(utc=utc(), primary=pin(RESULTS / "primary.json"),
                        runner=pin(ROOT / "scripts/work/W305/masks.py"), protocol=pin(ROOT / NOTE)))
    prepared = {r["ticket"]: r for r in load(OUT / "prepare.json")["tickets"]}

    def work(ticket):
        src = file("input", ticket)
        assert prepared[ticket]["solver"] == pin(src)
        payload = load(src)
        report = {d: score_domain(payload["packets"][d], model) for d in DOMAINS}
        target = file("mask_scores", ticket, True)
        pack(target, report)
        return dict(score_seal=pin(target), disclosure=pin(src))

    phase("mask_seal", "reveal", work)


def verify_domain(packet, sealed, model):
    hidden, tables = naming_menu(packet)
    rows = decode_rows(packet["vector"])
    compared = Counter()
    error = 0.0
    for target, (row, fold) in enumerate(zip(rows, sealed)):
        donor = rows[(target + 1) % 9][32:64]
        maxima, positions, groups = summarize_plans(literal_plans(donor, hidden))
        assert json_lists(maxima) == fold["maxima"] and list(positions) == fold["positions"]
        # The strict tie menu has two independently constructed paths:
        # only permitted starts, and literal coverage of each counted cell.
        for signature, left, right in maxima:
            for arm in (left, right):
                for starts in arm:
                    letters = [donor[p] for start in starts for p in range(start, start + 4)]
                    assert tuple(letters.count(site) for site in hidden) == signature
            compared.update(signatures=bool(sum(signature)), combinations=len(left) * len(right))
        assert set(groups) == set(fold["scores"])
        candidates = ["".join(ALPHABET[t[s]] for s in donor) for t in tables]
        held = [[t[s] for s in row if s in hidden] for t in tables]
        for arm, plans in groups.items():
            stored = fold["scores"][arm]
            assert len(stored) == len(plans)
            for offsets, outcome in zip(plans, stored):
                assert list(offsets) == outcome["starts"]
                scores = []
                if offsets:
                    for text in candidates:
                        grams = [text[i:i + 4] for i in offsets]
                        if arm.startswith("reverse"):
                            grams = [gram[::-1] for gram in grams]
                        scores.append(sum(model.weight(g) for g in grams) / len(offsets))
                if scores:
                    error = max(error, max(abs(a - b) for a, b in zip(scores, outcome["scores"])))
                assert len(scores) == len(outcome["scores"])
                winners = [i for i, v in enumerate(scores) if max(scores) - v <= TOL]
                calls = []
                for p in range(len(held[0])):
                    found = {held[i][p] for i in winners}
                    calls.append(min(found) if len(found) == 1 else NAME_NONE)
                assert bytes(calls).hex() == outcome["calls"] and winners == outcome["winners"]
                compared.update(scores=len(scores), calls=len(calls), masks=1)
    assert error < TOL
    return dict(compared), error


def audit(digest):
    seal_path = OUT / "mask_seal.json"
    assert pin(seal_path)["sha256"] == digest
    sealed = {r["ticket"]: r for r in load(seal_path)["tickets"]}
    model = Literal(epic()[:16])

    def work(ticket):
        path, scores_path = file("input", ticket), file("mask_scores", ticket, True)
        assert pin(path) == sealed[ticket]["disclosure"]
        assert pin(scores_path) == sealed[ticket]["score_seal"]
        inputs, reports = load(path)["packets"], unpack(scores_path)
        return dict(checks={d: verify_domain(inputs[d], reports[d], model) for d in DOMAINS})

    phase("mask_audit", "mask_seal", work)


def correct(outcome, truth):
    calls = bytes.fromhex(outcome["calls"])
    assert len(calls) == len(truth)
    return sum(a == b for a, b in zip(calls, truth))


def grade_domain(packet, report, primary, gold):
    hidden, _ = naming_menu(packet)
    rows = decode_rows(packet["vector"])
    position = Counter()
    envelope = Counter()
    average_gain = Fraction()
    strata = {}
    for row, fold, baseline in zip(rows, report, primary["folds"]):
        truth = [gold[site] for site in row if site in hidden]
        if fold["positions"]:
            position.update(cells=len(truth), folds=1, occurrences=len(fold["positions"]))
            for arm in ("pos_single", "pos_multi", "reverse_single", "reverse_multi"):
                position[arm] += correct(fold["scores"][arm][0], truth)
            bucket = strata.setdefault(len(fold["positions"]), Counter())
            bucket.update(folds=1, cells=len(truth),
                          single=correct(fold["scores"]["pos_single"][0], truth),
                          multi=correct(fold["scores"]["pos_multi"][0], truth))
        if not any(fold["maxima"][0][0]):
            assert not any(baseline["counts"])
            continue
        by_mask = {a: {tuple(record["starts"]): correct(record, truth) for record in fold["scores"][a]}
                   for a in ("single", "multi")}
        extremes, deltas = [], []
        for signature, one, many in fold["maxima"]:
            a = [by_mask["single"][tuple(key)] for key in one]
            b = [by_mask["multi"][tuple(key)] for key in many]
            low, high = min(b) - max(a), max(b) - min(a)
            direct = [v - u for u, v in product(a, b)]
            delta = Fraction(sum(b), len(b)) - Fraction(sum(a), len(a))
            assert (low, high, delta) == (min(direct), max(direct), Fraction(sum(direct), len(direct)))
            extremes.append((low, high))
            deltas.append(delta)
        low, high = min(a for a, _ in extremes), max(b for _, b in extremes)
        natural = correct(baseline["arms"]["exact_multi"][0], truth) - correct(baseline["arms"]["exact_single"][0], truth)
        assert low <= natural <= high and sum(fold["maxima"][0][0]) == sum(baseline["counts"])
        envelope.update(cells=len(truth), folds=1, lower=low, upper=high, primary=natural,
                        signatures=len(extremes), masks=sum(len(plans) for plans in by_mask.values()),
                        masks_unanimously_single_better=high < 0, masks_unanimously_multi_better=low > 0)
        average_gain += sum(deltas, Fraction()) / len(deltas)
    return dict(position=position, envelope=envelope, mean_gain=[average_gain.numerator, average_gain.denominator],
                strata=strata)


def reveal(digest):
    audit_path = OUT / "mask_audit.json"
    assert pin(audit_path)["sha256"] == digest
    sealed = {r["ticket"]: r for r in load(OUT / "mask_seal.json")["tickets"]}
    original = {r["ticket"]: r for r in load(OUT / "seal.json")["tickets"]}
    prepared = {r["ticket"]: r for r in load(OUT / "prepare.json")["tickets"]}

    def work(ticket):
        paths = {kind: file(kind, ticket, kind in ("forecasts", "mask_scores"))
                 for kind in ("input", "answer", "forecasts", "mask_scores")}
        assert pin(paths["input"]) == sealed[ticket]["disclosure"]
        assert pin(paths["mask_scores"]) == sealed[ticket]["score_seal"]
        assert pin(paths["answer"]) == prepared[ticket]["evaluator"]
        assert pin(paths["forecasts"]) == original[ticket]["forecasts"]
        payload, answers = load(paths["input"]), load(paths["answer"])
        earlier, later = unpack(paths["forecasts"]), unpack(paths["mask_scores"])
        return dict(domains={d: grade_domain(payload["packets"][d], later[d], earlier[d],
                                             answers["ring"]["lambda_"]) for d in DOMAINS})

    tickets = phase("mask_reveal", "mask_audit", work)
    totals = {}
    for d in DOMAINS:
        grade = [r["domains"][d] for r in tickets if r["status"] == "complete"]
        position, envelope = Counter(), Counter()
        average_gain = Fraction()
        differences = []
        for r in grade:
            position.update(r["position"])
            envelope.update(r["envelope"])
            average_gain += Fraction(*r["mean_gain"])
            if r["position"]["cells"]:
                differences.append(r["position"]["pos_multi"] - r["position"]["pos_single"])
        totals[d] = dict(position=position, envelope=envelope, mean_gain=float(average_gain),
                         position_tail=sign_test(differences))
    pairs = sum(all(r["domains"][d]["position"]["cells"] for d in DOMAINS)
                for r in tickets if r["status"] == "complete")
    records = [pin(OUT / f"mask_{stage}.json") for stage in ("freeze", "seal", "audit", "reveal")]
    dump(RESULTS / "masks.json", dict(totals=totals, matched_pairs=pairs, tickets=tickets,
                                     records=records, audit=load(audit_path)["tickets"]))
    print(pairs, totals, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("score", "audit", "reveal"))
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    if args.step == "score":
        generate()
    else:
        if not args.digest:
            parser.error("this stage requires a digest")
        {"audit": audit, "reveal": reveal}[args.step](args.digest)
