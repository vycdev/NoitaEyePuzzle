"""Prepare, score, independently replay, and reveal the W358 benchmark."""

import argparse
from collections import Counter
import sys
import time

from design import (
    ALPHABET, ATTEMPTS, BOOKINGS, BULK, CASE_CPU, Cap, DOMAINS, FRAME, HERE, KALEVALA, KIVI, KIVI_PIN,
    LENGTHS, NOTE, RESULTS, RETOOL, ROOT, SEED, SIZE, TARGET, TOTAL_CPU, VERSE_PIN, W338, WIDTH, WINDOWS,
    BookDraws, case_id, catalogue, check, checked, choose, choose_independently, cpu, disambiguated_controls,
    disclose, dump, framing, hidden_names, historical, load, pack, physical, pin, plant, prepare_native,
    prior_bookings, rng, sample, selection_record, sha, sources, utc,
)
from ranking import ARMS, CONTROLS, audit_case, grade, score_case, training
from replay import epic, sign_test


def owned_file(case, stage):
    return BULK / f"{case}.{stage}.json.gz"


def load_stage(stage, digest=None):
    path = BULK / f"{stage}.json"
    if digest is not None:
        assert pin(path)["sha256"] == digest
    return load(path)


def emit(stage, record):
    path = BULK / f"{stage}.json"
    dump(path, dict(record, utc=utc()))
    receipt = pin(path)
    print(stage, receipt["sha256"], flush=True)
    return receipt


def frozen():
    freeze = load_stage("freeze")
    for entry in freeze["files"] + freeze["native"]["sources"] + [freeze["protocol"]]:
        assert pin(ROOT / entry["path"]) == entry
    return freeze


def save_case(case, stage, value):
    path = owned_file(case, stage)
    pack(path, value)
    return pin(path)


def read_case(case, stage, expected):
    return checked(owned_file(case, stage), expected)


def choose_case(rows, hidden, truth, genre, attempt, deadline, independent=False):
    chooser = choose_independently if independent else choose
    selection = chooser(frozenset(rows), hidden, deadline)
    representatives = sample(selection, genre, attempt, independent)
    summary = selection_record(selection, representatives, truth)
    return representatives[:SIZE], summary


