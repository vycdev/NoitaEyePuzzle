"""Follow-up 4: add a profile-matched, discriminating crop to sealed anchor menus."""

import argparse
from collections import Counter
from itertools import combinations
from math import comb, fsum
import time

from design import (
    ALPHABET, BULK, CASE_CPU, DOMAINS, LENGTHS, NOTE, RESULTS, ROOT, SIZE, TOL, WIDTH, WINDOWS,
    BookDraws, checked, cpu, dump, encode_source, load, pin, prior_bookings, rng, sources, utc,
)
from coverage import block_fingerprint, chart_fingerprint
from ranking import ARMS, CONTROLS, geometry, training
from audit import basis_projection
from replay import epic, naming_menu, sign_test
from score import tables_for
from scoring import full_scores, pick, project
from run import emit, load_stage, read_case, save_case
from training_cross import budget, oracles


def placement(packet, independent=False):
    start, vectors, _ = geometry(packet)
    hidden = frozenset(s for s in packet["sites"] if packet["mapping"][s] < 0)
    first = [set(v[start:start + WIDTH]) & hidden for v in vectors]
    best, choice = None, None
    for body, offset, position in WINDOWS:
        if position < start + WIDTH and start < position + WIDTH:
            continue
        crops = [vector[position:position + WIDTH] for vector in vectors]
        if independent:
            histograms = [Counter(crop) for crop in crops]
            profiles = {tuple(sorted(h[s] for s in hidden)) for h in histograms}
            if len(profiles) != 1:
                continue
            fingerprints = [block_fingerprint(crop, hidden) for crop in crops]
            separated = sum(a != b for a, b in combinations(fingerprints, 2))
        else:
            profiles = {tuple(sorted(crop.count(s) for s in hidden)) for crop in crops}
            if len(profiles) != 1:
                continue
            classes = Counter(chart_fingerprint(crop, hidden) for crop in crops)
            separated = comb(len(vectors), 2) - sum(comb(n, 2) for n in classes.values())
        seen = min(len(names | (set(crop) & hidden)) for names, crop in zip(first, crops))
        rank = (-separated, -seen, body, offset)
        if best is None or rank < best:
            best, choice = rank, dict(body=body, offset=offset, extra=position, pairs=separated, hidden_union=seen)
    return choice


def context(independent=False):
    primary = load(RESULTS / "primary.json")
    anchor = load(RESULTS / "anchor.json")
    cross = load(RESULTS / "cross.json")
    available, prior = budget()
    available -= sum(cross["costs"][phase] for phase in ("score", "replay"))
    for row in cross["rows"]:
        prior[row["case"]] = row["spend"]
    booked = prior_bookings()
    for receipt, field in ((primary, "positions"), (primary, "control_positions"), (anchor, "control_positions")):
        for row in receipt["rows"]:
            booked[row["genre"]].extend(row.get(field, []))
    _, sections = sources(independent=independent)
    samplers = {genre: BookDraws(sections[genre], booked[genre], genre, independent=independent) for genre in DOMAINS}
    return anchor, available, prior, samplers


def controls(packet, sampler, genre, draw):
    hidden = [s for s in packet["sites"] if packet["mapping"][s] < 0]
    labels = packet["hidden_names"][:]
    rng("anchor-unrelated-chart", genre, draw).shuffle(labels)
    lookup = {name: s for s, name in enumerate(packet["mapping"]) if name >= 0}
    lookup.update(zip(labels, hidden))
    placements, texts = sampler.draw([WIDTH] * SIZE, rng("pool-unrelated", genre, draw))
    if texts is None:
        return placements, None
    raw = encode_source(texts, ALPHABET, lookup)
    permutation = list(range(WIDTH))
    rng("pool-shuffle", genre, draw).shuffle(permutation)
    return placements, dict(extra_unrelated=[raw[i:i + WIDTH].hex() for i in range(0, len(raw), WIDTH)],
                            extra_shuffle=permutation)


