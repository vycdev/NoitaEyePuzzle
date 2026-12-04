"""Fresh crossed-source test of interactions on identical donor evidence."""

import argparse
from collections import Counter
import itertools
from math import fsum
import sys

from common import (
    ALPHABET, DOMAINS, LENGTHS, NAME_NONE, NOTE, OUT, RESULTS, ROOT, TOL,
    TicketCap, dump, load, pack, phase, pin, stream, unpack, utc,
)
from benchmark import read_tales, split_chapters
from decoys import book_runes
from exposure import choose, dp
from packets import WindowDraws, bodies, disclose, encode_source, hidden_names, historical
from score import Tetragrams, tables_for

sys.path.insert(0, str(ROOT / "scripts/work/W305"))
from replay import (
    Literal, decode_rows, epic, grimm, naming_menu, plans, replay_cipher, sign_test, source_replay,
)


DATA = OUT.parent / "interaction"
PERMUTATIONS = list(itertools.permutations(range(5)))
PERM_IDS = {p: i for i, p in enumerate(PERMUTATIONS)}
REFERENCE_DRAWS = 199


def ticket_path(kind, ticket):
    return DATA / f"{ticket:02d}.{kind}.json.gz"


def hist(kind):
    return OUT / f"interaction_{kind}.json"


def process_status(kind):
    return {r["ticket"]: r for r in load(hist(kind))["tickets"]}


def training_rows(runes, tales_train):
    tables = {"epic": runes[:16], "grimm": tales_train}
    counts = {k: sum(max(0, len(row) - 3) for row in corpus) for k, corpus in tables.items()}
    smaller, larger = sorted(tables, key=counts.get)
    if counts[larger] > counts[smaller]:
        left = counts[smaller]
        balanced = []
        for row in tables[larger]:
            added = min(left, max(0, len(row) - 3))
            if added:
                balanced.append(row[:added + 3])
            left -= added
            if left == 0:
                break
        assert left == 0
        tables[larger + "_budget"] = balanced
    return tables


def prepare():
    DATA.mkdir(exist_ok=False)
    primary = load(RESULTS / "primary.json")
    dump(DATA / "freeze.json", dict(utc=utc(), note=pin(ROOT / NOTE), primary=pin(RESULTS / "primary.json"),
                                    script=pin(ROOT / "scripts/work/W305/interaction.py")))
    runes, _ = book_runes("FI")
    anthology, _ = read_tales()
    prose = split_chapters(anthology)
    tables = training_rows(runes, [part for _, _, part in prose["train"]])
    training = DATA / "training.json.gz"
    pack(training, tables)
    regions = dict(prose=prose["eval"], verse=[(i, 0, text) for i, text in enumerate(runes, 1) if i >= 26])
    draws, seeds = {}, {}
    for domain in DOMAINS:
        section_index = {section: (i, start) for i, (section, start, _) in enumerate(regions[domain])}
        reserved = []
        for ticket in primary["tickets"]:
            for section, pos, width in ticket["positions"][domain]:
                part, start = section_index[section]
                reserved.append((part, pos - start, width))
        draws[domain] = WindowDraws([text for _, _, text in regions[domain]], occupied=reserved)
        seeds[domain] = stream("follow2", "windows", domain)
    names = hidden_names(tables["epic"], ALPHABET)
    simulator = historical()

    def create(ticket):
        key = simulator["single83"](stream("follow2", "key", ticket), len(ALPHABET))
        ring = simulator["ring_key"](key)
        assert simulator["ring_legal"](ring)
        site_for = {a: i for i, a in enumerate(ring["lambda_"]) if a >= 0}
        public = dict(language="FI", sites=sorted(site_for.values()), mapping=disclose(ring, names),
                      hidden_names=names)
        packets, answers = {}, {}
        missing = []
        for d in DOMAINS:
            text, positions = [], []
            try:
                for width in LENGTHS:
                    body, (part, at, n) = draws[d].draw(width, seeds[d])
                    section, start, _ = regions[d][part]
                    text.append(body)
                    positions.append((section, at + start, n))
            except RuntimeError as err:
                missing.append(str(err))
                continue
            vector = encode_source(text, ALPHABET, site_for)
            glyphs = simulator["encrypt_ring"](ring, list(bodies(vector)))
            assert all(a != b for row in glyphs for a, b in zip(row, row[1:]))
            packets[d] = dict(vector=vector.hex(), **public)
            answers[d] = dict(text=text, positions=positions, ciphertext=glyphs)
        if missing:
            raise TicketCap("; ".join(missing))
        inp, gold = ticket_path("input", ticket), ticket_path("answer", ticket)
        pack(inp, packets)
        pack(gold, dict(key=key, ring=ring, **answers))
        return dict(disclosure=pin(inp), evaluator=pin(gold), training=pin(training))

    phase("interaction_prepare", None, create)