def prepare():
    started = time.monotonic()
    started_cpu = cpu()
    native = prepare_native()
    training_text, books = sources()
    names = hidden_names(training_text, ALPHABET)
    assert "".join(ALPHABET[n] for n in names) == "AEIN " and len(WINDOWS) == 748
    prior = prior_bookings()
    note = BULK / "protocol.md"
    note.write_bytes(NOTE.read_bytes())
    helpers = [W338 / name for name in ("core.py", "fibre.cpp", "reference.cpp", "scoring.py", "audit.py",
                                        "challenge.py", "explain.py")]
    helpers += [ROOT / f"scripts/work/W305/{name}.py" for name in ("common", "novel", "replay", "orders")]
    helpers += [ROOT / f"scripts/work/{name}.py" for name in (
        "W089/decoys", "W028/hidden_cuts", "W144/packets", "W144/score", "W144/wide",
    )]
    freeze = emit("freeze", dict(protocol=pin(note), native=native, seed=SEED, maximum_draws_per_genre=ATTEMPTS,
                                 per_case_cpu=CASE_CPU, total_cpu=TOTAL_CPU, lengths=LENGTHS, frame=FRAME,
                                 donor_width=WIDTH, menu_size=SIZE, target=TARGET, python=sys.version,
                                 historical_bookings={k: len(v) for k, v in prior.items()},
                                 test_sections={d: [[i, a, len(t)] for i, a, t in items] for d, items in books.items()},
                                 files=[pin(path) for path in [KIVI, KALEVALA, KIVI_PIN, VERSE_PIN, *BOOKINGS,
                                                             *helpers, *(ROOT / name for name in RETOOL),
                                                             HERE / "design.py", HERE / "ranking.py", HERE / "run.py"]]))
    encoder = historical()
    absolute = ROOT / native["absolute"]["path"]
    all_records, sealed, evaluators = [], {}, {}
    hard_deadline = started_cpu + TOTAL_CPU
    samplers = {genre: BookDraws(books[genre], prior[genre], genre) for genre in DOMAINS}
    selected = {}
    for genre in DOMAINS:
        enrolled = 0
        for attempt in range(1, ATTEMPTS + 1):
            if enrolled >= TARGET or cpu() >= hard_deadline:
                break
            base = cpu()
            deadline = min(hard_deadline, base + CASE_CPU)
            case = case_id(genre, attempt)
            row = dict(case=case, genre=genre, draw=attempt)
            positions, texts = samplers[genre].draw(LENGTHS, rng("windows", genre, attempt))
            row["positions"] = positions
            status = "source-cap"
            if texts is not None:
                key, ring, truth, cipher, hidden = plant(encoder, texts, names, genre, attempt)
                frame = framing(cipher)
                row["framing"] = frame
                status = "frame-reject"
                if not any(frame.values()):
                    try:
                        counts, rows = catalogue(absolute, key, ring, cipher, truth, hidden, names, encoder, deadline)
                        row["catalogue"] = counts
                        row["catalogue_sha256"] = sha(b"".join(sorted(rows)))
                        menu, selection = choose_case(rows, hidden, truth, genre, attempt, deadline)
                        row["selector"] = selection
                        if len(menu) == SIZE:
                            row["menu_witnesses"] = [rows[v] for v in menu]
                        eligible = len(menu) == SIZE and selection["truth_state"] == "retained"
                        status = "eligible" if eligible else "underfilled" if len(menu) < SIZE else "truth-lost"
                        check(deadline)
                    except Cap:
                        status = "cpu-cap"
                    else:
                        if eligible:
                            disclosure = dict(language="FI", sites=sorted(s for s, bank in enumerate(ring["bank"]) if bank),
                                              mapping=disclose(ring, names), hidden_names=names,
                                              body=selection["body"], offset=selection["offset"], vectors=[v.hex() for v in menu])
                            selected[case] = (disclosure, ring, dict(truth_slot=menu.index(truth),
                                                                   truth_hash=sha(truth), source=positions))
                            enrolled += 1
            row.update(status=status, prepare_cpu=cpu() - base)
            all_records.append(row)
            if status == "eligible" or attempt % 8 == 0:
                print(case, status, "enrolled", enrolled, "CPU", round(cpu() - started_cpu, 2), flush=True)
    for row in all_records:
        case = row["case"]
        if case in selected:
            base = cpu()
            disclosure, ring, evaluator = selected[case]
            positions, controls = disambiguated_controls(disclosure, ring, samplers[row["genre"]], row["genre"], row["draw"])
            row["control_positions"] = positions
            if controls is None or cpu() >= min(hard_deadline, base + CASE_CPU - row["prepare_cpu"]):
                row["status"] = "control-cap"
            else:
                sealed[case] = save_case(case, "input", dict(disclosure, **controls))
                evaluators[case] = dict(evaluator, control_source=positions)
            row["prepare_cpu"] += cpu() - base
    eval_pin = save_case("cohort", "evaluator", evaluators)
    inputs = emit("disclosures", dict(freeze=freeze, cases=sealed, remaining_total=hard_deadline - cpu(),
                                      remaining_case={row["case"]: CASE_CPU - row["prepare_cpu"]
                                                      for row in all_records if row["case"] in sealed}))
    emit("prepare", dict(inputs=inputs, evaluator=eval_pin, attempts=all_records,
                         stage_cpu=cpu() - started_cpu, wall=time.monotonic() - started))


def score(digest):
    started, started_cpu = time.monotonic(), cpu()
    intake = load_stage("disclosures", digest)
    frozen()
    assert intake["freeze"] == pin(BULK / "freeze.json")
    texts = epic()[:16]
    model, projector = training(texts)
    forecasts, cases = {}, {}
    for case, record in intake["cases"].items():
        base = cpu()
        end = min(started_cpu + intake["remaining_total"], base + intake["remaining_case"][case])
        if base >= end:
            continue
        disclosure = read_case(case, "input", record)
        outcome = score_case(disclosure, model, projector)
        if cpu() < end:
            forecasts[case] = save_case(case, "score", outcome)
        cases[case] = cpu() - base
    emit("score", dict(disclosures=pin(BULK / "disclosures.json"), freeze=pin(BULK / "freeze.json"),
                       forecasts=forecasts, cases=cases, stage_cpu=cpu() - started_cpu,
                       wall=time.monotonic() - started))