def prepare():
    start, wall = cpu(), time.monotonic()
    anchor, available, prior, samplers = context()
    intake = load_stage("anchor_disclosures")
    protocol = BULK / "pool_protocol.md"
    protocol.write_bytes(NOTE.read_bytes())
    freeze = emit("pool_freeze", dict(protocol=pin(protocol), script=pin(ROOT / "scripts/work/W358/pool.py"),
                                       anchor_inputs=pin(BULK / "anchor_disclosures.json"),
                                       anchor_scores=pin(BULK / "anchor_score.json"),
                                       crossed=pin(RESULTS / "cross.json")))
    rows, inputs = {}, {}
    for row in anchor["rows"]:
        if "grades" not in row:
            continue
        base = cpu()
        case, genre, draw = row["case"], row["genre"], row["draw"]
        end = min(start + available, base + CASE_CPU - prior[case])
        result = dict(genre=genre, draw=draw, status="cpu-cap")
        if base < end:
            packet = read_case(case, "anchor-input", intake["inputs"][case])
            place = placement(packet)
            result.update(status="no-placement", placement=place)
            if place is not None:
                reserved, null = controls(packet, samplers[genre], genre, draw)
                result.update(positions=reserved, status="source-cap" if null is None else "cpu-cap")
                if null is not None and cpu() < end:
                    inputs[case] = save_case(case, "pool-input", dict(packet, extra=place["extra"], **null))
                    result["status"] = "ready"
        result["cpu"] = cpu() - base
        rows[case] = result
    disclosure = emit("pool_disclosures", dict(freeze=freeze, inputs=inputs, total=start + available - cpu(),
                                              cases={k: CASE_CPU - prior[k] - rows[k]["cpu"] for k in inputs}))
    emit("pool_prepare", dict(disclosure=disclosure, rows=rows, cpu=cpu() - start, wall=time.monotonic() - wall))


def pooled_geometry(packet):
    start, vectors, old_hold = geometry(packet)
    extra = packet["extra"]
    held = tuple(p for p in old_hold if not extra <= p < extra + WIDTH)
    assert len(held) == sum(LENGTHS) - 2 * WIDTH
    return start, extra, vectors, held


def pooled_scores(packet, model, projector):
    start, extra, vectors, held = pooled_geometry(packet)
    _, tables = tables_for(packet)
    names = [[v.translate(table) for table in tables] for v in vectors]
    main = [(v[start:start + WIDTH], v[extra:extra + WIDTH]) for v in vectors]
    unrelated = list(zip(map(bytes.fromhex, packet["unrelated"]), map(bytes.fromhex, packet["extra_unrelated"])))
    shuffled = [(bytes(a[p] for p in packet["shuffle"]), bytes(b[p] for p in packet["extra_shuffle"])) for a, b in main]
    report = {}
    for tag, donors in zip(CONTROLS, (main, unrelated, shuffled)):
        full = []
        for a, b in donors:
            scores = [full_scores(crop, tables, model) for crop in (a, b)]
            full.append([(x + y) / 2 for x, y in zip(*scores)])
        pairwise = [project(row, projector) for row in full]
        report[tag] = {arm: dict(grid=grid, **pick(grid, names, held))
                       for arm, grid in (("full", full), ("pairwise", pairwise))}
    return report


def score(digest):
    start, wall = cpu(), time.monotonic()
    intake = load_stage("pool_disclosures", digest)
    freeze = checked(BULK / "pool_freeze.json", intake["freeze"])
    assert pin(ROOT / freeze["script"]["path"]) == freeze["script"]
    model, projector = training(epic()[:16])
    sealed, costs = {}, {}
    for case, record in intake["inputs"].items():
        base = cpu()
        end = min(start + intake["total"], base + intake["cases"][case])
        if base < end:
            packet = read_case(case, "pool-input", record)
            result = pooled_scores(packet, model, projector)
            if cpu() < end:
                sealed[case] = save_case(case, "pool-score", result)
        costs[case] = cpu() - base
    emit("pool_score", dict(disclosure=pin(BULK / "pool_disclosures.json"), forecasts=sealed, cases=costs,
                            cpu=cpu() - start, wall=time.monotonic() - wall))


