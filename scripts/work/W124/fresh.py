"""Run independent tests of authenticated singleton and allocated pair cribs."""

import argparse
import random
import time
from pathlib import Path

import audit
import dose
import placement
import prepare
import predict
from ceiling import section_hash
from prepare import GENERATED, RESULTS, ROOT, digest, read_json, utc, write_json


SEEDS = {"source": 124021, "chart": 124022, "wrong_chart": 124023}
PACKETS = 24
POLICIES = {"singleton64": (64, 1), "prefix32": (32, 2), "spread32": (32, 2), "targeted32": (32, 2)}
HEADINGS = {
    "singleton": "### Follow-up 3 — Individually authenticated singleton anchors",
    "placement": "### Follow-up 4 — Training-only placement at the original 32-slot budget",
}
TRAINING = GENERATED / "fresh_training_glyphs.json"
HOLDOUTS = GENERATED / "fresh_holdout_glyphs.json"
ANSWERS = GENERATED / "fresh_answers.json"
PREPARATION = GENERATED / "fresh_preparation.json"
PLANS = GENERATED / "fresh_plans.json"
DISCLOSURES = GENERATED / "fresh_disclosures.json"
PREDICTIONS = GENERATED / "fresh_predictions.json"
SEAL = GENERATED / "fresh_seal.json"
RESULT = RESULTS / "anchor_protocols.json"


def protocols():
    return {name: section_hash(heading) for name, heading in HEADINGS.items()}


def reserved_inputs():
    primary = read_json(dose.PRIMARY_ANSWERS)
    previous = read_json(dose.FRESH_ANSWERS)
    receipt = read_json(dose.FRESH_RESULT)
    assert receipt["preparation"]["answers_sha256"] == digest(dose.FRESH_ANSWERS)
    assert receipt["settings_sha256"]["primary_answers"] == digest(dose.PRIMARY_ANSWERS)
    return {
        "books": primary["books"],
        "packets": {
            language: packets + previous[language]
            for language, packets in primary["packets"].items()
        },
    }


def prepare_cohort():
    started, tick = utc(), time.monotonic()
    discovery = read_json(dose.DISCOVERY)
    shortest = next(
        n for n in dose.DOSES if all(row[dose.key(n, 1)]["qualified"] for row in discovery["books"].values())
    )
    assert shortest == POLICIES["singleton64"][0]
    reserved = reserved_inputs()
    rngs = [random.Random(seed) for seed in SEEDS.values()]
    training, holdouts, answers, source_bytes, candidate_starts = {}, {}, {}, {}, {}
    w072 = prepare.load_w072()
    for language, path in w072.W012.CORPORA.items():
        runes = prepare.verse_lines(w072, language, path, source_bytes)
        pairs, counts = prepare.inventory(runes)
        assert reserved["books"][language]["inventory"] == [[pair, counts[pair]] for pair in pairs]
        candidates = list(prepare.passages(runes))
        candidate_starts[language] = len(candidates)
        used = {
            line for secret in reserved["packets"][language]
            for _, first, last in secret["locations"] for line in range(first, last + 1)
        }
        encr_train, encr_test, answer_records = [], [], []
        for _ in range(PACKETS):
            _, secret = prepare.prepare_packet(*rngs, candidates, pairs, used)
            chart = dict(zip(pairs, secret["chart"]))
            encoded = [[chart.get(pair) for pair in row] for row in secret["pairs"]]
            encr_train.append(encoded[:prepare.TRAIN_BODIES])
            encr_test.append(encoded[prepare.TRAIN_BODIES:])
            answer_records.append(secret)
        training[language], holdouts[language], answers[language] = encr_train, encr_test, answer_records
    for path, value in ((TRAINING, training), (HOLDOUTS, holdouts), (ANSWERS, answers)):
        write_json(path, value)
    write_json(PREPARATION, {
        **dose.timing(started, tick), "seeds": SEEDS,
        "source_bytes": source_bytes, "candidate_starts": candidate_starts,
        "packet_count_per_edition": PACKETS,
        "training_sha256": digest(TRAINING), "holdouts_sha256": digest(HOLDOUTS),
        "answers_sha256": digest(ANSWERS), "protocols_sha256": protocols(),
        "exclusion_receipts_sha256": {
            "primary": digest(dose.PRIMARY), "dose": digest(dose.FRESH_RESULT),
        },
    })
    print(f"Prepared {PACKETS} fresh packets per edition")


