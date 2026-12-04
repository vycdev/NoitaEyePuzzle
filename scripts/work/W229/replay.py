"""Independent W229 replay using literal counts and sparse cyclic base sums."""
import bisect
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
from itertools import accumulate, combinations
import json
import math
import re
from time import perf_counter
import unicodedata

import experiment as e


def parse_runes(language):
    text = (e.ROOT / e.BOOKS[language]).read_text(encoding="utf-8-sig")
    if language == "EN":
        verse = text.split("\nEPILOGUE\n")[0]
        chunks = re.split(r"\nRUNE [IVXLCDM]+\.\n", verse)[1:]
        chunks = [chunk.lstrip().split("\n", 1)[1] for chunk in chunks]
    else:
        verse = text.split("\n*** END OF THE PROJECT GUTENBERG")[0]
        chunks = re.split(r"\n +[^\W\d_]+ runo[ \t]*\n", verse)[1:]
    assert len(chunks) == 50
    letters = frozenset(e.LETTERS[:-1])
    runes = []
    for chunk in chunks:
        upper = unicodedata.normalize("NFC", chunk).upper()
        cleaned = "".join(c if c in letters else " " for c in upper)
        runes.append(tuple(e.RANKS[c] for c in " ".join(cleaned.split())))
    return runes


def draw_offsets(runes, language, stage_names):
    occupied = [bytearray(len(rune)) for rune in runes]
    cumulatives = {
        width: [0] + list(accumulate(len(rune) - width + 1 for rune in runes))
        for width in e.LENGTHS
    }
    output = {}
    for stage in stage_names:
        rng = e.stream(language, stage, "source")
        for index in range(24):
            offsets = []
            for width in e.LENGTHS:
                cumulative = cumulatives[width]
                for _ in range(4096):
                    draw = rng.randrange(cumulative[-1])
                    rune = bisect.bisect_right(cumulative, draw) - 1
                    start = draw - cumulative[rune]
                    window = slice(start, start + width)
                    if not any(occupied[rune][window]):
                        occupied[rune][window] = b"\1" * width
                        offsets.append([rune, start, width])
                        break
                else:
                    raise RuntimeError("Independent source draw capped")
            output[stage, index] = offsets
    return output


def joint_counts(runes, width):
    return Counter(gram for rune in runes for gram in zip(*(rune[step:] for step in range(width))))


def prefixes(joint):
    result = Counter()
    for gram, count in joint.items():
        result[gram[:-1]] += count
    return result


def quotient_counts(joint):
    result = Counter()
    for gram, count in joint.items():
        origin, *rest = gram
        shape = tuple((value - origin) % e.MOD for value in rest)
        result[shape] += count
    return result


def windows_of_four(body):
    return zip(body, body[1:], body[2:], body[3:])


