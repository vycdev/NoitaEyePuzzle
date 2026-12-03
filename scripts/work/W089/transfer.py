"""Transfer the exact-bigram stress test from Kalevala verse to public prose."""

import math
import random

from banks import make_bank
from decoys import (
    ALPHABET,
    GENERATED,
    LENGTHS,
    RESULTS,
    ROOT,
    TOLERANCE,
    LanguageModel,
    WindowDraws,
    file_hash,
    tokenize,
    write_json,
)
from transition_search import SCALE, TransitionGraph
from verify_main import PositionalModel, counts, load, parse, replay_window
from verify_optimized import BoundReplay


PROSE = {
    "EN": (43, GENERATED / "pg43.txt", "31df0a9af1bce24ccbb5ab3ccb659603353accde5b7e40f7c5b887fb88173d48"),
    "FI": (45046, ROOT / "data/raw/gutenberg_45046_finnish.txt", "b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2"),
}
EN_CHAPTERS = (
    "STORY OF THE DOOR",
    "SEARCH FOR MR. HYDE",
    "DR. JEKYLL WAS QUITE AT EASE",
    "THE CAREW MURDER CASE",
    "INCIDENT OF THE LETTER",
    "INCIDENT OF DR. LANYON",
    "INCIDENT AT THE WINDOW",
    "THE LAST NIGHT",
    "DR. LANYON’S NARRATIVE",
    "HENRY JEKYLL’S FULL STATEMENT OF THE CASE",
)


def source_sections(lang):
    number, path, expected_hash = PROSE[lang]
    assert file_hash(path) == expected_hash
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    stop, = (i for i, line in enumerate(lines) if line.startswith("*** END OF"))
    headings = EN_CHAPTERS if lang == "EN" else [f"{i}." for i in range(1, 51)]
    starts = [lines[:stop].index(heading) for heading in headings]
    assert starts == sorted(set(starts))
    sections = []
    for start, end in zip(starts, starts[1:] + [stop]):
        first = start + 1
        if lang == "FI":
            while not lines[first].strip():
                first += 1
            while lines[first].strip():
                first += 1
        sections.append(" ".join(tokenize("\n".join(lines[first:end]))))
    return number, path.stat().st_size, expected_hash, sections


class LettersModel(LanguageModel):
    def log(self, gram):
        return math.log((self.joint[gram] + 1) / (self.prefix[gram[:-1]] + len(ALPHABET)))


def reference_probability(model, gram, alphabet_size):
    return math.log(model.joint[gram] + 1) - math.log(model.prefix[gram[:-1]] + alphabet_size)


def reference_score(model, alphabet_size, body):
    return math.fsum(
        reference_probability(model, body[i:i + 3], alphabet_size)
        for i in range(len(body) - 2)
    )


def remove_spaces(body):
    return body.replace(" ", "")


def detail(original, bank, optimized, cutoff, model, reference, alphabet_size):
    true_score = model.packet(original)
    independent_true = math.fsum(reference_score(reference, alphabet_size, text) for text in original)
    assert abs(true_score - independent_true) < TOLERANCE
    expected_contiguous = [counts(source, 2) for source in original]
    best = [(-math.inf, None) for _ in original]
    independent_best = [-math.inf for _ in original]
    for slot, packet in enumerate(bank):
        for i, (src, decoy) in enumerate(zip(original, packet)):
            assert decoy[0] == src[0] and decoy[-1] == src[-1]
            assert expected_contiguous[i] == counts(decoy, 2) and len(src) == len(decoy)
            score = model.score(decoy)
            other = reference_score(reference, alphabet_size, decoy)
            assert abs(score - other) < TOLERANCE
            if score > best[i][0]:
                best[i] = (score, slot)
            independent_best[i] = max(independent_best[i], other)
    selected = [bank[slot][i] for i, (_, slot) in enumerate(best)]
    best_score = math.fsum(score for score, _ in best)
    assert abs(best_score - math.fsum(independent_best)) < TOLERANCE
    optimization_score = model.packet(optimized)
    independent_opt = math.fsum(reference_score(reference, alphabet_size, text) for text in optimized)
    assert abs(optimization_score - independent_opt) < TOLERANCE
    scored_count = sum(len(text) - 2 for text in original)
    changes = sum(sum(a != b for a, b in zip(source, other)) for source, other in zip(original, optimized))
    source_length = sum(map(len, original))
    scores = (true_score, best_score, optimization_score)
    expected = (independent_true, math.fsum(independent_best), independent_opt)
    accepted = [value / scored_count >= cutoff for value in scores]
    assert accepted == [value / scored_count >= cutoff for value in expected]
    return dict(
        averages=list(value / scored_count for value in scores),
        accepted=accepted,
        random_margin=best_score - true_score,
        optimized_margin=optimization_score - true_score,
        changes=changes,
        characters=source_length,
        material_optimized_win=optimization_score - true_score > 1e-6 and 4 * changes >= source_length,
        selected_slots=[slot for _, slot in best],
    ), selected