def selectors(donor, hidden):
    grams = [donor[p:p + 4] for p in range(29)]
    counts = [tuple(g.count(s) for s in hidden) for g in grams]
    one = dp([c if sum(c) == 1 else None for c in counts])
    many = dp([c if sum(c) >= 2 else None for c in counts])
    _, single, multi = choose(one, many)
    return grams, dict(full=list(range(29)), partial=[i for i, c in enumerate(counts) if sum(c) <= 1],
                       exact_single=single, exact_multi=multi)


def project(values):
    grand = fsum(values) / len(values)
    at_binding = [[[] for _ in range(5)] for _ in range(5)]
    for p, score in zip(PERMUTATIONS, values):
        for i, a in enumerate(p):
            at_binding[i][a].append(score)
    means = [[fsum(group) / len(group) - grand for group in row] for row in at_binding]
    additive = [grand + .8 * fsum(means[i][a] for i, a in enumerate(p)) for p in PERMUTATIONS]
    return additive, [a - b for a, b in zip(values, additive)]


def forecasts(values, compact_rows):
    top = max(values, default=0.0)
    winners = [i for i, score in enumerate(values) if top - score <= TOL]
    if winners:
        options = [compact_rows[i] for i in winners]
        calls = bytes(values[0] if all(a == values[0] for a in values) else NAME_NONE
                      for values in zip(*options))
    else:
        calls = bytes([NAME_NONE]) * len(compact_rows[0])
    return dict(picks=winners, calls=calls.hex())


def rank_rotations(additive, residual, held, rotations):
    forecasts_by_rotation = []
    for order in rotations:
        rotated = [a + residual[j] for a, j in zip(additive, order)]
        forecasts_by_rotation.append(forecasts(rotated, held))
    return forecasts_by_rotation


def model_scores(grams, masks, tables, model, held, rotation_table, is_primary):
    weights = [[model.log(gram.translate(table)) for gram in grams] for table in tables]
    output = {}
    for arm, offsets in masks.items():
        actual = [fsum(row[i] for i in offsets) / len(offsets) for row in weights] if offsets else []
        record = dict(scores=actual, **forecasts(actual, held))
        if actual and arm in ("full", "exact_multi"):
            additive, residual = project(actual)
            record.update(add=additive, residual=residual, additive=forecasts(additive, held))
            if arm == "full" and is_primary:
                record["rotations"] = rank_rotations(additive, residual, held, rotation_table)
                assert record["rotations"][0] == {key: record[key] for key in ("picks", "calls")}
        output[arm] = record
    return output


