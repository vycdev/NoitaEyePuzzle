"""Independent dose-cohort eligibility, score, and model-selection audit."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import fsum
from pathlib import Path
from statistics import mean
from time import perf_counter

from replay350 import BULK, RESULTS, ROOT, GLYPHS, PERIOD, LENGTHS, SOURCES
from replay350 import audit_twin, digest, difference, histogram, independent_books
from replay350 import load, log_score, normalized_pairs, phase_order, physical_panels, rng, sign_tail

NAMESPACE = "W350|dose"
DOSES = [0, 4, 8, 12, 16, 17]
MENU = [(w, a) for w in (0, 2, 4, 6, 8) for a in (1, 2, 4, 8, 16, 32, 64)]


def middle_thirds(language):
    return [source[len(source) // 3:2 * len(source) // 3] for source in independent_books(language)]


def literal_starts(source, length, forbidden, shifts, used):
    deltas = [(b - a) % GLYPHS for a, b in zip(source, source[1:])]
    forbidden_deltas = [(a - b) % GLYPHS for a, b in zip(shifts, shifts[1:] + shifts[:1])]
    candidates = [i for i in range(len(source) - length + 1) if source[i] != forbidden
                  and all(i >= end or i + length <= start for start, end in used)]
    for offset in range(length - 1):
        delta = forbidden_deltas[offset % PERIOD]
        candidates = [start for start in candidates if deltas[start + offset] != delta]
        if not candidates:
            break
    return candidates


def reconstruct(case, sources, used):
    language, index = case["language"], case["index"]
    for attempt, outcome in enumerate(case["attempts"], 1):
        def draw(*parts):
            return rng(NAMESPACE, language, index, attempt, *parts)

        pair_order = phase_order(draw("phase-pairs"))
        shift_list = draw("shifts").sample(range(GLYPHS), PERIOD // 2)
        phase_to_shift = {phase: shift for pair, shift in zip(pair_order, shift_list) for phase in pair}
        shifts = [phase_to_shift[phase] for phase in range(PERIOD)]
        perm = list(range(GLYPHS))
        draw("glyph-order").shuffle(perm)
        phase_zero_row = perm[shifts[0]:] + perm[:shifts[0]]
        windows = []
        rune_ids = draw("runes").sample(range(1, 51), 9)
        for body, (number, framed_length) in enumerate(zip(rune_ids, LENGTHS)):
            length = framed_length - 1
            support = literal_starts(sources[number - 1], length, phase_zero_row.index(66), shifts, used[number])
            if not support:
                assert outcome == f"empty_body_{body}"
                break
            rank = draw("start", body).randrange(len(support))
            start = support[rank]
            windows.append([number, start, start + length, len(support), rank])
        if len(windows) < 9:
            continue
        panels = physical_panels(sources, windows, shifts, perm)
        assert tuple(map(len, panels)) == LENGTHS
        assert all(panel[0] == 66 and all(a != b for a, b in zip(panel, panel[1:])) for panel in panels)
        coverage = len({c for panel in panels for c in panel[1:]})
        if coverage < GLYPHS:
            assert outcome == f"palette_{coverage}"
            continue
        assert outcome == "accepted" and attempt == len(case["attempts"])
        assert (pair_order, shifts, perm, windows) == (case["phase_pairs_in_draw_order"], case["shifts"],
                                                     case["glyph_order"], case["windows"])
        assert case["pairing"] == normalized_pairs(pair_order)
        assert len(set(shifts)) == 17 and set(Counter(shifts).values()) == {2}
        for number, start, end, *_ in windows:
            used[number].append((start, end))
        return panels
    assert case["status"] == "proposal_cap" and len(case["attempts"]) == 256
    return None


def check_corruptions(case, matchings):
    language, index = case["language"], case["index"]
    original = list(map(tuple, case["pairing"]))
    order = original.copy()
    rng(NAMESPACE, language, index, "corruption-order").shuffle(order)
    assert len(matchings) == len(DOSES) == len(case["corruption_attempts"])
    for dose, grouping, accepted in zip(DOSES, matchings, case["corruption_attempts"]):
        pairs = set(map(tuple, grouping))
        assert sorted(label for pair in pairs for label in pair) == list(range(PERIOD))
        assert len(pairs.intersection(original)) == 17 - dose
        assert set(order[dose:]) == pairs.intersection(original)
        if dose == 0:
            assert accepted == 0
            continue
        stream = rng(NAMESPACE, language, index, "corruption", dose)
        vertices = sorted(vertex for pair in order[:dose] for vertex in pair)
        rejected_pairs = set(order[:dose])
        assert 1 <= accepted <= 256
        for attempt in range(1, accepted + 1):
            labels = list(vertices)
            stream.shuffle(labels)
            candidate = {tuple(sorted(labels[i:i + 2])) for i in range(0, len(labels), 2)}
            if candidate & rejected_pairs:
                assert attempt < accepted
            else:
                assert attempt == accepted and pairs == candidate.union(order[dose:])


class CounterFold:
    def __init__(self, panels, train, test):
        self.train = histogram(panels, train)
        self.test = histogram(panels, test)
        self.n_train = [sum(count.values()) for count in self.train]
        self.n_test = [sum(count.values()) for count in self.test]
        self.cache = {}

    def direction(self, phase, partner, w, a):
        if w == 0:
            partner = phase
        key = phase, partner, w, a
        if key not in self.cache:
            exponents = Counter()
            for label, uses in self.test[phase].items():
                numerator = (self.train[phase][label] << 3) + w * self.train[partner][label] + a
                exponents[numerator] += uses
            denominator = (self.n_train[phase] << 3) + w * self.n_train[partner] + GLYPHS * a
            exponents[denominator] -= self.n_test[phase]
            self.cache[key] = exponents, log_score(exponents)
        return self.cache[key]

    def log_total(self, pairs, w, a):
        return fsum(self.direction(phase, partner, w, a)[1] for x, y in pairs
                    for phase, partner in ((x, y), (y, x)))

    def factors(self, pairs, w, a):
        out = Counter()
        for x, y in pairs:
            out.update(self.direction(x, y, w, a)[0])
            out.update(self.direction(y, x, w, a)[0])
        return out


def ticket_comparison(packet, row):
    panels = packet["panels"]
    folds = [CounterFold(panels, [n for n in range(6) if n != held], [held]) for held in range(6)]
    last = CounterFold(panels, range(6), range(6, 9))
    assert sum(last.n_test) == 278
    results = []
    max_error = 0.0
    for pairs, sealed in zip(packet["matchings"], row["doses"]):
        fit = [fsum(fold.log_total(pairs, w, a) for fold in folds) for w, a in MENU]
        best = min(range(len(MENU)), key=lambda index: (-fit[index], MENU[index]))
        independent = min(range(7), key=lambda index: (-fit[index], MENU[index]))
        assert len(sealed["cv"]) == len(MENU)
        assert tuple(sealed["chosen"]) == MENU[best] and tuple(row["separate_choice"]) == MENU[independent]
        maximum_cv_error = max(abs(a - b) for a, b in zip(fit, sealed["cv"]))
        max_error = max(max_error, maximum_cv_error)
        result = {"choice": sealed["chosen"], "separate_choice": row["separate_choice"]}
        for family, tuned, separate in [("fixed", (8, 8), (0, 8)), ("tuned", MENU[best], MENU[independent])]:
            paired = last.factors(pairs, *tuned)
            unpaired = last.factors(pairs, *separate)
            assert abs(log_score(paired) - sealed[family]) < 1e-10
            assert abs(log_score(unpaired) - row[f"separate_{family}"]) < 1e-10
            result[family] = difference(paired, unpaired)
        results.append(result)
    assert max_error < 1e-10
    return results, max_error


def grade(cases):
    report = {}
    for family in ("fixed", "tuned"):
        doses = []
        for column, dose in enumerate(DOSES):
            editions = {}
            for language in SOURCES:
                group = [case for case in cases if case["language"] == language and case["status"] == "complete"]
                arms = {}
                for arm in ("plant", "euler"):
                    rows = [case[arm][column] for case in group]
                    if not rows:
                        continue
                    contrasts = [row[family] for row in rows]
                    scores = [log_score(delta) / 278 for delta in contrasts]
                    arms[arm] = {"gain": mean(scores), "range": [min(scores), max(scores)],
                                 "choice_counts": sorted(Counter(tuple(row["choice"]) for row in rows).items()),
                                 "separate_choices": sorted(Counter(tuple(row["separate_choice"]) for row in rows).items())}
                    if arm == "plant":
                        arms[arm]["sign_tail"] = sign_tail(contrasts)
                passed = (len(group) == 16 and arms["plant"]["gain"] >= .02
                          and arms["plant"]["sign_tail"]["p"] <= .05 and arms["euler"]["gain"] < .02)
                editions[language] = {"passed": passed, "complete": len(group), "arms": arms}
            doses.append({"replaced_pairs": dose, "editions": editions,
                          "passed": all(edition["passed"] for edition in editions.values())})
        passed_through = None
        for entry in doses:
            if not entry["passed"]:
                break
            passed_through = entry["replaced_pairs"]
        report[family] = {"passed_through": passed_through, "doses": doses}
    return report


def main():
    begin = perf_counter()
    public = BULK / "dose_packets.json"
    scores = RESULTS / "dose_scores.json"
    seal = load(RESULTS / "dose_seal.json")
    assert seal["packets_sha256"] == digest(public)
    assert seal["scores_sha256"] == digest(scores)
    assert seal["scorer_sha256"] == digest(ROOT / "scripts/work/W350/dose350.py")
    for filename, pin in load(RESULTS / "dose_freeze.json")["sha256"].items():
        path = ROOT / filename
        if path == Path(__file__).resolve() and digest(path) != pin:
            path = BULK / "replay_dose350.initial.py"
        assert digest(path) == pin, filename
    packets = {packet["id"]: packet for packet in load(public)}
    sealed = {row["id"]: row for row in load(scores)}
    assert packets.keys() == sealed.keys() and len(packets) == seal["tickets"]

    answers_path = BULK / "dose_answers.json"
    generation = load(BULK / "dose_generation.json")
    assert digest(answers_path) == generation["answer_sha256"]
    assert digest(public) == generation["public_sha256"]
    answers = load(answers_path)
    assert answers["namespace"] == NAMESPACE
    sources = {language: middle_thirds(language) for language in SOURCES}
    occupied = {language: defaultdict(list) for language in SOURCES}
    cases, verified_ids, max_error = [], set(), 0.0
    for answer in answers["cases"]:
        language, index = answer["language"], answer["index"]
        original = reconstruct(answer, sources[language], occupied[language])
        case = {field: answer[field] for field in ("language", "index", "status")}
        case.update({"proposal_count": len(answer["attempts"]), "outcomes": Counter(answer["attempts"])})
        cases.append(case)
        if answer["status"] != "complete":
            continue
        ids = answer["tickets"]
        plant, twin = packets[ids["plant"]], packets[ids["euler"]]
        assert plant["panels"] == original and plant["matchings"] == twin["matchings"]
        case["changed"] = audit_twin(original, twin["panels"])
        check_corruptions(answer, plant["matchings"])
        case["corruption_attempts"] = answer["corruption_attempts"]
        for arm, ticket in ids.items():
            assert sha256(f"{NAMESPACE}|{language}|{index}|{arm}|ticket".encode()).hexdigest()[:24] == ticket
            results, error = ticket_comparison(packets[ticket], sealed[ticket])
            max_error = max(max_error, error)
            case[arm] = results
            verified_ids.add(ticket)
    assert verified_ids == packets.keys() and len(cases) == 32
    grades = grade(cases)
    for case in cases:
        for arm in ("plant", "euler"):
            for row in case.get(arm, []):
                for family in ("fixed", "tuned"):
                    row[family] = log_score(row[family]) / 278
    audit = {"grades": grades, "cases": cases, "generation": generation,
             "max_cv_score_error": max_error, "audit_seconds": perf_counter() - begin,
             "auditor_sha256": digest(Path(__file__)),
             "verified_cv_scores": len(verified_ids) * len(DOSES) * len(MENU),
             "verified_heldout_scores": len(verified_ids) * (2 * len(DOSES) + 2)}
    with (RESULTS / "dose_audit.json").open("x", encoding="utf-8") as handle:
        json.dump(audit, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")
    for family, details in grades.items():
        print(family, "qualified through", details["passed_through"])
        for dose in details["doses"]:
            print(dose["replaced_pairs"], {language: {arm: round(values["gain"], 6)
                  for arm, values in edition["arms"].items()} for language, edition in dose["editions"].items()})
    print(f"Audited {len(verified_ids)} tickets in {audit['audit_seconds']:.3f}s")


if __name__ == "__main__":
    main()