def verify_and_grade(digest):
    started, started_cpu = time.monotonic(), cpu()
    scores = load_stage("score", digest)
    intake = checked(BULK / "disclosures.json", scores["disclosures"])
    prepared = load_stage("prepare")
    freeze = frozen()
    assert scores["freeze"] == pin(BULK / "freeze.json") and prepared["inputs"] == scores["disclosures"]
    deadline = started_cpu + TOTAL_CPU - prepared["stage_cpu"] - scores["stage_cpu"]
    texts, books = sources(independent=True)
    names = hidden_names(texts, ALPHABET)
    prior = prior_bookings()
    encoder = historical()
    model, basis, certificate = training(texts, independent=True)
    checked_data, forecasts = {}, {}
    # Audit every sealed grid and write a separate audit seal before opening W358 answers.
    for case, record in scores["forecasts"].items():
        if cpu() >= deadline:
            break
        base = cpu()
        disclosed = read_case(case, "input", intake["cases"][case])
        prediction = read_case(case, "score", record)
        audit = audit_case(disclosed, prediction, model, basis)
        checked_data[case] = dict(audit, cpu=cpu() - base)
        forecasts[case] = (disclosed, prediction)
    audit_pin = emit("score-audit", dict(score=pin(BULK / "score.json"), certificate=certificate, cases=checked_data))
    answers = read_case("cohort", "evaluator", prepared["evaluator"])
    samplers = {genre: BookDraws(books[genre], prior[genre], genre, independent=True) for genre in DOMAINS}
    rotated = ROOT / freeze["native"]["rotated"]["path"]
    assert pin(rotated) == freeze["native"]["rotated"]
    replays, contexts = [], {}
    for row in prepared["attempts"]:
        case, genre, draw = row["case"], row["genre"], row["draw"]
        base = cpu()
        spent = row["prepare_cpu"] + scores["cases"].get(case, 0) + checked_data.get(case, {}).get("cpu", 0)
        end = min(deadline, base + CASE_CPU - spent)
        audit_row = dict(case=case, status="verified")
        positions, lines = samplers[genre].draw(LENGTHS, rng("windows", genre, draw))
        assert positions == row["positions"]
        try:
            check(end)
            if lines is None:
                assert row["status"] == "source-cap"
            else:
                key, ring, truth, cipher, hidden = plant(encoder, lines, names, genre, draw)
                framed = physical(key, ring, truth, None)
                assert [v[1:] for v in framed] == cipher and all(v[0] == FRAME for v in framed)
                assert framing(cipher) == row["framing"]
                if row["status"] == "cpu-cap":
                    raise Cap
                if "selector" in row:
                    counts, vectors = catalogue(rotated, key, ring, cipher, truth, hidden, names, encoder, end, independent=True)
                    assert counts == row["catalogue"]
                    assert sha(b"".join(sorted(vectors))) == row["catalogue_sha256"]
                    menu, choice = choose_case(vectors, hidden, truth, genre, draw, end, independent=True)
                    assert dict(choice, profile=list(choice["profile"])) == row["selector"]
                    checks = int(len(menu) == SIZE)
                    if checks:
                        for vector, original in zip(menu, row["menu_witnesses"]):
                            assert physical(key, ring, vector, original) == framed
                            assert physical(key, ring, vector, vectors[vector]) == framed
                        audit_row.update(physical_vectors=SIZE, alternate_witnesses=sum(
                            vector != truth and list(vectors[vector]) != original
                            for vector, original in zip(menu, row["menu_witnesses"])))
                    if case in forecasts:
                        disclosure, _ = forecasts[case]
                        assert disclosure["vectors"] == [v.hex() for v in menu]
                        assert (disclosure["body"], disclosure["offset"]) == (choice["body"], choice["offset"])
                        assert disclosure["mapping"] == disclose(ring, names)
                        assert sha(truth) == answers[case]["truth_hash"] and positions == answers[case]["source"]
                        contexts[case] = (ring, truth)
            check(end)
        except Cap:
            audit_row["status"] = "cpu-cap"
        audit_row.update(cpu=cpu() - base, aggregate_cpu=spent + cpu() - base)
        replays.append(audit_row)
    for row, audit_row in zip(prepared["attempts"], replays):
        case, genre, draw = row["case"], row["genre"], row["draw"]
        if "control_positions" not in row:
            continue
        base = cpu()
        positions, lines = samplers[genre].draw([WIDTH] * SIZE, rng("unrelated", genre, draw))
        assert positions == row["control_positions"]
        if case in contexts and audit_row["status"] == "verified":
            assert positions == answers[case]["control_source"] and lines is not None
            disclosure, prediction = forecasts[case]
            ring, truth = contexts[case]
            # Decode each unrelated donor with an independently reconstructed naming table.
            anonymous = [site for site in disclosure["sites"] if disclosure["mapping"][site] < 0]
            labels = list(disclosure["hidden_names"])
            rng("unrelated-chart", genre, draw).shuffle(labels)
            chart = dict(zip(anonymous, labels))
            order = list(range(WIDTH))
            rng("shuffled-donor", genre, draw).shuffle(order)
            assert order == disclosure["shuffle"]
            for raw, line in zip(disclosure["unrelated"], lines):
                assert "".join(ALPHABET[chart.get(s, ring["lambda_"][s])] for s in bytes.fromhex(raw)) == line
            audit_row["grades"] = grade(disclosure, answers[case], prediction, ring, truth)
        elapsed = cpu() - base
        audit_row["cpu"] += elapsed
        audit_row["aggregate_cpu"] += elapsed
        if audit_row["aggregate_cpu"] >= CASE_CPU or cpu() >= deadline:
            audit_row["status"] = "cpu-cap"
            audit_row.pop("grades", None)
    finish(prepared, scores, checked_data, replays, audit_pin, started, started_cpu)


