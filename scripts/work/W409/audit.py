"""Independent W409 source, witness and exact-score replay after sealing."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
import hashlib
from itertools import accumulate, groupby, product
import json
from pathlib import Path
import random
from statistics import median
from time import perf_counter
import unicodedata


ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W409"
OUT = ROOT / "results/work/W409"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
DOSES = (25, 50)
ARMS = ("edge", "interior", "shuffled")
BOOKS = {"EN": "kalevala_english_pg5186.txt", "FI": "kalevala_finnish_pg7000.txt"}


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seeded(*fields):
    return random.Random(":".join(str(item) for item in (20261203409,) + fields))


def roman_value(line):
    values = {"I": 1, "V": 5, "X": 10, "L": 50}
    digits = [values[char] for char in line]
    return sum(-value if i + 1 < len(digits) and digits[i + 1] > value else value
               for i, value in enumerate(digits))


def source(edition):
    path = ROOT / "data/reference_texts" / BOOKS[edition]
    pin, = (entry for entry in read(path.parent / "kalevala_manifest.json")
            if ROOT / entry["path"] == path)
    blob = path.read_bytes()
    assert (len(blob), hashlib.sha256(blob).hexdigest()) == (pin["size_bytes"], pin["sha256"])
    skip = False
    words = {}
    for line in blob.decode("utf-8-sig").splitlines():
        if line == "EPILOGUE" or line.startswith("*** END OF THE PROJECT GUTENBERG"):
            break
        fields = line.split()
        if edition == "EN":
            header = (line.startswith("RUNE ") and len(fields) == 2 and fields[-1].endswith(".")
                      and set(fields[-1][:-1]) <= set("IVXL"))
        else:
            header = (line.startswith(" ") and len(fields) == 2 and fields[-1] == "runo"
                      and fields[0].isalpha())
        if header:
            number = len(words) + 1
            if edition == "EN":
                assert roman_value(fields[-1][:-1]) == number
            words[number] = []
            skip = edition == "EN"
        elif skip:
            skip = False
        elif words:
            normalized = unicodedata.normalize("NFC", line).upper()
            words[number].extend("".join(block) for is_word, block in groupby(normalized, str.isalpha) if is_word)
    assert list(words) == list(range(1, 51)) and all(words.values())
    return words, pin["sha256"]


def ranked_units(words):
    counts = defaultdict(int)
    for runo in range(1, 17):
        for word in words[runo]:
            if len(word) >= 5:
                counts[0, word[:2]] += 1
                counts[1, word[-2:]] += 1
    order = sorted(counts, key=lambda pair: (-counts[pair], pair[1]))
    return [[[span, counts[role, span]] for side, span in order if side == role][:8] for role in range(2)]


def roots(words, draw, required, reserved=(), runos=range(17, 51), minimum=272):
    candidates = []
    occupancy = defaultdict(list)
    for runo, lo, hi in reserved:
        occupancy[runo].append((lo, hi))
    for runo in runos:
        end = 0
        letters = 0
        for start, word in enumerate(words[runo]):
            while letters < minimum and end < len(words[runo]):
                letters += len(words[runo][end])
                end += 1
            if letters < minimum:
                break
            candidates.append([runo, start, end])
            letters -= len(word)
    draw.shuffle(candidates)
    accepted = []
    for runo, start, end in candidates:
        if all(end <= lo or start >= hi for lo, hi in occupancy[runo]):
            accepted.append([runo, start, end])
            occupancy[runo].append((start, end))
            if len(accepted) == required:
                break
    assert len(accepted) == required
    return accepted


def independent_sites(words, expansions):
    result = []
    for i, word in enumerate(words):
        if len(word) < 5:
            continue
        for tag, pair in expansions.items():
            start = 0 if tag[0] == "P" else len(word) - 2
            if word.startswith(pair, start):
                result.append([i, start, tag])
    return result


def word_slices(body, pseudo=False):
    tape, cuts = body
    assert cuts and cuts[-1] == len(tape)
    assert all(0 <= x < y for x, y in zip([0] + cuts, cuts))
    starts = list(range(0, len(tape), 5)) if pseudo else [0] + cuts[:-1]
    ends = starts[1:] + [len(tape)] if pseudo else cuts
    return [tape[start:end] for start, end in zip(starts, ends)]


def inverse_body(body, inverse, raw, edits, permutation=None, fixed_expansion=None):
    expected_lengths = [len(word) for word in raw]
    annotations = defaultdict(list)
    for index, start, tag in edits:
        annotations[index].append((start, tag))
        expected_lengths[index] -= 1
    assert list(accumulate(expected_lengths)) == body[1]
    for index, encoded in enumerate(word_slices(body)):
        tags = [inverse[label] for label in encoded]
        if permutation is not None:
            order = permutation[index]
            assert sorted(order) == list(range(len(tags)))
            tags = [label for _, label in sorted(zip(order, tags))]
        expected = raw[index]
        for loss, (start, tag) in reversed(list(enumerate(sorted(annotations[index])))):
            compressed = start - loss
            assert tags[compressed] == tag
            pair = expected[start:start + 2]
            if fixed_expansion is not None:
                assert fixed_expansion[tag] == pair
            tags[compressed:compressed + 1] = pair
        assert all(len(char) == 1 for char in tags)
        assert "".join(tags) == expected


def alternate_ranks(observed, first):
    facts = {}
    for word in observed:
        if len(word) >= 3:
            for i, symbol in enumerate(word):
                facts.setdefault(symbol, []).append((i, len(word)))
    compatible = [(symbol, -product_of(length for _, length in cells)) for symbol, cells in facts.items()
                  if all(i == (0 if first else length - 1) for i, length in cells)]
    return [symbol for symbol, _ in sorted(compatible, key=lambda pair: pair[1])[:8]]


def product_of(values):
    result = 1
    for value in values:
        result *= value
    return result


def lower_recursion(probabilities, target):
    @lru_cache(maxsize=None)
    def run(index, need):
        if need == 0:
            return Fraction(1)
        if len(probabilities) - index < need:
            return Fraction(0)
        p = probabilities[index]
        return p * run(index + 1, need - 1) + (1 - p) * run(index + 1, need)
    return run(0, target)


def check_tail_oracle():
    comparisons = 0
    fibers = [(0,), (0, 0), (0, 1, 0), (1, 1, 0), (1, 1, 1, 1)]
    for count in range(1, 5):
        for words in product(fibers, repeat=count):
            census = Counter(map(sum, product(*words)))
            p = [Fraction(sum(word), len(word)) for word in words]
            den = sum(census.values())
            for minimum in range(count + 2):
                expected = Fraction(sum(n for k, n in census.items() if k >= minimum), den)
                assert lower_recursion(p, minimum) == expected
                comparisons += 1
    return comparisons


def actual_score(words, selected, is_prefix):
    pos = 0 if is_prefix else -1
    words = [word for word in words if len(word) > 2]
    hits = Counter(str(word[pos]) for word in words if word[pos] in selected)
    observed = sum(hits.values())
    probabilities, total = [], 0
    for word in words:
        n = len([label for label in word if label in selected])
        if n:
            probabilities.append(Fraction(n, len(word)))
        total += n
    tail = lower_recursion(probabilities, observed)
    return {"rank": selected, "hits": dict(hits), "total": total,
            "tail": [tail.numerator, tail.denominator],
            "call": observed >= 2 and Fraction(observed, max(1, total)) >= Fraction(4, 5)
            and tail <= Fraction(1, 40)}


def independent_scores(bodies):
    training = [word for body in bodies[:6] for word in word_slices(body)]
    testing = [word for body in bodies[6:] for word in word_slices(body)]
    fake_train = [word for body in bodies[:6] for word in word_slices(body, True)]
    fake_test = [word for body in bodies[6:] for word in word_slices(body, True)]
    freq = Counter(label for word in training for label in word)
    rare = sorted(freq, key=freq.get)[:8]
    return {"edges": [actual_score(testing, alternate_ranks(training, first), first) for first in (True, False)],
            "no_cut": [actual_score(fake_test, alternate_ranks(fake_train, first), first) for first in (True, False)],
            "frequency": [actual_score(testing, rare, first) for first in (True, False)],
            "frequency_counts": {str(label): count for label, count in freq.items()}}


def ascertain_invariance(bodies, score, evaluate, rename):
    renamed = [([rename(label) for label in tape], cuts) for tape, cuts in bodies]
    alternate = evaluate(renamed)
    for mode in ("edges", "no_cut", "frequency"):
        for a, b in zip(score[mode], alternate[mode]):
            assert a["call"] == b["call"] and a["total"] == b["total"] and a["tail"] == b["tail"]
            assert [rename(label) for label in a["rank"]] == b["rank"]
            assert {rename(int(label)): n for label, n in a["hits"].items()} == b["hits"]
    assert {rename(int(label)): n for label, n in score["frequency_counts"].items()} == alternate["frequency_counts"]


def replay_sources(answers, lookup, views, *, stage="primary", body_lengths=LENGTHS,
                   doses=DOSES, reserves=None, natural=False, minimum=272,
                   corpus_loader=source, inventory_loader=None, root_stage=None):
    metrics = defaultdict(Counter)
    for edition, record in answers.items():
        words, pin = corpus_loader(edition)
        assert record["sha256"] == pin
        inventory = ranked_units(words) if inventory_loader is None else inventory_loader(edition)
        assert record["inventory"] == inventory
        expansions = {f"{letter}{i}": pair for letter, units in zip("PS", inventory)
                      for i, (pair, _) in enumerate(units)}
        expected_roots = roots(words, seeded(root_stage or stage, "roots", edition),
                               len(body_lengths) * len(record["packets"]),
                               () if reserves is None else reserves[edition],
                               runos=range(17, len(words) + 1), minimum=minimum)
        assert [root for truth in record["packets"] for root in truth["roots"]] == expected_roots
        alphabet = sorted({char for rune in words.values() for word in rune for char in word})
        alphabet += list(expansions)
        for pack, truth in enumerate(record["packets"]):
            mapping = truth["naming"]
            assert list(mapping) == alphabet
            assert list(mapping.values()) == seeded(stage, "naming", edition, pack).sample(range(83), len(alphabet))
            inverse = {label: tag for tag, label in mapping.items()}
            assert len(inverse) == len(mapping)
            for body, (runo, lo, hi) in enumerate(truth["roots"]):
                envelope = words[runo][lo:hi]
                eligible = independent_sites(envelope, expansions)
                seeded(stage, "sites", edition, pack, body).shuffle(eligible)
                for dose in doses:
                    widths = list(accumulate(map(len, envelope)))
                    tally = Counter(site[0] for site in eligible)
                    desired = [(dose * count + 50) // 100 for count in accumulate(tally[i] for i in range(len(envelope)))]
                    nominal = body_lengths[body]
                    fits = [n for n, (width, cut) in enumerate(zip(widths, desired), 1) if width - cut <= nominal]
                    count = max(fits)
                    raw = envelope[:count]
                    answer = truth["doses"][str(dose)][body]
                    chosen = [site for site in eligible if site[0] < count]
                    selected = sorted(chosen[:desired[count - 1]])
                    assert (count, len(chosen), selected) == (answer["words"], answer["eligible"], answer["edge"])
                    alpha = seeded(stage, "interior", edition, pack, dose, body)
                    tags = [site[2] for site in selected]
                    alpha.shuffle(tags)
                    placements = alpha.sample([i for i, word in enumerate(raw) if len(word) >= 5], len(tags))
                    interior = sorted([i, alpha.randrange(1, len(raw[i]) - 2), tag] for i, tag in zip(placements, tags))
                    assert len({site[0] for site in interior}) == len(interior)
                    assert interior == answer["interior"]
                    arm_bodies = {arm: views[lookup[edition, pack, dose, arm]][body] for arm in ARMS}
                    assert Counter(site[2] for site in selected) == Counter(site[2] for site in interior)
                    assert all(len(pair[0]) == widths[count - 1] - len(selected) for pair in arm_bodies.values())
                    raw_lengths = list(map(len, raw))
                    for i, _, _ in selected:
                        raw_lengths[i] -= 1
                    beta = seeded(stage, "shuffle", edition, pack, dose, body)
                    orders = [list(range(length)) for length in raw_lengths]
                    for order in orders:
                        beta.shuffle(order)
                    assert orders == answer["shuffle"]
                    inverse_body(arm_bodies["edge"], inverse, raw, selected, fixed_expansion=expansions)
                    inverse_body(arm_bodies["interior"], inverse, raw, interior)
                    inverse_body(arm_bodies["shuffled"], inverse, raw, selected, orders, expansions)
                    if natural:
                        without_marks = views[lookup[edition, pack, dose, "natural"]][body]
                        count_without_marks = sum(width <= nominal for width in widths)
                        inverse_body(without_marks, inverse, envelope[:count_without_marks], [])
                    original, shuffled = arm_bodies["edge"], arm_bodies["shuffled"]
                    assert original[1] == shuffled[1]
                    assert [Counter(word) for word in word_slices(original)] == [Counter(word) for word in word_slices(shuffled)]
                    pseudo = set(mapping[tag] for tag in expansions)
                    histograms = [Counter(value for value in cell[0] if value in pseudo) for cell in arm_bodies.values()]
                    assert histograms[0] == histograms[1] == histograms[2]
                    counter = metrics[edition, dose]
                    counter.update({"eligible": len(chosen), "replaced": len(selected), "raw_letters": widths[count - 1],
                                    "tokens": len(original[0]), "words": len(raw), "nominal": nominal,
                                    "prefix_replaced": sum(site[2][0] == "P" for site in selected),
                                    "suffix_replaced": sum(site[2][0] == "S" for site in selected),
                                    "shuffled_changed_words": sum(a != b for a, b in zip(word_slices(original), word_slices(shuffled))),
                                    "interior_changed_cut_bodies": arm_bodies["interior"][1] != original[1]})
    return metrics


def fractional_frequency(freq, gold):
    total = min(16, len(freq))
    if not total:
        return Fraction(0), 0
    cut = sorted(freq.values())[total - 1]
    below = {label for label, count in freq.items() if count < cut}
    tie = {label for label, count in freq.items() if count == cut}
    hits = len(below & gold) + len(tie & gold) * Fraction(total - len(below), len(tie))
    return hits, total


def evaluate_row(score, mapping):
    gold = [{str(label) for key, label in mapping.items() if len(key) > 1 and key[0] == side} for side in "PS"]
    freq = score["frequency_counts"]
    fractional, size = fractional_frequency(freq, gold[0] | gold[1])
    exact_frequency, exact_size = fractional_frequency({key: freq[str(label)] for key, label in mapping.items()
                                                        if str(label) in freq},
                                                       {tag for tag in mapping if len(tag) > 1})
    assert (fractional, size) == (exact_frequency, exact_size)
    result = {"mode": {}, "truth": [], "frequency_inventory": [float(fractional), size]}
    for mode in ("edges", "no_cut", "frequency"):
        result["mode"][mode] = [cell["call"] for cell in score[mode]]
    for side, cell in enumerate(score["edges"]):
        rank = set(map(str, cell["rank"]))
        hit = sum(count for label, count in cell["hits"].items() if label in gold[side])
        result["truth"].append({"learned": len(gold[side] & rank), "ranked": len(rank),
                                "available": len(gold[side] & freq.keys()), "true_holdout_hits": hit,
                                "hits": sum(cell["hits"].values()), "total": cell["total"], "tail": float(Fraction(*cell["tail"]))})
    return result


def summarize(rows):
    parts = []
    for edition in BOOKS:
        for dose in DOSES:
            for arm in ARMS:
                group = [row for row in rows if (row["edition"], row["dose"], row["arm"]) == (edition, dose, arm)]
                stats = {"edition": edition, "dose": dose, "arm": arm}
                for mode in ("edges", "no_cut", "frequency"):
                    pos = [row["mode"][mode] for row in group]
                    stats[mode] = [sum(flags[side] for flags in pos) for side in range(2)] + [sum(all(flags) for flags in pos)]
                stats["truth_supported_joint"] = sum(all(row["mode"]["edges"]) and
                      all(side["true_holdout_hits"] for side in row["truth"]) for row in group)
                stats["train_role_census"] = [[sum(row["truth"][side][kind] for row in group)
                                                for kind in ("learned", "ranked", "available")]
                                              for side in range(2)]
                stats["frequency_fractional_hits_size"] = [sum(row["frequency_inventory"][i] for row in group) for i in range(2)]
                stats["median_heldout_tail"] = [median(row["truth"][side]["tail"] for row in group) for side in range(2)]
                if arm != "edge":
                    plant = {row["packet"]: all(row["mode"]["edges"]) for row in rows
                             if (row["edition"], row["dose"], row["arm"]) == (edition, dose, "edge")}
                    dyads = [(plant[row["packet"]], all(row["mode"]["edges"])) for row in group]
                    stats["plant_only_null_only_both_neither"] = [dyads.count(pair) for pair in [(True, False), (False, True), (True, True), (False, False)]]
                parts.append(stats)
    return parts


def primary():
    start = perf_counter()
    paths = {part: BULK / f"primary_{part}.json" for part in ("views", "answers", "scores", "seal")}
    seal = read(paths["seal"])
    assert all(seal[f"{part}_sha256"] == digest(paths[part]) for part in ("views", "scores"))
    assert digest(Path(__file__).with_name("score.py")) == seal["scorer_sha256"]
    views, scores = read(paths["views"]), read(paths["scores"])
    assert views.keys() == scores.keys()
    from score import evaluate
    for ticket, bodies in views.items():
        assert independent_scores(bodies) == scores[ticket], ticket
        ascertain_invariance(bodies, scores[ticket], evaluate, lambda label: (37 * label + 91) % 83)
    answers = read(paths["answers"])
    protocol = (ROOT / "notes/work/WORK_W409.md").read_text().split("## Test as fixed before running\n")[1].split("\n## ")[0]
    assert hashlib.sha256(protocol.encode()).hexdigest() == answers["protocol_sha256"]
    order = list(product(BOOKS, range(16), DOSES, ARMS))
    seeded("primary", "tickets").shuffle(order)
    assert list(answers["lookup"].values()) == list(map(list, order))
    lookup = {tuple(key): ticket for ticket, key in answers["lookup"].items()}
    sources = replay_sources(answers["editions"], lookup, views)
    rows = []
    for ticket, (edition, pack, dose, arm) in answers["lookup"].items():
        truth = answers["editions"][edition]["packets"][pack]
        row = evaluate_row(scores[ticket], truth["naming"])
        rows.append(dict(ticket=ticket, edition=edition, packet=pack, dose=dose, arm=arm, **row))
    for edition, pack, dose, _ in lookup:
        edge, shuffled = (scores[lookup[edition, pack, dose, arm]] for arm in ("edge", "shuffled"))
        assert edge["frequency_counts"] == shuffled["frequency_counts"]
    report = {"seal": seal, "answers_sha256": digest(paths["answers"]), "protocol_sha256": answers["protocol_sha256"],
              "audited_tickets": len(rows), "audited_bodies": len(rows) * 9,
              "audited_directional_scores": len(rows) * 2 * 3, "tiny_tail_comparisons": check_tail_oracle(),
              "source_counts": {f"{edition}-{dose}": counts for (edition, dose), counts in sources.items()},
              "sources": {edition: {key: rec[key] for key in ("sha256", "inventory")} for edition, rec in answers["editions"].items()},
              "summary": summarize(rows), "tickets": rows, "replay_seconds": perf_counter() - start}
    write(OUT / "primary.json", report)
    for row in report["summary"]:
        print(row["edition"], row["dose"], row["arm"], row["edges"], row["truth_supported_joint"], row["no_cut"], row["frequency"])
    print(f"independent replay passed in {report['replay_seconds']:.2f} seconds")


if __name__ == "__main__":
    primary()
