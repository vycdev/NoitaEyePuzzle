"""Extend the W099 copy plants to complete synthetic no-double bodies."""

import itertools
import json
import random
import time
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction

from model import HEADING, RESULTS, W012, tagged, verse_menu, write_receipt
from audit import RESIDUE, direct_types
from registration import strict_sources

LENGTHS = (64, 96, 128)
SCALE = 3 ** 63
IID_WEIGHTS = tuple(2 ** k * 3 ** (63 - k) for k in range(64))
AUDIT_SEEDS = {"EN": 996601, "FI": 996602}


def double(a, b, c, d):
    return c == d and (RESIDUE[a] + RESIDUE[b] + RESIDUE[c]) % 3 == 0


def intrinsic(text):
    return tuple(i + 2 for i, block in enumerate(zip(text, text[1:], text[2:], text[3:]))
                 if double(*block))


def reset_doubles(text):
    return tuple(i for i, block in enumerate(zip("AA" + text, "A" + text, text, text[1:]))
                 if double(*block))


def near_join(left, right):
    return tuple(i for i, block in enumerate(
        zip(left + right, (left + right)[1:], (left + right)[2:], (left + right)[3:])
    ) if double(*block))


def repeat_letters(text):
    return sum(a == b for a, b in zip(text, text[1:]))


@dataclass(frozen=True)
class Carrier:
    text: str
    prefix_tail: str
    suffix_head: str
    final_two: str
    suffix: str
    repeat_edges: int
    internal_clean: bool


def carrier(text):
    left, right = text[:16], text[16:]
    return Carrier(
        text, left[-3:], right[:3], left[-2:], right,
        repeat_letters(left) + repeat_letters(right),
        not reset_doubles(left) and not intrinsic(right),
    )


def legal_body(source, context):
    return (context.internal_clean and not intrinsic(source)
            and not near_join(context.prefix_tail, source[:3])
            and not near_join(source[-3:], context.suffix_head))


def distribution(entries):
    left = Counter()
    right = Counter()
    joint = Counter()
    mass = 0
    for (ending, suffix), count in entries.items():
        mass += count
        left[ending] += count
        right[suffix] += count
        joint[ending, suffix] += count
    return (mass * mass - sum(n * n for n in left.values()) - sum(n * n for n in right.values())
            + sum(n * n for n in joint.values()))


def count_support(source, contexts):
    copy_repeats = repeat_letters(source)
    obstacles = intrinsic(source)
    states = {}
    good = Counter()
    iid = Counter()
    for (prefix, suffix), context, multiplicity in contexts:
        repeated = (copy_repeats + context.repeat_edges
                    + (context.prefix_tail[-1] == source[0])
                    + (source[-1] == context.suffix_head[0]))
        iid[prefix, suffix] += IID_WEIGHTS[repeated] * multiplicity
        if obstacles or not context.internal_clean:
            continue
        signature = context.prefix_tail, context.suffix_head
        compatible = states.get(signature)
        if compatible is None:
            compatible = not near_join(signature[0], source[:3]) and not near_join(
                source[-3:], signature[1],
            )
            states[signature] = compatible
        if compatible:
            good[prefix, suffix] += multiplicity
    return {
        "intrinsic_doubles_at_source_positions": obstacles,
        "clean_single_carriers": sum(good.values()),
        "clean_pairs": distribution(good),
        "iid_pair_weight": distribution(iid),
    }


def iid_proper_paths(text):
    """Direct coloring recurrence with arbitrary reset tag on the first letter."""
    weights = (1, 1, 1)
    for before, current in zip(text, text[1:]):
        factor = sum(weights)
        if before == current:
            weights = tuple(factor - w for w in weights)
        else:
            weights = (factor,) * 3
    return sum(weights)


