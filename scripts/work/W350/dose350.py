"""Fresh pairing-corruption cohort and train-only prior/weight selection."""

from collections import defaultdict
from hashlib import sha256
import json
from math import fsum, log
from pathlib import Path
import sys
from time import perf_counter

from score350 import LABELS, PERIOD, cells

NAMESPACE = "W350|dose"
DOSES = (0, 4, 8, 12, 16, 17)
PRIORS = (1, 2, 4, 8, 16, 32, 64)  # Eighths.
WEIGHTS = (0, 2, 4, 6, 8)
MENU = [(weight, prior) for weight in WEIGHTS for prior in PRIORS]
ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W350"
RESULTS = ROOT / "results/work/W350"


def corrupt(pairs, language, index):
    from design350 import canonical, seeded

    order = pairs.copy()
    seeded(NAMESPACE, language, index, "corruption-order").shuffle(order)
    results = [(canonical(order), 0)]
    for dose in DOSES[1:]:
        excluded = set(map(tuple, order[:dose]))
        vertices = sorted(vertex for pair in order[:dose] for vertex in pair)
        stream = seeded(NAMESPACE, language, index, "corruption", dose)
        for attempt in range(1, 257):
            shuffled = vertices.copy()
            stream.shuffle(shuffled)
            changes = canonical(zip(shuffled[::2], shuffled[1::2]))
            if excluded.isdisjoint(map(tuple, changes)):
                results.append((canonical(changes + order[dose:]), attempt))
                break
        else:
            return None
    return results


