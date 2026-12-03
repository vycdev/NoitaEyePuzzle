"""Match anonymous-token counts in nonoverlapping donor tetragrams."""

import argparse
from collections import Counter
from functools import lru_cache
import time

from match import OUT as MATCH, WIDTH, winners
from packets import ALPHABETS, BULK, RESULTS, bodies, dump, load, pin, read_book
from score import Tetragrams, tables_for
from verify import EPSILON, LiteralScorer, names_for


OUT = BULK / "exposure"
EMPTY = (0, 0, 0, 0, 0)
ARMS = ("single", "multi", "single_reversed", "multi_reversed")


def add(left, right):
    return tuple(a + b for a, b in zip(left, right))


def donor_windows(packet, target):
    rows = list(bodies(bytes.fromhex(packet["vector"])))
    fragment = rows[(target + 1) % len(rows)][32:32 + WIDTH]
    return [fragment[i:i + 4] for i in range(len(fragment) - 3)]


def choose(single, multi):
    possible = set(single) & set(multi)
    typing = min(possible, key=lambda count: (-sum(count), count, single[count], multi[count]))
    return typing, single[typing], multi[typing]


def dp(records):
    @lru_cache(maxsize=None)
    def suffix(start):
        if start >= len(records):
            return {EMPTY: ()}
        table = suffix(start + 1).copy()
        if records[start] is not None:
            for counts, starts in suffix(start + 4).items():
                signature = add(records[start], counts)
                candidate = (start, *starts)
                if signature not in table or candidate < table[signature]:
                    table[signature] = candidate
        return table
    return suffix(0)


def score():
    begun = time.monotonic()
    OUT.mkdir(exist_ok=False)
    source = MATCH / "input.json"
    models = {language: Tetragrams(read_book(language)[0], alpha) for language, alpha in ALPHABETS.items()}
    snapshots = []
    for packet in load(source)["packets"]:
        language = packet["language"]
        hidden, mappings = tables_for(packet)
        model = models[language]
        folds = []
        for target in range(9):
            grams = donor_windows(packet, target)
            signatures = [tuple(gram.count(site) for site in hidden) for gram in grams]
            single = dp([vector if sum(vector) == 1 else None for vector in signatures])
            multi = dp([vector if sum(vector) >= 2 else None for vector in signatures])
            typing, starts, alternatives = choose(single, multi)
            picks = {}
            for arm, window_ids in zip(ARMS, (starts, alternatives, starts, alternatives)):
                ordered = [grams[i][::-1] if arm.endswith("reversed") else grams[i] for i in window_ids]
                weights = [[model.log(gram.translate(mapping)) for gram in ordered] for mapping in mappings]
                picks[arm] = winners(weights, range(len(ordered)))
            folds.append(dict(counts=typing, single=starts, multi=alternatives, picks=picks))
        snapshots.append(dict(case=packet["case"], folds=folds))
    path = OUT / "seal.json"
    dump(path, dict(input=pin(source), choices=snapshots, elapsed_seconds=time.monotonic() - begun))
    print(pin(path), flush=True)


def enumeration(indices, grams, hidden):
    result = {}

    def visit(lo, selected, signature):
        count = tuple(signature.get(site, 0) for site in hidden)
        if count not in result or selected < result[count]:
            result[count] = selected
        for start in indices:
            if start >= lo:
                visit(start + 4, (*selected, start), signature + Counter(grams[start]))

    visit(0, (), Counter())
    return result


def audit(packet, sealed, model):
    hidden, tables = names_for(packet)
    examined, comparisons = 0, 0
    for target, fold in enumerate(sealed["folds"]):
        grams = donor_windows(packet, target)
        single, multi = [], []
        for i, gram in enumerate(grams):
            masked = [site for site in gram if site in hidden]
            if len(masked) == 1:
                single.append(i)
            if len(masked) >= 2:
                multi.append(i)
        ordinary = enumeration(single, grams, hidden)
        completed = enumeration(multi, grams, hidden)
        examined += len(ordinary) + len(completed)
        signature, singly, jointly = choose(ordinary, completed)
        assert (list(signature), list(singly), list(jointly)) == (fold["counts"], fold["single"], fold["multi"])
        for arm, selected in zip(ARMS, (singly, jointly, singly, jointly)):
            named = [[grams[i].translate(table) for i in selected] for table in tables]
            weight = [sum(model.weight(gram[::-1] if arm.endswith("reversed") else gram) for gram in row)
                      for row in named]
            winner = [i for i, value in enumerate(weight) if max(weight) - value <= len(selected) * EPSILON]
            assert (winner if selected else []) == fold["picks"][arm]
            comparisons += len(weight) if selected else 0
    return examined, comparisons


def grade(packet, answer, sealed):
    rows = list(bodies(bytes.fromhex(packet["vector"])))
    hidden, names = tables_for(packet)
    arms = {arm: Counter() for arm in ARMS}
    matched, tokens, single_windows, multi_windows = 0, 0, 0, 0
    types = Counter()
    for row, fold in zip(rows, sealed["folds"]):
        if not any(fold["counts"]):
            continue
        matched += 1
        tokens += sum(fold["counts"])
        single_windows += len(fold["single"])
        multi_windows += len(fold["multi"])
        types[sum(fold["counts"])] += 1
        gold = answer["mapping"]
        withheld = [i for i, site in enumerate(row) if site in hidden]
        for arm, candidates in fold["picks"].items():
            options = [{names[j][row[i]] for j in candidates} for i in withheld]
            call = sum(option == {gold[row[i]]} for i, option in zip(withheld, options))
            direct = [row.translate(names[j]) for j in candidates]
            assert call == sum({labelled[i] for labelled in direct} == {gold[row[i]]} for i in withheld)
            arms[arm].update(correct=call, cells=len(withheld), called=sum(len(option) == 1 for option in options))
    return dict(
        case=packet["case"], variant=packet["variant"], language=packet["language"],
        matched_folds=matched, matched_hidden_cells=tokens, types=types, singly_windows=single_windows,
        multiply_windows=multi_windows, arms=arms,
    )


def reveal(seal_hash):
    begun = time.monotonic()
    path = OUT / "seal.json"
    assert pin(path)["sha256"] == seal_hash
    report = load(path)
    source = MATCH / "input.json"
    assert report["input"] == pin(source)
    payload = load(source)
    models = {language: LiteralScorer(language) for language in ALPHABETS}
    examined, compared = 0, 0
    assert len(payload["packets"]) == len(report["choices"]) == 32
    for packet, summary in zip(payload["packets"], report["choices"]):
        assert packet["case"] == summary["case"]
        n, m = audit(packet, summary, models[packet["language"]])
        examined += n
        compared += m
    truth = MATCH / "evaluator.json"
    assert payload["evaluator"] == pin(truth)
    answers = {item["case"]: item for item in load(truth)["cases"]}
    cases = [grade(packet, answers[packet["case"]], summary)
             for packet, summary in zip(payload["packets"], report["choices"])]
    dump(RESULTS / "exposure.json", dict(
        cases=cases, independent_types=examined, comparisons=compared, seal=seal_hash,
        scoring_seconds=report["elapsed_seconds"], replay_seconds=time.monotonic() - begun,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("score", "reveal"))
    parser.add_argument("seal_hash", nargs="?")
    args = parser.parse_args()
    if args.step == "reveal":
        if not args.seal_hash:
            parser.error("reveal requires the score seal digest")
        reveal(args.seal_hash)
    else:
        score()