def score():
    training = DATA / "training.json.gz"
    models = {k: Tetragrams(v, ALPHABET) for k, v in unpack(training).items()}
    reference = process_status("prepare")
    rotations = [[PERM_IDS[tuple(order[a] for a in p)] for p in PERMUTATIONS] for order in PERMUTATIONS]

    def run(ticket):
        source = ticket_path("input", ticket)
        assert pin(source) == reference[ticket]["disclosure"]
        assert pin(training) == reference[ticket]["training"]
        packets = unpack(source)
        report = {}
        for domain in DOMAINS:
            hidden, tables = tables_for(packets[domain])
            rows = decode_rows(packets[domain]["vector"])
            folds = []
            for target, row in enumerate(rows):
                donor = rows[(target + 1) % 9][32:64]
                grams, masks = selectors(donor, hidden)
                kept = [site for site in row if site in hidden]
                held = [bytes(table[site] for site in kept) for table in tables]
                arms = {k: model_scores(grams, masks, tables, model, held, rotations, k == "epic")
                        for k, model in models.items()}
                folds.append(dict(masks=masks, models=arms))
            report[domain] = folds
        path = ticket_path("forecast", ticket)
        pack(path, report)
        return dict(disclosure=pin(source), forecast=pin(path))

    phase("interaction_seal", "interaction_prepare", run)


def reference_training():
    verses, prose = epic(), grimm()
    stop = sum(map(len, prose)) // 3
    first = []
    for story in prose:
        if stop <= 0:
            break
        first.append(story[:stop])
        stop -= len(story)
    models = {"epic": verses[:16], "grimm": first}
    places = {name: list(itertools.accumulate(max(0, len(row)-3) for row in rows))
              for name, rows in models.items()}
    lower, upper = sorted(places, key=lambda a: places[a][-1])
    limit = places[lower][-1]
    if places[upper][-1] > limit:
        cut = []
        prior = 0
        for row, end in zip(models[upper], places[upper]):
            if prior < limit:
                take = min(limit, end) - prior
                if take:
                    cut.append(row[:take + 3])
            prior = end
        models[upper + "_budget"] = cut
    return models


def literal_call(values, chart, target, hidden):
    peak = max(values, default=0.0)
    tied = [i for i, value in enumerate(values) if peak - value <= TOL]
    options = [{chart[j][token] for j in tied} for token in target if token in hidden]
    return dict(picks=tied, calls=bytes(min(a) if len(a) == 1 else NAME_NONE for a in options).hex())


def check_numbers(a, b):
    assert len(a) == len(b)
    maximum = max((abs(u-v) for u, v in zip(a, b)), default=0.0)
    assert maximum < TOL
    return maximum


def audit_domain(packet, report, models, kernel, index_by_name):
    hidden, chart = naming_menu(packet)
    rows = decode_rows(packet["vector"])
    numeric = Counter()
    maxima = Counter()
    max_error = 0.0
    assert len(rows) == len(report) == 9
    for target, (row, fold) in enumerate(zip(rows, report)):
        donor = rows[(target + 1) % 9][32:64]
        _, _, all_groups = plans(donor, hidden, stream("follow2", "audit", target))
        masks = {k: all_groups[k][0] for k in ("full", "partial", "exact_single", "exact_multi")}
        assert fold["masks"] == masks
        strings = ["".join(ALPHABET[t[token]] for token in donor) for t in chart]
        assert set(fold["models"]) == set(models)
        for label, recorded in fold["models"].items():
            model = models[label]
            weights = [[model.weight(text[i:i + 4]) for i in range(29)] for text in strings]
            for arm, offsets in masks.items():
                actual = [sum(w[i] for i in offsets) / len(offsets) for w in weights] if offsets else []
                observed = recorded[arm]
                max_error = max(max_error, check_numbers(actual, observed["scores"]))
                assert literal_call(actual, chart, row, hidden) == {k: observed[k] for k in ("picks", "calls")}
                numeric.update(base_scores=len(actual), base_calls=sum(site in hidden for site in row))
                if not actual:
                    continue
                mean = sum(actual) / len(actual)
                if arm in ("full", "exact_multi"):
                    additive = [sum(w * value for w, value in zip(section, actual)) / 30 - 3 * mean
                                for section in kernel]
                    residual = [u - v for u, v in zip(actual, additive)]
                    max_error = max(max_error, check_numbers(additive, observed["add"]),
                                    check_numbers(residual, observed["residual"]))
                    assert literal_call(additive, chart, row, hidden) == observed["additive"]
                    for slot in range(5):
                        for name in range(5):
                            margin = sum(v for p, v in zip(PERMUTATIONS, residual) if p[slot] == name)
                            assert abs(margin) < TOL
                            numeric.update(residual_margins=1)
                    numeric.update(projected_scores=len(actual), projected_calls=sum(site in hidden for site in row))
                    if label == "epic" and arm == "full":
                        for reorder, saved in zip(PERMUTATIONS, observed["rotations"]):
                            variants = []
                            for index, assignment in enumerate(PERMUTATIONS):
                                sequence = "".join(str(reorder[a]) for a in assignment)
                                variants.append(additive[index] + residual[index_by_name[sequence]])
                            assert literal_call(variants, chart, row, hidden) == saved
                            numeric.update(rotated_scores=len(variants))
                        assert len(observed["rotations"]) == 120
                else:
                    # On the partial and singly exposed masks every score is first-order.
                    additive = [sum(w * value for w, value in zip(section, actual)) / 30 - 3 * mean
                                for section in kernel]
                    max_error = max(max_error, check_numbers(additive, actual))
                    numeric.update(first_order_scores=len(actual))
                maxima.update(arms=1)
    return dict(checks=numeric, groups=maxima, max_error=max_error)


