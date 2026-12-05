"""Follow-up 1: take an anchor from the vector set and evaluate its donor class."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import time

from design import (
    ALPHABET, BULK, CASE_CPU, Cap, DOMAINS, FRAME, LENGTHS, NOTE, OFFSETS, RESULTS, ROOT, SIZE, TARGET,
    TOTAL_CPU, WIDTH, WINDOWS, BookDraws, catalogue, check, checked, cpu, disclose, dump, encode_source,
    fingerprint, hidden_names, historical, load, partition_fingerprint, physical, pin, plant, prior_bookings,
    rng, selection_record, sha, sources, utc,
)
from ranking import ARMS, CONTROLS, audit_case, grade, score_case, training
from replay import epic, sign_test
from run import emit, frozen, load_stage, read_case, save_case


def center(vectors):
    ordered = sorted(vectors)
    cells = [Counter(column) for column in zip(*ordered)]
    distance = {vector: sum(len(ordered) - counts[site] for counts, site in zip(cells, vector))
                for vector in ordered}
    return min(ordered, key=lambda v: distance[v]), distance


def packed_center(vectors, deadline):
    ordered = sorted(vectors, reverse=True)
    packed = [int.from_bytes(v, "little") for v in ordered]
    low = int.from_bytes(b"\x7f" * len(ordered[0]), "little")
    high = low << 7 & int.from_bytes(b"\x80" * len(ordered[0]), "little")
    costs = [0] * len(ordered)
    for i, a in enumerate(packed):
        if i % 16 == 0:
            check(deadline)
        for j in range(i):
            flags = (((a ^ packed[j]) + low) & high).to_bytes(len(ordered[0]), "little")
            delta = flags.count(128)
            costs[i] += delta
            costs[j] += delta
    distance = dict(zip(ordered, costs))
    return min(ordered, key=lambda v: (distance[v], v)), distance


def anchored_crop(vectors, anchor, hidden, deadline, independent=False):
    best, winning = None, None
    profiles, prints = {}, {}
    for body, offset, start in WINDOWS:
        if not offset:
            check(deadline)
        anchor_crop = anchor[start:start + WIDTH]
        if independent:
            candidate_crops = defaultdict(list)
            for vector in vectors:
                candidate_crops[vector[start:start + WIDTH]].append(vector)
            for crop in candidate_crops:
                if crop not in profiles:
                    counts = Counter(crop)
                    profiles[crop] = tuple(sorted(counts[s] for s in hidden))
            wanted = profiles[anchor_crop]
            groups = defaultdict(list)
            for crop, members in candidate_crops.items():
                if profiles[crop] == wanted:
                    if crop not in prints:
                        prints[crop] = partition_fingerprint(crop)
                    groups[prints[crop]].extend(members)
        else:
            wanted = tuple(sorted(anchor_crop.count(s) for s in hidden))
            groups = defaultdict(list)
            for vector in vectors:
                crop = vector[start:start + WIDTH]
                if crop not in profiles:
                    profiles[crop] = tuple(sorted(crop.count(s) for s in hidden))
                if profiles[crop] == wanted:
                    if crop not in prints:
                        prints[crop] = fingerprint(crop)
                    groups[prints[crop]].append(vector)
        rank = (-len(groups), body, offset, wanted)
        if best is None or rank < best:
            best, winning = rank, groups
    return best, winning


def representatives(selection, anchor, genre, draw):
    (_, body, offset, _), groups = selection
    start = OFFSETS[body] + offset
    anchor_group = fingerprint(anchor[start:start + WIDTH])
    generator = rng("anchor-representatives", genre, draw)
    others = [generator.choice(sorted(group)) for key, group in sorted(groups.items()) if key != anchor_group]
    rng("anchor-order", genre, draw).shuffle(others)
    menu = [anchor, *others[:SIZE - 1]]
    rng("anchor-display", genre, draw).shuffle(menu)
    return menu + others[SIZE - 1:]


def alternate_donors(packet, sampler, genre, draw):
    sites = packet["sites"]
    names = packet["hidden_names"]
    labels = [packet["mapping"][site] for site in sites]
    changed = names[:]
    rng("anchor-unrelated-chart", genre, draw).shuffle(changed)
    inverse = dict(zip(changed, (site for site, name in zip(sites, labels) if name < 0)))
    inverse.update((name, site) for site, name in zip(sites, labels) if name >= 0)
    positions, text = sampler.draw([WIDTH] * SIZE, rng("anchor-unrelated", genre, draw))
    if text is None:
        return positions, None
    donors = encode_source(text, ALPHABET, inverse)
    shuffle = list(range(WIDTH))
    rng("anchor-shuffled-donor", genre, draw).shuffle(shuffle)
    return positions, dict(unrelated=[donors[i:i + WIDTH].hex() for i in range(0, len(donors), WIDTH)], shuffle=shuffle)


def remaining(primary, earlier_cpu=0.0):
    return TOTAL_CPU - sum(primary["costs"][phase] for phase in ("prepare", "score", "replay")) - earlier_cpu


def prepare():
    start, begun = cpu(), time.monotonic()
    primary_path = RESULTS / "primary.json"
    primary = load(primary_path)
    original = frozen()
    native = ROOT / original["native"]["absolute"]["path"]
    assert pin(native) == original["native"]["absolute"]
    prior = prior_bookings()
    training_text, books = sources()
    names = hidden_names(training_text, ALPHABET)
    by_section = {genre: {section: text for section, _, text in parts} for genre, parts in books.items()}
    controls_reserved = {genre: list(prior[genre]) for genre in DOMAINS}
    for row in primary["rows"]:
        controls_reserved[row["genre"]].extend(row["positions"])
        controls_reserved[row["genre"]].extend(row.get("control_positions", []))
    control_sources = {genre: BookDraws(books[genre], controls_reserved[genre], genre) for genre in DOMAINS}
    note = BULK / "anchor_protocol.md"
    note.write_bytes(NOTE.read_bytes())
    freeze = emit("anchor_freeze", dict(protocol=pin(note), script=pin(ROOT / "scripts/work/W358/anchor.py"),
                                        parent=pin(primary_path), original=pin(BULK / "freeze.json")))
    encoder = historical()
    expected_retention = Counter()
    selected, evaluator, evaluations = {}, {}, []
    enrolled = Counter()
    limit = start + remaining(primary)
    for previous in primary["rows"]:
        if "selector" not in previous or previous["replay"]["status"] != "verified":
            continue
        genre, draw, case = previous["genre"], previous["draw"], previous["case"]
        origin = cpu()
        end = min(limit, origin + CASE_CPU - previous["replay"]["aggregate_cpu"])
        row = dict(case=case, genre=genre, draw=draw, status="verified")
        probabilities = previous["selector"]
        d, m = probabilities["fingerprints"], probabilities["truth_group_size"]
        chance = Fraction(SIZE, d * m) if d >= SIZE and m else Fraction(0)
        expected_retention[genre] += chance
        row["primary_retention_probability"] = [chance.numerator, chance.denominator]
        try:
            check(end)
            texts = [by_section[genre][section][offset:offset + width]
                     for section, offset, width in previous["positions"]]
            key, ring, truth, cipher, hidden = plant(encoder, texts, names, genre, draw)
            counts, vectors = catalogue(native, key, ring, cipher, truth, hidden, names, encoder, end)
            assert counts == previous["catalogue"] and sha(b"".join(sorted(vectors))) == previous["catalogue_sha256"]
            unordered = frozenset(vectors)
            anchor, distance = center(unordered)
            assert (anchor, distance) == packed_center(unordered, end)
            choice = anchored_crop(unordered, anchor, hidden, end)
            replay = anchored_crop(unordered, anchor, hidden, end, independent=True)
            assert choice[0] == replay[0]
            assert {k: set(v) for k, v in choice[1].items()} == {k: set(v) for k, v in replay[1].items()}
            reps = representatives(choice, anchor, genre, draw)
            assert representatives(replay, anchor, genre, draw) == reps
            selection = selection_record(choice, reps, truth)
            eligible = len(reps) >= SIZE and selection["truth_state"] == "retained"
            row.update(selector=selection, eligible=eligible, anchor_exact=anchor == truth,
                       anchor_multiplicity=sum(v == distance[anchor] for v in distance.values()),
                       truth_center_gap=distance[truth] - distance[anchor])
            check(end)
            if eligible and enrolled[genre] < TARGET:
                menu = reps[:SIZE]
                packet = dict(language="FI", sites=[s for s, bank in enumerate(ring["bank"]) if bank],
                              mapping=disclose(ring, names), hidden_names=names, vectors=[v.hex() for v in menu],
                              body=selection["body"], offset=selection["offset"])
                framed = [[FRAME, *body] for body in cipher]
                assert all(physical(key, ring, vector, vectors[vector]) == framed for vector in menu)
                row["physical_vectors"] = SIZE
                positions, donors = alternate_donors(packet, control_sources[genre], genre, draw)
                row["control_positions"] = positions
                check(end)
                if donors is not None:
                    selected[case] = save_case(case, "anchor-input", dict(packet, **donors))
                    evaluator[case] = dict(truth_slot=menu.index(truth), ring=ring, truth=truth.hex())
                    enrolled[genre] += 1
                    print("anchor", case, "enrolled", enrolled[genre], flush=True)
                else:
                    row["status"] = "control-cap"
        except Cap:
            row["status"] = "cpu-cap"
        row["cpu"] = cpu() - origin
        row["spent"] = previous["replay"]["aggregate_cpu"] + row["cpu"]
        evaluations.append(row)
    answers = save_case("cohort", "anchor-evaluator", evaluator)
    intake = emit("anchor_disclosures", dict(freeze=freeze, inputs=selected, remaining_total=limit - cpu(),
                                             remaining_case={r["case"]: CASE_CPU - r["spent"] for r in evaluations
                                                             if r["case"] in selected}))
    emit("anchor_prepare", dict(input=intake, evaluator=answers, rows=evaluations,
                                expected_retention={k: float(v) for k, v in expected_retention.items()},
                                stage_cpu=cpu() - start, wall=time.monotonic() - begun))


def score(digest):
    start, begun = cpu(), time.monotonic()
    disclosure_path = BULK / "anchor_disclosures.json"
    intake = load_stage("anchor_disclosures", digest)
    freeze = checked(BULK / "anchor_freeze.json", intake["freeze"])
    assert pin(ROOT / freeze["script"]["path"]) == freeze["script"]
    model, projector = training(epic()[:16])
    scores, costs = {}, {}
    for case, record in intake["inputs"].items():
        base = cpu()
        cap = min(start + intake["remaining_total"], base + intake["remaining_case"][case])
        if base < cap:
            packet = read_case(case, "anchor-input", record)
            forecast = score_case(packet, model, projector)
            if cpu() < cap:
                scores[case] = save_case(case, "anchor-score", forecast)
        costs[case] = cpu() - base
    emit("anchor_score", dict(disclosure=pin(disclosure_path), forecasts=scores, cpu=costs,
                             stage_cpu=cpu() - start, wall=time.monotonic() - begun))


def reveal(digest):
    start, begun = cpu(), time.monotonic()
    sealed = load_stage("anchor_score", digest)
    intake = checked(BULK / "anchor_disclosures.json", sealed["disclosure"])
    prepared = load_stage("anchor_prepare")
    assert sealed["disclosure"] == prepared["input"]
    primary = load(RESULTS / "primary.json")
    deadline = start + remaining(primary, prepared["stage_cpu"] + sealed["stage_cpu"])
    literal, basis, certificate = training(epic()[:16], independent=True)
    audited = {}
    for case, record in sealed["forecasts"].items():
        base = cpu()
        if base >= deadline:
            break
        packet = read_case(case, "anchor-input", intake["inputs"][case])
        forecast = read_case(case, "anchor-score", record)
        record = audit_case(packet, forecast, literal, basis)
        audited[case] = dict(record, cpu=cpu() - base)
    audit = emit("anchor_audit", dict(cases=audited, certificate=certificate, seal=pin(BULK / "anchor_score.json")))
    answers = read_case("cohort", "anchor-evaluator", prepared["evaluator"])
    groups = {genre: dict(counts=Counter(), totals={}, tails={}) for genre in DOMAINS}
    for row in prepared["rows"]:
        base = cpu()
        case = row["case"]
        dest = groups[row["genre"]]
        dest["counts"].update(attempts=1, **{row["status"]: 1})
        if row["status"] != "verified":
            continue
        d = row["selector"]["fingerprints"]
        dest["counts"].update(anchor_exact=int(row["anchor_exact"]), unique_center=int(row["anchor_multiplicity"] == 1),
                              ten_vectors=int(d >= SIZE), eligible=int(row["eligible"]),
                              eligible_anchor_wrong=int(row["eligible"] and not row["anchor_exact"]))
        if case in audited:
            packet = read_case(case, "anchor-input", intake["inputs"][case])
            forecast = read_case(case, "anchor-score", sealed["forecasts"][case])
            evaluator = answers[case]
            truth = bytes.fromhex(evaluator["truth"])
            graded = grade(packet, evaluator, forecast, evaluator["ring"], truth)
            row["spent"] += sealed["cpu"][case] + audited[case]["cpu"] + cpu() - base
            if row["spent"] >= CASE_CPU or cpu() >= deadline:
                row["status"] = "cpu-cap"
                continue
            row["grades"] = graded
            dest["counts"].update(enrolled=1, enrolled_anchor_wrong=int(not row["anchor_exact"]))
            for control in CONTROLS:
                for arm in ARMS:
                    leaves = dest["totals"].setdefault(control, {}).setdefault(arm, Counter())
                    values = graded[control][arm]
                    leaves.update({k: v for k, v in values.items() if k != "truth_margin"})
                    leaves.update(exact_anchor_wrong=int(values["exact"] and not row["anchor_exact"]))
    for genre, dest in groups.items():
        complete = [r["grades"] for r in prepared["rows"] if r["genre"] == genre and "grades" in r]
        for control in CONTROLS:
            dest["tails"][control] = sign_test([r[control]["pairwise"]["exact"] - r[control]["full"]["exact"]
                                                for r in complete])
    costs = dict(prepare=prepared["stage_cpu"], score=sealed["stage_cpu"], replay=cpu() - start,
                 wall=[prepared["wall"], sealed["wall"], time.monotonic() - begun])
    dump(RESULTS / "anchor.json", dict(utc=utc(), groups=groups, costs=costs, rows=prepared["rows"],
                                       expected_retention=prepared["expected_retention"],
                                       prepare=pin(BULK / "anchor_prepare.json"), audit=audit))
    print(groups, costs, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "score", "reveal"))
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    if args.stage == "prepare":
        prepare()
    else:
        if not args.digest:
            parser.error("this stage requires a seal digest")
        {"score": score, "reveal": reveal}[args.stage](args.digest)