class Replayer:
    def __init__(self, runes):
        self.absolute3, self.absolute4 = (joint_counts(runes, width) for width in (3, 4))
        self.prefix3 = prefixes(self.absolute3)
        self.prefix4 = prefixes(self.absolute4)
        self.relative3, self.relative4 = map(quotient_counts, (self.absolute3, self.absolute4))
        self.rel_prefix3 = prefixes(self.relative3)
        self.rel_prefix4 = prefixes(self.relative4)
        self.three_starts = defaultdict(list)
        self.four_starts = defaultdict(list)
        for a, b in self.prefix3:
            self.three_starts[(b - a) % e.MOD].append(a)
        for a, b, c in self.prefix4:
            self.four_starts[((b - a) % e.MOD, (c - a) % e.MOD)].append(a)
        self.default = -math.log(e.MOD)
        self.relative_terms = lru_cache(maxsize=200_000)(self.relative_terms)
        self.rotation_updates = lru_cache(maxsize=200_000)(self.rotation_updates)

    @staticmethod
    def conditional(joint, prefix, gram):
        return (joint.get(gram, 0) + 1) / (prefix.get(gram[:-1], 0) + e.MOD)

    def relative_terms(self, shape):
        x, y, z = shape
        short = ((y - x) % e.MOD, (z - x) % e.MOD)
        p3 = self.conditional(self.relative3, self.rel_prefix3, short)
        p4 = self.conditional(self.relative4, self.rel_prefix4, shape)
        return math.log(p3), math.log(p4), math.log(0.5 * (p3 + p4))

    def rotation_updates(self, shape):
        x, y, z = shape
        # A rotation with neither observed prefix contributes exactly 1 / 83
        # in every arm. Store corrections only for the remaining rotations.
        starts = set(self.four_starts.get((x, y), ()))
        starts.update((start - x) % e.MOD for start in self.three_starts.get((y - x) % e.MOD, ()))
        updates = []
        for start in starts:
            gram = (start, (start + x) % e.MOD, (start + y) % e.MOD, (start + z) % e.MOD)
            p3 = self.conditional(self.absolute3, self.prefix3, gram[1:])
            p4 = self.conditional(self.absolute4, self.prefix4, gram)
            updates.append((start, math.log(p3) - self.default, math.log(p4) - self.default,
                            math.log(0.5 * (p3 + p4)) - self.default))
        return updates

    def body(self, observed, chart, drift):
        # Reconstruct a representative using increments, independently of
        # subtracting t times drift from each chart entry.
        values = [0]
        for left, right in zip(observed, observed[1:]):
            values.append((values[-1] + chart[right] - chart[left] - drift) % e.MOD)
        rel3, rel4, rel_mix = [], [], []
        abs3, abs4, abs_mix = [0.0] * e.MOD, [0.0] * e.MOD, [0.0] * e.MOD
        for (start, x, y, z), multiplicity in Counter(windows_of_four(values)).items():
            shape = ((x - start) % e.MOD, (y - start) % e.MOD, (z - start) % e.MOD)
            low, high, mixed = self.relative_terms(shape)
            rel3.append(multiplicity * low)
            rel4.append(multiplicity * high)
            rel_mix.append(multiplicity * mixed)
            for origin, d3, d4, dm in self.rotation_updates(shape):
                shift = (origin - start) % e.MOD
                abs3[shift] += multiplicity * d3
                abs4[shift] += multiplicity * d4
                abs_mix[shift] += multiplicity * dm
        uniform = (len(values) - 3) * self.default
        margins = []
        for terms in (abs3, abs4, abs_mix):
            maximum = max(terms)
            margins.append(uniform + maximum + math.log(math.fsum(math.exp(val - maximum) for val in terms) / e.MOD))
        return math.fsum(rel3), math.fsum(rel4), math.fsum(rel_mix), *margins

    def literal_baselines(self, observed, chart, drift):
        """Uncompressed brute-force base table for checking the sparse replay."""
        values = [(chart[glyph] - t * drift) % e.MOD for t, glyph in enumerate(observed)]
        scores = []
        for base in range(e.MOD):
            plain = [(value + base) % e.MOD for value in values]
            terms = [[], [], []]
            for gram in windows_of_four(plain):
                probs = (
                    self.conditional(self.absolute3, self.prefix3, gram[1:]),
                    self.conditional(self.absolute4, self.prefix4, gram),
                )
                for item, probability in zip(terms, (*probs, sum(probs) * 0.5)):
                    item.append(math.log(probability))
            scores.append(tuple(map(math.fsum, terms)))
        return scores


def direct_encode(source, chart, drift, base):
    # State starts at the independent base and advances after emission.
    phase = base
    output = []
    for char in source:
        output.append(chart.index((phase + char) % e.MOD))
        phase = (phase + drift) % e.MOD
    return output


def verify_menu(packet, answer, parent=None):
    original = packet if parent is None else parent
    chart = answer["chart"]
    first = set(glyph for body in original["bodies"][:3] for glyph in body[:8])
    eligible = set(combinations(sorted(set(range(e.MOD)) - first), 2))
    assert answer["eligible"] == len(eligible)
    assert len({tuple(row) for row in packet["charts"]}) == 64
    for candidate, tag, pair in zip(packet["charts"], answer["types"], answer["swaps"]):
        assert candidate[0] == 0 and sorted(candidate) == list(range(e.MOD))
        if tag == "true":
            assert candidate == chart
        elif tag == "swap":
            i, j = pair
            assert (i, j) in eligible
            # Restore the translation using a known fixed gauge coordinate.
            gauge = next(value for value in range(e.MOD) if value not in pair)
            shift = chart[gauge] - candidate[gauge]
            for label, value in enumerate(candidate):
                source = j if label == i else i if label == j else label
                assert (value + shift) % e.MOD == chart[source]
        elif tag == "random":
            # A transposition agrees with the truth up to one translation at
            # exactly 81 coordinates. Count every possible translation at once.
            agreement = Counter((a - b) % e.MOD for a, b in zip(candidate, chart))
            assert max(agreement.values()) < 81
        else:
            raise AssertionError(tag)
    assert Counter(answer["types"]) == {"true": 1, "random": 31, "swap": 32}


def verify_source(runes, answer, packet, expected_offsets):
    assert answer["offsets"] == expected_offsets
    changes = []
    for body, (rune, start, width), original, drawn, base in zip(
        packet["bodies"], expected_offsets, answer["original"], answer["source"], answer["bases"]
    ):
        assert tuple(original) == runes[rune][start:start + width]
        assert len(body) == len(original) == len(drawn) == width
        assert direct_encode(drawn, answer["chart"], answer["drift"], base) == body
        if answer["kind"] == "null":
            assert original[0] == drawn[0] and original[-1] == drawn[-1]
            assert joint_counts([original], 2) == joint_counts([drawn], 2)
        else:
            assert drawn == original
        changes.append(sum(a != b for a, b in zip(original, drawn)))
    assert bool(sum(changes)) == (answer["kind"] == "null")
    return changes