def plan_cohort():
    # This phase has no answer-file or holdout-stream read.
    started, tick = utc(), time.monotonic()
    training = read_json(TRAINING)
    plans = {
        language: [placement.plans(row) for row in cohort]
        for language, cohort in training.items()
    }
    write_json(PLANS, {
        **dose.timing(started, tick),
        "training_sha256": digest(TRAINING), "plans": plans,
    })
    print("Fixed all queried sites using the six training ciphertexts alone")


def requested_positions(policy, plan):
    return plan[policy]["positions"] if policy == "targeted32" else plan[policy]


def reveal_cohort():
    started, tick = utc(), time.monotonic()
    prep, plan = map(read_json, (PREPARATION, PLANS))
    assert prep["training_sha256"] == plan["training_sha256"] == digest(TRAINING)
    assert prep["holdouts_sha256"] == digest(HOLDOUTS)
    assert prep["answers_sha256"] == digest(ANSWERS)
    assert prep["finished_utc"] <= plan["started_utc"] <= plan["finished_utc"] <= started
    training, holdouts, secrets = map(read_json, (TRAINING, HOLDOUTS, ANSWERS))
    output = {}
    for language, cohort in training.items():
        packets = []
        for i, cipher in enumerate(cohort):
            provided = {}
            for policy, (num, _) in POLICIES.items():
                sites = requested_positions(policy, plan["plans"][language][i])
                spans = []
                for actual, pairs, positions in zip(cipher, secrets[language][i]["pairs"], sites):
                    assert len(positions) == len(set(positions)) == num
                    spans.append([[actual[j], pairs[j]] if actual[j] is not None else None for j in positions])
                provided[policy] = {"labelled": spans, "holdouts": holdouts[language][i]}
            packets.append(provided)
        output[language] = packets
    write_json(DISCLOSURES, {
        **dose.timing(started, tick),
        "plans_sha256": digest(PLANS), "packets": output,
    })
    print("Disclosed only the four planned anchor sets")


def predict_cohort():
    started, tick = utc(), time.monotonic()
    visible = read_json(DISCLOSURES)
    sealed = {
        language: [
            {policy: predict.predict_packet(given[policy], repeats)
             for policy, (_, repeats) in POLICIES.items()}
            for given in cohort
        ]
        for language, cohort in visible["packets"].items()
    }
    write_json(PREDICTIONS, sealed)
    write_json(SEAL, {
        **dose.timing(started, tick),
        "disclosures_sha256": digest(DISCLOSURES), "predictions_sha256": digest(PREDICTIONS),
    })
    print("Sealed the four masked predictions on every held-out body")


def verify_positions(training, plans):
    eligible = placement.independent_check(training, plans["targeted32"])
    for i, body in enumerate(training):
        assert plans["singleton64"][i] == list(range(64))
        assert plans["prefix32"][i] == list(range(32))
        spread = plans["spread32"][i]
        assert len(spread) == len(set(spread)) == 32
        assert all(31 * j <= index * (len(body) - 1) < 31 * (j + 1)
                   for index, j in enumerate(spread))
    return eligible


def replay_cohort(reserved, answers, training, holdouts, prep):
    source_rng, chart_rng, rival_rng = [random.Random(seed) for seed in SEEDS.values()]
    counts = {}
    for language, path in zip(("EN", "FI"), prep["source_bytes"]):
        runes = audit.verse_lines(ROOT / path, language)
        pairs, frequencies = audit.book_inventory(runes)
        assert reserved["books"][language]["inventory"] == [[p, frequencies[p]] for p in pairs]
        initial = audit.candidate_passages(runes)
        assert len(initial) == prep["candidate_starts"][language]
        past = [loc for packet in reserved["packets"][language] for loc in packet["locations"]]
        pool = [(loc, text) for loc, text in initial if not any(dose.overlap(loc, old) for old in past)]
        counts[language] = 0
        for secret, train, held in zip(answers[language], training[language], holdouts[language]):
            chart, inverse = audit.inverse_chart(chart_rng, pairs)
            assert chart == secret["chart"]
            assert [audit.inverse_chart(rival_rng, pairs)[0] for _ in held] == secret["wrong_charts"]
            for loc, expected, given in zip(secret["locations"], secret["pairs"], train + held):
                drawn, normalized = pool[source_rng.randrange(len(pool))]
                assert loc == list(drawn) and expected == normalized
                pool = [(candidate, text) for candidate, text in pool if not dose.overlap(drawn, candidate)]
                replayed = [next((g for g, meaning in inverse.items() if meaning == pair), None)
                            for pair in normalized]
                assert replayed == given
                counts[language] += len(replayed)
    return counts