def generate():
    from design350 import PACKETS, PROPOSALS, Rune, english_runes, euler_twin, finnish_runes
    from design350 import interval, proposal, seeded, sha, store, ticket

    class MiddleThird(Rune):
        def support(self, length, forbidden_first, forbidden_deltas, used):
            hi = len(self.source) - length + 1
            allowed = interval(0, hi) & ~self.ranks[forbidden_first]
            for start, end in used:
                allowed &= ~interval(max(0, start - length + 1), min(hi, end))
            for offset in range(length - 1):
                allowed &= ~(self.deltas[forbidden_deltas[offset % PERIOD]] >> offset)
                if not allowed:
                    break
            return allowed

    begin = perf_counter()
    cases, packets = [], []
    for language, loader in (("EN", english_runes), ("FI", finnish_runes)):
        region = [MiddleThird(rune[len(rune) // 3:2 * len(rune) // 3]) for rune in loader()]
        process = defaultdict(list)
        for index in range(PACKETS):
            attempts = []
            case = {"language": language, "index": index, "attempts": attempts}
            cases.append(case)
            for attempt in range(1, PROPOSALS + 1):
                outcome, plant = proposal(NAMESPACE, language, index, attempt, region, process)
                attempts.append(outcome)
                if plant is not None:
                    break
            if plant is None:
                case["status"] = "proposal_cap"
                continue

            for rune, start, end, _, _ in plant["windows"]:
                process[rune].append((start, end))
            panels = plant.pop("panels")
            case.update(plant)
            corrupted = corrupt(case["pairing"], language, index)
            if corrupted is None:
                case["status"] = "corruption_cap"
                continue
            try:
                twin = euler_twin(panels, NAMESPACE, language, index)
            except RuntimeError as error:
                case["status"] = "euler_cap"
                case["euler_error"] = str(error)
                continue
            if twin == panels:
                case["status"] = "euler_identity"
                continue
            case["status"] = "complete"
            matchings = [groups for groups, _ in corrupted]
            case["corruption_attempts"] = [attempt for _, attempt in corrupted]
            case["tickets"] = {arm: ticket(NAMESPACE, language, index, arm) for arm in ("plant", "euler")}
            for arm, body_set in (("plant", panels), ("euler", twin)):
                packets.append({"id": case["tickets"][arm], "panels": body_set, "matchings": matchings})

    seeded(NAMESPACE, "tickets").shuffle(packets)
    store(BULK / "dose_packets.json", packets)
    store(BULK / "dose_answers.json", {"namespace": NAMESPACE, "cases": cases})
    store(BULK / "dose_generation.json", {
        "public_sha256": sha(BULK / "dose_packets.json"),
        "answer_sha256": sha(BULK / "dose_answers.json"),
        "generation_seconds": perf_counter() - begin,
    })
    print(f"Wrote {len(packets)} dose tickets in {perf_counter() - begin:.3f}s")


def count_panel(panels, body):
    counts = [[0] * LABELS for _ in range(PERIOD)]
    for phase, glyph in cells(panels, [body]):
        counts[phase][glyph] += 1
    return counts


def combine(banks):
    return [[sum(bank[phase][glyph] for bank in banks) for glyph in range(LABELS)]
            for phase in range(PERIOD)]


class Fold:
    def __init__(self, train, test):
        self.train = train
        self.totals = list(map(sum, train))
        self.test = [[(glyph, uses) for glyph, uses in enumerate(column) if uses]
                     for column in test]
        self.cache = {}

    def predict(self, phase, partner, weight, prior):
        if weight == 0:
            partner = phase
        key = (phase, partner, weight, prior)
        if key not in self.cache:
            base, extra = self.train[phase], self.train[partner]
            denominator = 8 * self.totals[phase] + weight * self.totals[partner] + LABELS * prior
            self.cache[key] = fsum(uses * log((8 * base[glyph] + weight * extra[glyph] + prior) / denominator)
                                   for glyph, uses in self.test[phase])
        return self.cache[key]

    def evaluate(self, matching, weight, prior):
        return fsum(self.predict(phase, partner, weight, prior)
                    for phase, partner in enumerate(matching))


def partners(pairs):
    assert sorted(vertex for pair in pairs for vertex in pair) == list(range(PERIOD))
    result = list(range(PERIOD))
    for a, b in pairs:
        result[a], result[b] = b, a
    return result


def score_ticket(packet):
    banks = [count_panel(packet["panels"], body) for body in range(9)]
    folds = [Fold(combine([banks[i] for i in range(6) if i != validation]), banks[validation])
             for validation in range(6)]
    held = Fold(combine(banks[:6]), combine(banks[6:]))
    separate = list(range(PERIOD))
    assert len(packet["matchings"]) == len(DOSES)
    dose_rows = []
    separate_choice = None
    for groups in packet["matchings"]:
        matching = partners(groups)
        scores = [fsum(fold.evaluate(matching, weight, prior) for fold in folds)
                  for weight, prior in MENU]
        best = max(range(len(MENU)), key=scores.__getitem__)
        if separate_choice is None:
            separate_choice = max(range(len(PRIORS)), key=scores.__getitem__)
        dose_rows.append({"cv": scores, "chosen": MENU[best],
                          "fixed": held.evaluate(matching, 8, 8),
                          "tuned": held.evaluate(matching, *MENU[best])})
    return {"id": packet["id"], "doses": dose_rows,
            "separate_fixed": held.evaluate(separate, 0, 8),
            "separate_tuned": held.evaluate(separate, *MENU[separate_choice]),
            "separate_choice": MENU[separate_choice]}


def score():
    begin = perf_counter()
    public = (BULK / "dose_packets.json").read_bytes()
    rows = [score_ticket(packet) for packet in json.loads(public)]
    payload = (json.dumps(rows, separators=(",", ":"), allow_nan=False) + "\n").encode()
    with (RESULTS / "dose_scores.json").open("xb") as handle:
        handle.write(payload)
    seal = {"packets_sha256": sha256(public).hexdigest(), "scores_sha256": sha256(payload).hexdigest(),
            "scorer_sha256": sha256(Path(__file__).read_bytes()).hexdigest(), "tickets": len(rows),
            "scoring_seconds": perf_counter() - begin}
    with (RESULTS / "dose_seal.json").open("x", encoding="utf-8") as handle:
        json.dump(seal, handle, indent=2)
        handle.write("\n")
    print(f"Sealed {len(rows)} dose score rows in {seal['scoring_seconds']:.3f}s")


if __name__ == "__main__":
    {"generate": generate, "score": score}[sys.argv[1]]()
