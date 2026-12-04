"""Independently replay representative controlled sources and their harmonic scores."""

from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path
from random import Random
import json
import time

from dose_audit import fit_counts, occupied
from replay import BULK, RESULTS, VOCABULARIES, audit_anchors, max_score, read, replay_accuracy, sha, utc
from spectrum_audit import verify_spectral

LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
SWITCH = {"12/25": ((2, 5), (3, 5)), "16/25": ((8, 15), (4, 5)), "4/5": ((2, 3), (1, 1))}


def random_case(lang, period, number, field, rate=None):
    parts = ("W228", "20261204023900", "markov", lang, str(period), str(number))
    return Random("|".join((*parts, field) if rate is None else (*parts, rate, field)))


def alphabet_classes(lang):
    alphabet, vowel_letters = VOCABULARIES[lang]
    return [[i for i in range(len(alphabet)) if (alphabet[i] in vowel_letters) == bool(role)]
            for role in (0, 1)]


def replay_generator(settings, truth):
    lang, period, num, rate, arm = (truth[item] for item in ("language", "period", "trio", "rate", "arm"))
    ranks = alphabet_classes(lang)
    charts_rng = random_case(lang, period, num, "chart")
    charts = [charts_rng.sample(range(83), k=83) for _ in range(period)]
    assert truth["charts"] == charts
    plain_rng = random_case(lang, period, num, "source", rate)
    residue_rng = random_case(lang, period, num, "residue", rate)
    count = 0
    for original, cipher, row, n in zip(truth["source"], settings["bodies"], truth["bodies"], LENGTHS):
        for start in range(1, 4097):
            role = int(plain_rng.randrange(5) < 2)
            tokens = [ranks[role][plain_rng.randrange(len(ranks[role]))]]
            for i in range(1, n):
                threshold, size = SWITCH[rate][role]
                if plain_rng.randrange(size) < threshold:
                    role = 1 - role
                tokens.append(ranks[role][plain_rng.randrange(len(ranks[role]))])
            coded = [charts[i % period][letter] for i, letter in enumerate(tokens)]
            if all(a != b for a, b in zip(coded[:-1], coded[1:])):
                break
        else:
            raise AssertionError("Capped source in complete case")
        if arm == "ordered":
            assert original == tokens and cipher == coded and row["proposals"] == start
            count += start
            continue
        for proposal in range(1, 4097):
            assigned = tokens[:]
            for residue in range(8):
                locations = [i for i in range(1, n - 1) if i % 8 == residue]
                rearranged = residue_rng.sample([tokens[i] for i in locations], k=len(locations))
                for position, letter in zip(locations, rearranged):
                    assigned[position] = letter
            coded = [charts[i % period][letter] for i, letter in enumerate(assigned)]
            if all(a != b for a, b in zip(coded[:-1], coded[1:])):
                break
        else:
            raise AssertionError("Capped residue control in complete case")
        assert original == assigned and cipher == coded and row["proposals"] == proposal
        count += start + proposal
    return count


def verify_oracle(truth, fit, candidate, supplied):
    _, vowel_letters = VOCABULARIES[truth["language"]]
    alphabet = VOCABULARIES[truth["language"]][0]
    charts = truth["charts"]
    n_vowels = len(vowel_letters)
    complete_support = {i: {glyph: alphabet[letter] in vowel_letters
                            for letter, glyph in enumerate(charts[i % truth["period"]][:len(alphabet)])}
                        for i in range(candidate)}
    complete_count = sum(len(row) for row in complete_support.values())
    perfect_agreement = Fraction(1) - Fraction(
        sum(max(clusters.count(True), clusters.count(False))
            for clusters in map(lambda row: list(row.values()), complete_support.values())),
        complete_count,
    )
    assert perfect_agreement == Fraction(min(n_vowels, len(alphabet) - n_vowels), len(alphabet))
    majority, total = 0, 0
    for i, phase in enumerate(fit["phases"]):
        votes = [complete_support[i][glyph] for glyph in phase["eligible"]]
        majority += max(votes.count(True), votes.count(False))
        total += len(votes)
    assert (str(1 - Fraction(majority, total)) if total else None) == supplied