def score_cohort():
    started, tick = utc(), time.monotonic()
    prep, plan, reveals, seal = map(read_json, (PREPARATION, PLANS, DISCLOSURES, SEAL))
    assert prep["protocols_sha256"] == protocols()
    assert prep["answers_sha256"] == digest(ANSWERS)
    assert plan["training_sha256"] == prep["training_sha256"] == digest(TRAINING)
    assert prep["holdouts_sha256"] == digest(HOLDOUTS)
    assert reveals["plans_sha256"] == digest(PLANS)
    assert seal["disclosures_sha256"] == digest(DISCLOSURES)
    assert seal["predictions_sha256"] == digest(PREDICTIONS)
    assert reveals["finished_utc"] <= seal["started_utc"] <= seal["finished_utc"] <= started
    training, holdouts, answers, fitted = map(read_json, (TRAINING, HOLDOUTS, ANSWERS, PREDICTIONS))
    reserved = reserved_inputs()
    books = {}
    for language, cohort in training.items():
        pairs = [p for p, _ in reserved["books"][language]["inventory"]]
        rows = {policy: [] for policy in POLICIES}
        placement_rows = []
        for i, train in enumerate(cohort):
            secret = answers[language][i]
            cipher = holdouts[language][i]
            schedule = plan["plans"][language][i]
            eligible = verify_positions(train, schedule)
            chart = dict(zip(pairs, secret["chart"]))
            replayed_train = [[chart.get(p) for p in row] for row in secret["pairs"][:prepare.TRAIN_BODIES]]
            assert replayed_train == train
            oracle_counts = [
                sum(eligible.issuperset(row[j:j + 3]) for j in range(len(row) - 2))
                for row in cipher
            ]
            for policy, (slots, repeats) in POLICIES.items():
                given = reveals["packets"][language][i][policy]
                assert given["holdouts"] == cipher
                sites = requested_positions(policy, schedule)
                for loc, cells, truth in zip(sites, given["labelled"], secret["pairs"]):
                    assert cells == [
                        [chart[pair], pair] if pair in chart else None
                        for pair in (truth[j] for j in loc)
                    ]
                row = dose.score_at(
                    given, secret, fitted[language][i][policy], pairs, dose.minimum_doses(given),
                    slots, repeats,
                )
                if repeats == 2:
                    assert all(v["covered"] <= bound for v, bound in zip(row["scores"], oracle_counts))
                rows[policy].append(row)
            details = schedule["targeted32"]
            if not details["dropped"]:
                assert [v["covered"] for v in rows["targeted32"][-1]["scores"]] == oracle_counts
            placement_rows.append({
                "recurrent_glyphs": len(eligible), "dropped": details["dropped"],
                "matching_attempts": details["flow_attempts"],
                "full_training_coverage_ceiling_by_body": oracle_counts,
            })
        books[language] = {
            "policies": {policy: dose.combine(batch, 18) for policy, batch in rows.items()},
            "placement": placement_rows,
        }
    replayed = replay_cohort(reserved, answers, training, holdouts, prep)
    receipt = {
        "books": books, "protocols_sha256": protocols(), "preparation": prep, "prediction_seal": seal,
        "plan_sha256": digest(PLANS), "code_sha256": {
            "placement.py": digest(Path(placement.__file__)), "fresh.py": digest(Path(__file__)),
        },
        "qualifies": {
            policy: all(row["policies"][policy]["qualified"] for row in books.values())
            for policy in POLICIES
        },
        "evaluation": {
            **dose.timing(started, tick),
            "independently_replayed_pair_units": replayed,
        },
        "command": " && ".join(
            f"python3 -B scripts/work/W124/fresh.py {phase}" for phase in ("prepare", "plan", "reveal", "predict", "score")
        ),
    }
    write_json(RESULT, receipt)
    print({"qualifies": receipt["qualifies"], "packets_at_20_percent": {
        language: {p: v["packets_at_20_percent"] for p, v in row["policies"].items()}
        for language, row in books.items()
    }})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    phases = {
        "prepare": prepare_cohort, "plan": plan_cohort, "reveal": reveal_cohort,
        "predict": predict_cohort, "score": score_cohort,
    }
    parser.add_argument("phase", choices=phases)
    phases[parser.parse_args().phase]()


if __name__ == "__main__":
    main()