def literal_audit(packet, report, literal, basis):
    start, extra, vectors, held = pooled_geometry(packet)
    _, charts = naming_menu(packet)
    errors = []
    for control in CONTROLS:
        grid = []
        for v, vector in enumerate(vectors):
            chars = [vector[start:start + WIDTH], vector[extra:extra + WIDTH]]
            if control == "unrelated":
                chars = [bytes.fromhex(packet[key][v]) for key in ("unrelated", "extra_unrelated")]
            if control == "shuffled":
                chars = [tuple(crop[p] for p in packet[key]) for crop, key in zip(chars, ("shuffle", "extra_shuffle"))]
            scores = []
            for table in charts:
                terms = []
                for crop in chars:
                    text = "".join(ALPHABET[table[s]] for s in crop)
                    terms.extend(literal.weight(text[i:i + 4]) for i in range(29))
                scores.append(fsum(terms) / 58)
            grid.append(scores)
        for arm in ARMS:
            replay = grid if arm == "full" else [basis_projection(row, basis) for row in grid]
            reference = report[control][arm]
            best = max(map(max, replay))
            winners = [[v, n] for v, row in enumerate(replay) for n, value in enumerate(row) if best - value <= TOL]
            calls = []
            for p in held:
                support = {charts[n][vectors[v][p]] for v, n in winners}
                calls.append(support.pop() if len(support) == 1 else 255)
            assert abs(best - reference["best"]) < TOL and winners == reference["winners"]
            assert bytes(calls).hex() == reference["calls"]
            errors.append(max(abs(a - b) for r, old in zip(replay, reference["grid"]) for a, b in zip(r, old)))
    maximum = max(errors)
    assert maximum < TOL
    return dict(maximum_error=maximum, comparisons=SIZE * 120 * len(CONTROLS) * len(ARMS))


def grade_common(packet, evaluator, forecast, pooled):
    _, _, vectors, held = pooled_geometry(packet)
    _, _, old_positions = geometry(packet)
    expected_vector = bytes.fromhex(evaluator["truth"])
    assert vectors[evaluator["truth_slot"]] == expected_vector
    chart = evaluator["ring"]["lambda_"]
    _, names = naming_menu(packet)
    truth_name, = (i for i, table in enumerate(names) if all(chart[s] == table[s] for s in packet["sites"]))
    target = [evaluator["truth_slot"], truth_name]
    expected = [chart[expected_vector[p]] for p in held]
    keep = set(held)
    metrics = {}
    for control in CONTROLS:
        for arm in ARMS:
            result = forecast[control][arm]
            calls = bytes.fromhex(result["calls"])
            if not pooled:
                calls = bytes(value for p, value in zip(old_positions, calls) if p in keep)
            assert len(calls) == len(expected)
            metrics.setdefault(control, {})[arm] = dict(exact=int(result["winners"] == [target]),
                                                        correct=sum(a == b for a, b in zip(calls, expected)),
                                                        cells=len(expected))
    for arm, counts in oracles(packet, evaluator, forecast).items():
        metrics["main"][arm].update(counts)
    return metrics


