"""Test a common rail order against independent orders on held-out bodies."""

import json
import random
from time import perf_counter, process_time

import followups
import gate
import replay
import solver


SEED = 20261203268
FIT = (0, 2, 4, 6, 8)
HOLDOUT = (1, 3, 5, 7)
DIAGONAL = tuple(range(0, solver.MENU, len(solver.ORDERS) + 1))
HOLDOUT_CELLS = sum(solver.LENGTHS[i] - 2 for i in HOLDOUT)
GAIN = HOLDOUT_CELLS * solver.SCALE // 10


class EqualOrderRandom(random.Random):
    def choice(self, choices):
        return super().choice(tuple(choices[i] for i in DIAGONAL))


def draw_controls(books, baseline):
    rng = random.Random(SEED)
    for language, book in books.items():
        used = [origin for case in baseline if case["language"] == language and "origins" in case
                for origin in case["origins"]]
        lo, hi = book.splits["develop"]
        edges = [lo + (hi - lo) * i // 4 for i in range(5)]
        for band, (left, right) in enumerate(zip(edges, edges[1:]), 1):
            name = f"shared_{band}"
            book.splits[name] = (left, right)
            windows = gate.Windows(book, name)
            for index in range(1, 4):
                fields = {"id": f"shared_{language}_{band}_{index}", "language": language,
                          "band": band, "case": index}
                key_rng = EqualOrderRandom(rng.getrandbits(128))
                text_rng = random.Random(rng.getrandbits(128))
                try:
                    case = gate.draw_plant(windows, used, key_rng, text_rng)
                except gate.ConstructionFailure as error:
                    yield {**fields, "failure": str(error)}
                    continue
                assert case["key"][0] == case["key"][1]
                replay.verify(case["ciphertext"], case["plaintext"], case["key"])
                yield {**fields, **case}


def decode_and_verify(ciphertext, planted, index, language, held_score, tables):
    key = solver.key_orders(solver.ORDER_PAIRS[index])
    texts = [replay.inverse(row, key) for row in ciphertext]
    replay.verify(ciphertext, texts, key)
    assert replay.score([texts[i] for i in HOLDOUT], tables[language]) == held_score
    distances = [sum(a != b for a, b in zip(left, right)) for left, right in zip(planted, texts)]
    return {"key": key, "holdout_score": held_score, "fit_errors": sum(distances[i] for i in FIT),
            "holdout_errors": sum(distances[i] for i in HOLDOUT), "all_errors": sum(distances)}


def compare(case, model):
    start = process_time()
    summary = gate.case_summary(case)
    if "failure" in case:
        return summary
    models = [model["tables"][language] for language in solver.LANGUAGES]
    ciphertext = case["ciphertext"]
    truth = case["plaintext"]
    ranks = tuple(map(solver.declock, ciphertext))
    train_scores = solver.all_scores(tuple(ranks[i] for i in FIT), models)
    heldout_scores = solver.all_scores(tuple(ranks[i] for i in HOLDOUT), models)
    if process_time() - start >= solver.CPU_LIMIT:
        return {**summary, "status": "cap"}
    language = case["language"]
    model_index = solver.LANGUAGES.index(language)
    trained = train_scores[model_index]
    holdout = heldout_scores[model_index]
    independent = max(range(solver.MENU), key=trained.__getitem__)
    equal = max(DIAGONAL, key=trained.__getitem__)
    independent_result = decode_and_verify(ciphertext, truth, independent, language, holdout[independent], model["tables"])
    equal_result = decode_and_verify(ciphertext, truth, equal, language, holdout[equal], model["tables"])
    equal_full_best = {}
    for lang, first, second in zip(solver.LANGUAGES, train_scores, heldout_scores):
        order = max(DIAGONAL, key=lambda i: first[i] + second[i])
        best_score = first[order] + second[order]
        orders = solver.key_orders(solver.ORDER_PAIRS[order])
        text = [replay.inverse(row, orders) for row in ciphertext]
        replay.verify(ciphertext, text, orders)
        assert replay.score(text, model["tables"][lang]) == best_score
        equal_full_best[lang] = {"score": best_score, "key": orders,
                                 "errors": len(gate.differences(truth, text)),
                                 "margin": best_score - model["thresholds"][lang]}
    if process_time() - start >= solver.CPU_LIMIT:
        return {**summary, "status": "cap"}
    winner = max(solver.LANGUAGES, key=lambda lang: equal_full_best[lang]["margin"])
    gain = holdout[independent] - holdout[equal]
    return {**summary, "status": "complete", "holdout_gain": gain, "independent": independent_result,
            "equal": equal_result, "full_equal_best": equal_full_best,
            "full_equal_selected": winner if equal_full_best[winner]["margin"] >= 0 else None,
            "cpu_seconds": process_time() - start}


def main():
    start = perf_counter()
    _, model, books = gate.check_freeze()
    natural = json.loads((followups.PATH / "natural_parents.json").read_bytes())
    shared = list(draw_controls(books, natural + followups.load_known()))
    draw_pin = gate.write(followups.PATH / "shared_parents.json", shared)
    panels = {}
    for name, cases in (("independent", natural), ("equal", shared)):
        panels[name] = [compare(case, model) for case in cases]
        print(f"{name} panel complete", flush=True)
    independent_ok = sum(case["holdout_gain"] >= GAIN and case["independent"]["all_errors"] == 0
                         for case in panels["independent"] if case.get("status") == "complete")
    shared_ok = sum(case["holdout_gain"] == 0 and case["independent"]["all_errors"] == case["equal"]["all_errors"] == 0
                    for case in panels["equal"] if case.get("status") == "complete")
    gate.write(gate.RESULT / "shared_orders.json", {
        "utc": gate.now(), "panels": panels, "seed": SEED, "equal_plants": draw_pin,
        "independent_qualifying": independent_ok, "equal_qualifying": shared_ok,
        "qualified": independent_ok >= 36 and shared_ok >= 20,
        "fit_bodies": FIT, "holdout_bodies": HOLDOUT, "holdout_trigrams": HOLDOUT_CELLS,
        "wall_seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