def main():
    calibration = load(GENERATED / "contexts.evaluator.json")
    all_results, all_readings = {}, {}
    for lang in PROSE:
        number, raw_size, sha, sections = source_sections(lang)
        runes, _ = parse(lang)
        windows = WindowDraws(sections)
        replay_occupied = [set() for _ in sections]
        source_rng = random.Random(9030000 + number)
        replay_rng = random.Random(9030000 + number)
        packets, coordinates = [], []
        for _ in range(16):
            drawn = [windows.draw(n, source_rng) for n in LENGTHS]
            text, offsets = zip(*drawn)
            assert list(offsets) == [replay_window(sections, replay_occupied, n, replay_rng) for n in LENGTHS]
            packets.append(text)
            coordinates.append(offsets)
        arms, full = {}, {}
        for separated in (True, False):
            framing = "spaced" if separated else "letters"
            convert = str if separated else remove_spaces
            train = [convert(rune) for rune in runes[:25]]
            model = (LanguageModel if separated else LettersModel)(train, 3)
            reference = PositionalModel(train, 3)
            alphabet_size = len(ALPHABET) + int(separated)
            seed = (9040000 if separated else 9050000) + number
            rng = random.Random(seed)
            calibrated = []
            for row in calibration[lang]["packets"]:
                bodies = [convert(body) for body in row["original"]]
                score = model.packet(bodies)
                assert abs(score - math.fsum(reference_score(reference, alphabet_size, text) for text in bodies)) < TOLERANCE
                calibrated.append(score / sum(len(text) - 2 for text in bodies))
            cutoff = sorted(calibrated, reverse=True)[13]
            rows, readings = [], []
            for packet in packets:
                bodies = [convert(body) for body in packet]
                bank, attempts = make_bank(bodies, 2, rng)
                optimized, caps = [], 0
                for body in bodies:
                    bigrams = counts(body, 2)
                    alternatives = TransitionGraph(
                        bigrams, body[0], body[-1], lambda gram: round(SCALE * model.log(tuple(gram)))
                    ).optimize()
                    witness = alternatives["text"]
                    assert witness[0] == body[0] and witness[-1] == body[-1] and counts(witness, 2) == bigrams
                    check = BoundReplay(bigrams, body[0], body[-1], lambda gram: round(SCALE * math.log(
                        (reference.joint[gram] + 1) / (reference.prefix[gram[:2]] + alphabet_size)
                    )))
                    root = check.relax(frozenset(), frozenset())
                    assert root[0] == alternatives["root_bound"]
                    passed, _ = check.certify(alternatives["upper"], root)
                    assert passed
                    caps += alternatives["cap_reason"] is not None
                    optimized.append(witness)
                row, selected = detail(bodies, bank, optimized, cutoff, model, reference, alphabet_size)
                row["unchanged_draws"] = sum(x is None for sequence in attempts for x in sequence)
                row["optimizer_caps"] = caps
                rows.append(row)
                readings.append(dict(original=bodies, random_selected=selected, optimized=optimized))
            arms[framing] = dict(
                rows=rows,
                seed=seed,
                cutoff=cutoff,
                calibration_retained=sum(value >= cutoff for value in calibrated),
                retained=[sum(row["accepted"][i] for row in rows) for i in range(3)],
                original_wins=[sum(row[f"{kind}_margin"] < -TOLERANCE for row in rows) for kind in ("random", "optimized")],
                material_wins=sum(row["material_optimized_win"] for row in rows),
            )
            full[framing] = readings
            if separated:
                strongest = max(range(16), key=lambda k: rows[k]["optimized_margin"])
                print(f"{lang}, prose packet {strongest + 1}, original / optimized exact-bigram control")
                for original, control in zip(readings[strongest]["original"], readings[strongest]["optimized"]):
                    print(original)
                    print(control)
        all_results[lang] = dict(
            number=number, sections=len(sections), normalized_characters=sum(map(len, sections)), source_sha256=sha,
            source_bytes=raw_size, source_seed=9030000 + number, offsets=coordinates, arms=arms,
        )
        all_readings[lang] = full
    bulk = GENERATED / "transfer_readings.json"
    write_json(bulk, all_readings)
    write_json(RESULTS / "transfer.json", dict(books=all_results, readings_sha256=file_hash(bulk)))


if __name__ == "__main__":
    main()