def run():
    began, clock = utc(), time.perf_counter()
    seal = read(RESULTS / "MARKOV_SEAL.json")
    given = read(RESULTS / "MARKOV.json")
    for filename, digest in seal["prediction_scripts"].items():
        assert sha(Path(__file__).parent / filename) == digest
    hashes = {**seal["generation"], "predictions": seal["predictions"]}
    contents = {}
    counts = Counter()
    pairs = defaultdict(dict)
    for field in ("inputs", "answers", "predictions"):
        path = BULK / f"markov_{field}.json"
        assert sha(path) == hashes[field]
        contents[field] = read(path)
    for key, packet in contents["inputs"].items():
        truth = contents["answers"][key]
        saved = given["cases"][key]
        if packet is None:
            assert saved["issue"] == truth["issue"]
            counts["capped"] += 1
            continue
        lang, period, number, rate, arm = (truth[item] for item in ("language", "period", "trio", "rate", "arm"))
        assert tuple(map(len, packet["bodies"])) == LENGTHS
        pairs[lang, period, number, rate][arm] = (truth, packet, saved)
        if number <= 2:
            counts["independent_generator_proposals"] += replay_generator(packet, truth)
            counts["independent_generator_packets"] += 1
        audit_anchors(packet, truth)
        roles = set(alphabet_classes(lang)[1])
        adjacency = 0
        for body, ciphertext in zip(truth["source"], packet["bodies"]):
            chartbook = truth["charts"]
            assert all(len(chart) == len(set(chart)) == 83 for chart in chartbook)
            inverse = [{g: i for i, g in enumerate(chart)} for chart in chartbook]
            assert [inverse[pos % period][g] for pos, g in enumerate(ciphertext)] == body
            assert all(x != y for x, y in zip(ciphertext, ciphertext[1:]))
            adjacency += sum((x in roles) != (y in roles) for x, y in zip(body, body[1:]))
            counts["replayed_letters"] += len(body)
        assert adjacency == saved["actual_role_crossings"]
        for model, result in contents["predictions"][key].items():
            for candidate, fit in result.items():
                fit_counts(packet, int(candidate), fit)
                counts["score_replays"] += 1
                if model == "spectral" and number <= 2 and int(candidate) == period:
                    n_svd, _ = verify_spectral(packet, int(candidate), fit, True)
                    counts["direct_svd"] += n_svd
                if model == "medoids" and int(candidate) % period == 0:
                    verify_oracle(truth, fit, int(candidate), saved["perfect_role"][candidate])
                    counts["harmonic_scores"] += 1
            score, winners = max_score(result)
            assert winners == saved["models"][model]["winners"]
            at_truth = result[str(period)]
            ba = replay_accuracy(packet, truth, at_truth)
            reported = saved["models"][model]
            assert (reported["ba"], reported["maximum"], reported["true_score"], reported["true_bins"]) == (
                ba["mean"] if ba else None, str(score) if score is not None else None,
                at_truth["score"], at_truth["eligible"],
            )
            assert reported["ba70"] == (ba is not None and Fraction(ba["mean"]) >= Fraction(7, 10)
                                        and at_truth["eligible"] >= 12)
    strongest = defaultdict(Counter)
    harmonic = defaultdict(Counter)
    for (lang, period, number, rate), pair in pairs.items():
        assert len(pair) == 2
        before, source, reported = pair["ordered"]
        after, surrogate, null = pair["residue"]
        assert before["charts"] == after["charts"]
        assert occupied(before["source"]) == occupied(after["source"])
        assert [x[0] for x in before["source"]] == [x[0] for x in after["source"]]
        assert [x[-1] for x in before["source"]] == [x[-1] for x in after["source"]]
        assert occupied(source["bodies"]) == occupied(surrogate["bodies"])
        assert reported["perfect_role"] == null["perfect_role"]
        truth_score = reported["perfect_role"][str(period)]
        for candidate, value in reported["perfect_role"].items():
            if int(candidate) > period and value is not None and truth_score is not None:
                compare = Fraction(value) - Fraction(truth_score)
                family = f"{lang}_{period}_vs_{candidate}"
                harmonic[family]["higher" if compare > 0 else "tie" if compare == 0 else "lower"] += 1
        if rate == "4/5":
            for model in reported["models"]:
                real, shuf = (row["models"][model]["true_score"] for row in (reported, null))
                if real is not None and shuf is not None:
                    d = Fraction(real) - Fraction(shuf)
                    strongest[f"{model}_{lang}_{period}"]["wins" if d > 0 else "losses" if d < 0 else "ties"] += 1
    assert all(all(row[name] == harmonic[key][name] for name in row) for key, row in given["harmonics"].items())
    tails = {}
    for family, result in given["matched_strong_sign_tests"].items():
        ct = strongest[family]
        assert [result[k] for k in ("wins", "losses", "ties")] == [ct[k] for k in ("wins", "losses", "ties")]
        n = ct["wins"] + ct["losses"]
        tails[family] = Fraction(sum(comb(n, k) for k in range(ct["wins"], n + 1)), 2 ** n)
        assert tails[family] == Fraction(result["tail"])
    running = Fraction()
    for i, family in enumerate(sorted(tails, key=tails.get)):
        running = max(running, min(Fraction(1), (len(tails) - i) * tails[family]))
        assert running == Fraction(given["matched_strong_sign_tests"][family]["holm"])
    result = {"start_utc": began, "end_utc": utc(), "seconds": time.perf_counter() - clock,
              "counts": dict(counts), "matched_pairs": len(pairs), "independent_script_sha256": sha(Path(__file__))}
    with (RESULTS / "MARKOV_REPLAY.json").open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(result, flush=True)


if __name__ == "__main__":
    run()