def finish(prepared, scores, checked_data, replays, audit_pin, started, started_cpu):
    rows = [dict(p, replay=r, scoring_audit=checked_data.get(p["case"])) for p, r in zip(prepared["attempts"], replays)]
    outcomes = {}
    for genre in DOMAINS:
        bracket = [row for row in rows if row["genre"] == genre]
        completed = [row for row in bracket if "grades" in row["replay"]]
        totals, tails = {}, {}
        for tag in CONTROLS:
            for arm in ARMS:
                sums = Counter()
                for row in completed:
                    sums.update({k: v for k, v in row["replay"]["grades"][tag][arm].items() if k != "truth_margin"})
                totals.setdefault(tag, {})[arm] = sums
            differences = [row["replay"]["grades"][tag]["pairwise"]["exact"] - row["replay"]["grades"][tag]["full"]["exact"]
                           for row in completed]
            tails[tag] = sign_test(differences)
        outcomes[genre] = dict(draws=len(bracket), complete=len(completed), statuses=Counter(r["status"] for r in bracket),
                               truth_states=Counter(r["selector"]["truth_state"] for r in bracket if "selector" in r),
                               ten_vectors=sum(r.get("selector", {}).get("fingerprints", 0) >= SIZE for r in bracket),
                               totals=totals, tails=tails)
    full = all(result["complete"] == TARGET for result in outcomes.values())
    prose = outcomes["prose"]["totals"]["main"]
    verse = outcomes["verse"]["totals"]["main"]
    met = bool(full and prose["pairwise"]["exact"] >= 9 and
               prose["pairwise"]["exact"] >= prose["full"]["exact"] + 3 and
               verse["pairwise"]["correct"] >= verse["full"]["correct"])
    verdict = "TOOL" if met else "NOTHING" if full else "UNCLEAR"
    costs = dict(prepare=prepared["stage_cpu"], score=scores["stage_cpu"], replay=cpu() - started_cpu,
                 wall=[prepared["wall"], scores["wall"], time.monotonic() - started])
    dump(RESULTS / "primary.json", dict(utc=utc(), verdict=verdict, outcomes=outcomes, costs=costs, rows=rows,
                                        freeze=pin(BULK / "freeze.json"), prepare=pin(BULK / "prepare.json"),
                                        seal=pin(BULK / "score.json"), replay=audit_pin))
    print(verdict, outcomes, costs, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "score", "reveal"))
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    if args.stage == "prepare":
        assert args.digest is None
        prepare()
    else:
        if not args.digest:
            parser.error("this stage requires the previous seal digest")
        {"score": score, "reveal": verify_and_grade}[args.stage](args.digest)