def independent_rank(scores, truth, cutoff):
    best = max(scores)
    close = [index for index, value in enumerate(scores) if best - value <= e.TOLERANCE]
    runner = sorted(scores)[-2]
    tied_count = len(close)
    called = tied_count == 1 and best - runner + e.TOLERANCE >= cutoff
    exact = close == [truth]
    true_rank = 1 + sum(value > scores[truth] + e.TOLERANCE for value in scores)
    return called, exact, tied_count, true_rank, best - runner


def replay():
    start = perf_counter()
    primary = e.load(e.RESULTS / "primary.json")
    stages = ("development", "qualification")
    languages = {}
    dev_gaps = defaultdict(list)
    for language in e.BOOKS:
        runes = parse_runes(language)
        training = e.training_path(language).read_text().splitlines()
        assert len(training) == 26 and training[0] == "25"
        for row, rune in zip(training[1:], runes[:25]):
            assert list(map(int, row.split())) == [len(rune), *rune]
        replayer = Replayer(runes[:25])
        offsets = draw_offsets(runes[25:], language, stages)
        max_score_error = 0.0
        max_literal_error = 0.0
        evaluated = body_count = scalar_count = direct_rows = distinct_winners = 0
        null_changes = []
        for stage in stages:
            public, sealed, _ = e.checked_scores(stage)
            answers = e.load(e.BULK / f"{stage}_answers.json")
            release = e.load(e.RESULTS / f"{stage}_release.json")
            assert hashlib.sha256(e.json_bytes(answers)).hexdigest() == release["answers_sha256"]
            for name, packet in public.items():
                answer = answers[name]
                if answer["language"] != language:
                    continue
                parent = None
                if answer["kind"] == "rebased":
                    parent = public[e.opaque_id(language, stage, answer["index"], "natural")]
                    assert parent["charts"] == packet["charts"]
                verify_menu(packet, answer, parent)
                changes = verify_source(runes[25:], answer, packet, offsets[stage, answer["index"]])
                body_count += len(packet["bodies"])
                if answer["kind"] == "null":
                    null_changes.append(sum(changes))
                body_set = [packet["bodies"][index] for index in e.TEST]
                scores = []
                index = packet["charts"].index(answer["chart"])
                truth = 3 * index + e.DRIFTS.index(answer["drift"])
                for chart_index, candidate in enumerate(packet["charts"]):
                    for step in e.DRIFTS:
                        replayed_bodies = [replayer.body(body, candidate, step) for body in body_set]
                        combined = tuple(map(math.fsum, zip(*replayed_bodies)))
                        scores.append(combined)
                        evaluated += 1
                        if answer["index"] in (0, 12, 23) and chart_index in (0, index):
                            for body, replayed in zip(body_set, replayed_bodies):
                                baselines = replayer.literal_baselines(body, candidate, step)
                                for arm, base_scores in enumerate(zip(*baselines)):
                                    peak = max(base_scores)
                                    marginal = peak + math.log(math.fsum(math.exp(s - peak) for s in base_scores) / e.MOD)
                                    max_literal_error = max(max_literal_error, abs(marginal - replayed[3 + arm]))
                                    direct_rows += 1
                for candidate_reference, candidate_original in zip(scores, sealed[name]["scores"]):
                    for a, b in zip(candidate_reference, candidate_original):
                        max_score_error = max(max_score_error, abs(a - b))
                        scalar_count += 1
                for arm, values in enumerate(zip(*scores)):
                    label = e.ARMS[arm]
                    cutoff = primary["cutoff"][label]
                    called, exact, ties, rank, gap = independent_rank(values, truth, cutoff)
                    certified = primary["stages"][stage]["cases"][name]["arms"][label]
                    assert called == certified["called"] and exact == certified["exact"]
                    assert ties == certified["tied"] and rank == certified["true_rank"]
                    assert abs(gap - certified["gap"]) <= e.TOLERANCE
                    if ties == 1:
                        assert values.index(max(values)) == certified["best"]
                        distinct_winners += 1
                    if stage == "development":
                        dev_gaps[label].append(gap)
        assert max_score_error <= e.TOLERANCE and max_literal_error <= e.TOLERANCE
        languages[language] = dict(ciphertexts=body_count, hypotheses=evaluated, scores=scalar_count,
                                   distinct_winners=distinct_winners, literal_marginal_cells=direct_rows,
                                   max_absolute_score_error=max_score_error, max_literal_error=max_literal_error,
                                   randomized_source_changes=[min(null_changes), max(null_changes)],
                                   training_counts={str(n): sum(joint.values()) for n, joint in
                                                    ((3, replayer.absolute3), (4, replayer.absolute4))},
                                   relative_support=[len(replayer.relative3), len(replayer.relative4)])
    cutoff_error = max(abs(sorted(gaps)[45] - primary["cutoff"][label]) for label, gaps in dev_gaps.items())
    assert cutoff_error <= e.TOLERANCE
    e.save(e.RESULTS / "replay.json", dict(utc=e.utc(), time_seconds=perf_counter() - start, languages=languages,
                                          max_cutoff_error=cutoff_error, script_sha256=e.digest(e.CODE / "replay.py")))
    print(json.dumps(languages, indent=2))


if __name__ == "__main__":
    replay()