def audit_one(source, contexts):
    realized = []
    for context in contexts:
        body = context.text[:16] + source + context.text[16:]
        types = direct_types(body)
        good = all(a != b for a, b in zip(types, types[1:]))
        assert good == legal_body(source, context)
        assert reset_doubles(body) == tuple(
            i for i, (a, b) in enumerate(zip(types, types[1:])) if a == b
        )
        weights = iid_proper_paths(body)
        assert weights == 3 * IID_WEIGHTS[repeat_letters(body)]
        realized.append((context, good, weights // 3))

    sample = realized[:32]
    allowed = correct = weighted = 0
    for (a, a_good, a_weight), (b, b_good, b_weight) in itertools.product(sample, repeat=2):
        if a.final_two == b.final_two or a.suffix == b.suffix:
            continue
        allowed += 1
        correct += a_good and b_good
        weighted += a_weight * b_weight
    simple = Counter((c.final_two, c.suffix) for c, _, _ in sample)
    # Prefix interiors matter even when the final two letters and suffix agree.
    # Keep one entry per physical placement in this small audit.
    data = [((c.final_two, c.suffix), c, 1) for c, _, _ in sample]
    replay = count_support(source, data)
    assert distribution(simple) == allowed
    assert replay["clean_pairs"] == correct and replay["iid_pair_weight"] == weighted
    return allowed


def carriers_by_placement(placements):
    masses = Counter(row.text for row in placements if row.rune <= 25)
    contexts = []
    for text, count in masses.items():
        parsed = carrier(text)
        contexts.append(((parsed.final_two, parsed.suffix), parsed, count))
    return contexts


def natural_runes(language, path, inputs):
    content, _ = W012.book_body(W012.read_input(path, inputs))
    lines = content.splitlines()
    starts = [i for i, line in enumerate(lines) if HEADING[language].fullmatch(line.rstrip())]
    assert len(starts) == 50
    limit = lines.index("EPILOGUE") if language == "EN" else len(lines)
    source_by_rune = {}
    for rune, (first, last) in enumerate(zip(starts, starts[1:] + [limit]), 1):
        verse = [W012.WORDS.findall(line) for line in lines[first + 1:last]]
        verses = [words for words in verse if words]
        if language == "EN":
            verses = verses[1:]
        source_by_rune[rune] = "".join(word for verse_words in verses for word in verse_words)
    return source_by_rune


def natural_contexts(rows, runes, strict_set):
    output = {}
    for length in LENGTHS:
        flank = (length - 32) // 2
        populations = {key: Counter() for key in ("all", "strict")}
        iid_counts = {key: Counter() for key in populations}
        exported = {}
        for row in rows:
            all_text = runes[row.rune]
            start = row.offset - flank
            if start < 0 or start + length > len(all_text):
                continue
            packet = all_text[start:start + length]
            assert packet[flank:flank + 32] == row.text
            typed = direct_types(packet)
            glyph_doubles = tuple(i for i, (a, b) in enumerate(zip(typed, typed[1:])) if a == b)
            assert glyph_doubles == reset_doubles(packet)
            assert typed[flank + 2:flank + 30] == tagged(row.text)[2:30]
            groups = ("all", "strict") if row in strict_set else ("all",)
            for group in groups:
                counters = populations[group]
                counters["placements"] += 1
                counters["clean_bodies"] += not glyph_doubles
                iid_counts[group][repeat_letters(packet)] += 1
        for group, counters in populations.items():
            ideal = sum(Fraction(count * 2 ** k, 3 ** k) for k, count in iid_counts[group].items())
            exported[group] = {
                **counters, "adjacent_letter_equalities": iid_counts[group],
                "expected_iid_clean": float(ideal), "iid_expected_exact": str(ideal),
            }
        output[length] = exported
    return output


def edition(language, original, inputs):
    path = W012.CORPORA[language]
    placements, _ = verse_menu(language, path, inputs)
    runes = natural_runes(language, path, inputs)
    assert all(runes[row.rune][row.offset:row.offset + 32] == row.text for row in placements)
    later = [row for row in placements if row.rune >= 26 and row.word == 0]
    strict = strict_sources(later)
    assert len(strict) == (155 if language == "EN" else 31)
    contexts = carriers_by_placement(placements)
    early = [carrier(row.text) for row in placements if row.rune <= 25]
    frequency = Counter()
    for key, _, count in contexts:
        frequency[key] += count
    all_pairs = distribution(frequency)
    assert all_pairs > 0
    seed = AUDIT_SEEDS[language]
    sampled = random.Random(seed).sample(early, 256)
    primary = [case["source"]["text"] for case in original["cases"]]
    strict_texts = [row.text for row in strict]
    by_cohort = {"primary": primary, "strict": strict_texts}
    checks = Counter()
    for texts in by_cohort.values():
        for i in (0, len(texts) // 2, len(texts) - 1):
            checks["body_replays"] += len(sampled)
            checks["direct_carrier_pairs"] += audit_one(texts[i], sampled)
    inherited = []
    cache = {}
    for case in original["cases"]:
        text = case["source"]["text"]
        realized = [legal_body(text, carrier(row["text"])) for row in case["carriers"]]
        for row, good in zip(case["carriers"], realized):
            copy = row["text"][:16] + text + row["text"][16:]
            types = direct_types(copy)
            assert good == all(a != b for a, b in zip(types, types[1:]))
        inherited.append({"source": text, "bodies_clean": realized, "pair_clean": all(realized)})
    scores = {}
    for cohort, texts in by_cohort.items():
        results = []
        for text in texts:
            if text not in cache:
                cache[text] = count_support(text, contexts)
                types = direct_types(text)
                clean_oracle = tuple(
                    i for i in range(2, 31) if types[i] == types[i + 1]
                )
                assert clean_oracle == cache[text]["intrinsic_doubles_at_source_positions"]
            results.append({"source": text, **cache[text]})
        mean = Fraction(sum(row["clean_pairs"] for row in results), all_pairs * len(results))
        mean_iid = Fraction(sum(row["iid_pair_weight"] for row in results),
                            all_pairs * SCALE * SCALE * len(results))
        scores[cohort] = {
            "placements": len(results),
            "intrinsic_blockers": sum(bool(row["intrinsic_doubles_at_source_positions"])
                                      for row in results),
            "no_compatible_carrier_pair": sum(row["clean_pairs"] == 0 for row in results),
            "mean_det_pair_clean": float(mean), "mean_det_pair_exact": str(mean),
            "mean_iid_pair_clean": float(mean_iid), "mean_iid_pair_exact": str(mean_iid),
            "at_least_half": 2 * mean >= 1, "cases": results,
        }
    return {
        "carriers": len(early), "allowed_ordered_carrier_pairs": all_pairs,
        "carrier_audit_seed": seed, "checks": checks, "body_model": scores,
        "realized_primary_pairs": inherited,
        "natural_bodies": natural_contexts(later, runes, set(strict)),
    }


def main():
    utc = W012.utc()
    start = time.perf_counter()
    primary = json.loads((RESULTS / "primary.json").read_text(encoding="utf-8"))
    inputs = {}
    data = {language: edition(language, original, inputs)
            for language, original in primary["editions"].items()}
    assert inputs == primary["inputs"]
    write_receipt("body_support.json", {
        "start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
        "inputs": inputs, "editions": data,
    })
    for language, report in data.items():
        print(language, {key: part["mean_det_pair_clean"]
                         for key, part in report["body_model"].items()}, flush=True)


if __name__ == "__main__":
    main()
