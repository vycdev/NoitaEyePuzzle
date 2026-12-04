"""Audit donor availability when only the word must avoid the edit cells."""

import time

from donor_capacity import capacity, reverse_lookup, scan
from donor_packing import build_conflicts, literal_maximum, maximum
from fresh_cohort import reserve
from generate_packets import books
from grade import independent_book
from setup_w266 import (BOUNDARY, CORPORA, PREFIX, RESULTS, SOURCE_WIDTH, WORK,
                        load, record, save, utc)


def whole_word(text, tokens, start):
    for j in range(6, PREFIX):
        word = tokens.get(start + j, "")
        end = j + len(word)
        if (6 <= len(word) <= 10 and end <= PREFIX - 2 and end + 6 <= SOURCE_WIDTH
                and (end <= BOUNDARY or j >= BOUNDARY + 6)
                and text.find(word) == text.rfind(word) == j):
            return j, word
    return None


def main():
    utc_start, clock = utc(), time.perf_counter()
    original = load(RESULTS / "inputs.json")
    assert original["observations"] == record(WORK / "packets.json")
    assert original["answers"] == record(WORK / "answers.json")
    original_graph = load(RESULTS / "donor_capacity.json")["edgelist"]
    assert original_graph == record(WORK / "capacity_edges.json")
    baseline = load(WORK / "capacity_edges.json")
    answers, packets = (load(WORK / f"{stem}.json") for stem in ("answers", "packets"))
    reserved, _ = reserve()
    by_language = {}
    for language in CORPORA:
        corpus = books(language, {})
        letters, words, _, alphabet = corpus
        found, counts = scan(corpus, whole_word)
        direct, trials = reverse_lookup(independent_book(language), alphabet, word_only=True)
        assert found == direct, (language, set(found) - set(direct), set(direct) - set(found))
        original_edges = {tuple(row[:4]): tuple(row[4:]) for row in baseline[language]}
        assert all(found.get(k) == v for k, v in original_edges.items())
        original_plant_starts = set()
        for ident, role in answers.items():
            if role["arm"] != "plant" or role["language"] != language:
                continue
            tract = role["source"]
            rune, at = tract["rune"], tract["start"]
            assert whole_word(tract["text"], words[rune], at) == (role["crib_at"], packets[ident]["word"])
            original_plant_starts.add((rune, at))
        assert not any(key[:2] in original_plant_starts for key in found.keys() - original_edges.keys())
        capacities = capacity(found, reserved[language])
        packed = {}
        for mode in ("letters", "letters_and_glyphs"):
            p11 = [((a, i), (b, j)) for (a, i, b, j), (density, glyph) in found.items()
                   if density == "P11" and (glyph or mode == "letters")]
            excerpts = {(r, at): letters[r][at:at + SOURCE_WIDTH] for edge in p11 for r, at in edge}
            exact, states = maximum(build_conflicts(p11, excerpts))
            replayed, tested, sizes = literal_maximum(p11, excerpts)
            assert len(exact) == replayed
            packed[mode] = {"maximum": replayed, "edges": len(p11), "states": states,
                            "replayed_states": tested, "component_sizes": sizes}
        by_language[language] = {
            "scan": counts, "reverse_edge_tests": trials,
            "original_sources_unchanged": len(original_plant_starts),
            "added_edges": len(found) - len(original_edges),
            "upper_bounds": {k: v["upper_bound"] for k, v in capacities.items()},
            "combined_p11": packed,
        }
    row = {"editions": by_language, "start_utc": utc_start, "end_utc": utc(),
           "seconds": time.perf_counter() - clock}
    save(RESULTS / "word_eligibility.json", row)
    print(row)


if __name__ == "__main__":
    main()