def audit(digest):
    assert pin(hist("seal"))["sha256"] == digest
    sealed = process_status("seal")
    independently = reference_training()
    assert independently == unpack(DATA / "training.json.gz")
    models = {k: Literal(v) for k, v in independently.items()}
    kernel = [[sum(a == b for a, b in zip(left, right)) for right in PERMUTATIONS]
              for left in PERMUTATIONS]
    position = {"".join(map(str, p)): i for i, p in enumerate(PERMUTATIONS)}

    def run(ticket):
        source, path = ticket_path("input", ticket), ticket_path("forecast", ticket)
        assert pin(source) == sealed[ticket]["disclosure"] and pin(path) == sealed[ticket]["forecast"]
        packets, forecasts_sealed = unpack(source), unpack(path)
        findings = {d: audit_domain(packets[d], forecasts_sealed[d], models, kernel, position)
                    for d in DOMAINS}
        return dict(findings=findings)

    phase("interaction_audit", "interaction_seal", run)


def source_schedule(primary):
    schedules = source_replay()
    for domain in DOMAINS:
        schedule = schedules[domain]
        schedule.rng = stream("follow2", "windows", domain)
        starts = {section: start for section, start, _, _ in schedule.parts}
        for ticket in primary["tickets"]:
            for section, position, width in ticket["positions"][domain]:
                at = position - starts[section]
                assert not any(schedule.used[section][at:at+width])
                schedule.used[section][at:at+width] = b"\x01" * width
    answer = {}
    for ticket in range(1, 25):
        answer[ticket] = {}
        for domain in DOMAINS:
            rows = []
            for size in LENGTHS:
                draw = schedules[domain].draw(size)
                if draw is None:
                    break
                rows.append(draw)
            answer[ticket][domain] = rows
    return answer


def grade_domain(packet, forecasts_sealed, gold_ring, text):
    hidden, _ = naming_menu(packet)
    output = {}
    rotation = [0] * 120
    for row, fold, truth in zip(decode_rows(packet["vector"]), forecasts_sealed, text):
        expected = [ALPHABET.index(name) for token, name in zip(row, truth) if token in hidden]
        assert expected == [gold_ring["lambda_"][site] for site in row if site in hidden]

        def grades(record):
            calls = bytes.fromhex(record["calls"])
            assert len(calls) == len(expected)
            return dict(cells=len(expected), correct=sum(x == y for x, y in zip(expected, calls)),
                        called=sum(x != NAME_NONE for x in calls))

        for model, arms in fold["models"].items():
            summary = output.setdefault(model, {})
            for name, choice in arms.items():
                if name.startswith("exact") and not choice["scores"]:
                    continue
                summary.setdefault(name, Counter()).update(grades(choice))
                if "additive" in choice:
                    summary.setdefault("add_" + name, Counter()).update(grades(choice["additive"]))
                if "rotations" in choice:
                    for i, altered in enumerate(choice["rotations"]):
                        rotation[i] += grades(altered)["correct"]
    assert rotation[0] == output["epic"]["full"]["correct"]
    return dict(models=output, rotation=rotation)