def reveal(digest):
    start, wall = cpu(), time.monotonic()
    _, available, prior, samplers = context(independent=True)
    sealed = load_stage("pool_score", digest)
    intake = checked(BULK / "pool_disclosures.json", sealed["disclosure"])
    prepare = load_stage("pool_prepare")
    assert prepare["disclosure"] == sealed["disclosure"]
    freeze = checked(BULK / "pool_freeze.json", intake["freeze"])
    assert pin(ROOT / freeze["script"]["path"]) == freeze["script"]
    assert pin(RESULTS / "cross.json") == freeze["crossed"]
    anchor_scores = checked(BULK / "anchor_score.json", freeze["anchor_scores"])
    anchor_inputs = checked(BULK / "anchor_disclosures.json", freeze["anchor_inputs"])
    literal, basis, certificate = training(epic()[:16], independent=True)
    limit = start + available - prepare["cpu"] - sealed["cpu"]
    audits = {}
    for case, trial in prepare["rows"].items():
        base = cpu()
        end = min(limit, base + CASE_CPU - prior[case] - trial["cpu"] - sealed["cases"].get(case, 0))
        if base >= end:
            continue
        old_packet = read_case(case, "anchor-input", anchor_inputs["inputs"][case])
        place = placement(old_packet, independent=True)
        assert place == trial.get("placement")
        if place is not None:
            positions, null = controls(old_packet, samplers[trial["genre"]], trial["genre"], trial["draw"])
            assert positions == trial["positions"]
            if case in sealed["forecasts"]:
                packet = read_case(case, "pool-input", intake["inputs"][case])
                assert null is not None and packet == dict(old_packet, extra=place["extra"], **null)
                report = read_case(case, "pool-score", sealed["forecasts"][case])
                audit = literal_audit(packet, report, literal, basis)
                if cpu() < end:
                    audits[case] = dict(audit, cpu=cpu() - base)
    audit_pin = emit("pool_audit", dict(cases=audits, certificate=certificate, seal=pin(BULK / "pool_score.json")))
    answers = read_case("cohort", "anchor-evaluator", load_stage("anchor_prepare")["evaluator"])
    rows = []
    for case, audit in audits.items():
        base = cpu()
        trial = prepare["rows"][case]
        cost = prior[case] + trial["cpu"] + sealed["cases"][case] + audit["cpu"]
        evaluator = answers[case]
        packet = read_case(case, "pool-input", intake["inputs"][case])
        base_scores = read_case(case, "anchor-score", anchor_scores["forecasts"][case])
        added_scores = read_case(case, "pool-score", sealed["forecasts"][case])
        single = grade_common(packet, evaluator, base_scores, pooled=False)
        double = grade_common(packet, evaluator, added_scores, pooled=True)
        cost += cpu() - base
        if cost < CASE_CPU and cpu() < limit:
            rows.append(dict(case=case, genre=trial["genre"], first=single, pooled=double, cost=cost,
                             place=trial["placement"], independent=audit))
    groups = {}
    for genre in DOMAINS:
        chosen = [r for r in rows if r["genre"] == genre]
        group = dict(n=len(chosen), cases_with_separated_pairs=sum(row["place"]["pairs"] > 0 for row in chosen), arms={})
        for control in CONTROLS:
            for arm in ARMS:
                totals = {}
                for geometry in ("first", "pooled"):
                    total = Counter()
                    for row in chosen:
                        total.update(row[geometry][control][arm])
                    totals[geometry] = total
                tail = sign_test([r["pooled"][control][arm]["exact"] - r["first"][control][arm]["exact"] for r in chosen])
                group["arms"].setdefault(control, {})[arm] = dict(totals, tail=tail)
        groups[genre] = group
    prose = groups["prose"]["arms"]["main"]["pairwise"]
    verse = groups["verse"]["arms"]["main"]["pairwise"]
    met = (prose["pooled"]["exact"] - prose["first"]["exact"] >= 3
           and verse["pooled"]["correct"] >= verse["first"]["correct"]
           and not any(g["arms"][c]["pairwise"]["pooled"]["exact"] for g in groups.values() for c in CONTROLS[1:]))
    costs = dict(prepare=prepare["cpu"], score=sealed["cpu"], replay=cpu() - start,
                 wall=[prepare["wall"], sealed["wall"], time.monotonic() - wall])
    dump(RESULTS / "pool.json", dict(utc=utc(), groups=groups, meets_cut=met, rows=rows, costs=costs,
                                     enrollment=prepare["rows"], freeze=intake["freeze"], audit=audit_pin))
    print(groups, met, costs, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "score", "reveal"))
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    if args.stage == "prepare":
        prepare()
    elif args.digest:
        {"score": score, "reveal": reveal}[args.stage](args.digest)
    else:
        parser.error("this stage requires a seal digest")