def combined_summary(rows, domain, rotation_ids):
    counts = {}
    complete = [entry for entry in rows if entry["status"] == "complete"]
    changes = []
    for entry in complete:
        grade = entry["grades"][domain]
        for model, arms in grade["models"].items():
            for arm, tally in arms.items():
                counts.setdefault(model, {}).setdefault(arm, Counter()).update(tally)
        arms = grade["models"]["epic"]
        changes.append(arms["full"]["correct"] - arms["add_full"]["correct"])
    observed = counts["epic"]["full"]["correct"]
    draws = [sum(row["grades"][domain]["rotation"][order[row["ticket"] - 1]] for row in complete)
             for order in rotation_ids]
    per_ticket = [row["grades"][domain]["rotation"] for row in complete]
    for ids, total in zip(rotation_ids, draws):
        selection = [ids[row["ticket"] - 1] for row in complete]
        assert fsum(a[b] for a, b in zip(per_ticket, selection)) == total
    tail = 1 + sum(value >= observed for value in draws)
    assert tail == len(draws) + 1 - sum(value < observed for value in draws)
    return dict(counts=counts, signed=sign_test(changes), rotation_tail=[tail, len(draws) + 1],
                rotations=draws, ticket_differences=changes)


def reveal(digest):
    assert pin(hist("audit"))["sha256"] == digest
    primary = load(RESULTS / "primary.json")
    expected = source_schedule(primary)
    prep, sealed = process_status("prepare"), process_status("seal")
    rng = stream("follow2", "rotation")
    rotation_ids = [[rng.randrange(120) for _ in range(24)] for _ in range(REFERENCE_DRAWS)]

    def run(ticket):
        source, gold, predictions = (ticket_path(k, ticket) for k in ("input", "answer", "forecast"))
        assert pin(source) == prep[ticket]["disclosure"] == sealed[ticket]["disclosure"]
        assert pin(gold) == prep[ticket]["evaluator"] and pin(predictions) == sealed[ticket]["forecast"]
        packets, answer, choices = unpack(source), unpack(gold), unpack(predictions)
        checked, grades, positions = 0, {}, {}
        for domain in DOMAINS:
            supplied = answer[domain]
            assert expected[ticket][domain] == list(zip(supplied["positions"], supplied["text"]))
            checked += replay_cipher(answer["key"], answer["ring"], packets[domain], supplied)
            grades[domain] = grade_domain(packets[domain], choices[domain], answer["ring"], supplied["text"])
            positions[domain] = supplied["positions"]
        return dict(grades=grades, physical_cells=checked, positions=positions)

    rows = phase("interaction_reveal", "interaction_audit", run)
    totals = {domain: combined_summary(rows, domain, rotation_ids) for domain in DOMAINS}
    n = sum(row["status"] == "complete" for row in rows)
    primary = totals["prose"]
    gain = sum(primary["ticket_differences"]) / primary["counts"]["epic"]["full"]["cells"]
    qualifies = n >= 18 and gain >= .05 and primary["signed"]["p"] <= .05 and primary["rotation_tail"][0] / primary["rotation_tail"][1] <= .05
    records = [pin(hist(k)) for k in ("prepare", "seal", "audit", "reveal")]
    dump(RESULTS / "interaction.json", dict(n=n, gain=gain, qualifies=qualifies, totals=totals, tickets=rows,
                                           records=records, audit=load(hist("audit"))["tickets"],
                                           freeze=pin(DATA / "freeze.json")))
    print("gain", gain, "qualifies", qualifies, "tail", primary["signed"], primary["rotation_tail"], flush=True)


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
