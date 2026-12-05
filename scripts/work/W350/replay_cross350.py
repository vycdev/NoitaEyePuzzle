"""Independent reconstruction and grading of cross-edition predictions."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from statistics import mean
from time import perf_counter

from replay350 import BULK, RESULTS, ROOT, GLYPHS, LENGTHS, PERIOD, SOURCES
from replay350 import audit_twin, compare_ticket, digest, difference, independent_books
from replay350 import legal_starts, load, log_score, normalized_pairs, phase_order, physical_panels
from replay350 import rng, sign_tail, transition_locations

NAMESPACE = "W350|cross"
PAIRS = list(product(SOURCES, repeat=2))


def rebuild(case, books, locations, used):
    index = case["index"]
    for attempt, outcome in enumerate(case["attempts"], 1):
        order = phase_order(rng(NAMESPACE, index, attempt, "phases"))
        offsets = rng(NAMESPACE, index, attempt, "shifts").sample(list(range(GLYPHS)), PERIOD // 2)
        phase_values = {phase: value for pair, value in zip(order, offsets) for phase in pair}
        shifts = [phase_values[phase] for phase in range(PERIOD)]
        perm = list(range(GLYPHS))
        rng(NAMESPACE, index, attempt, "glyphs").shuffle(perm)
        forbids = (perm[shifts[0]:] + perm[:shifts[0]]).index(66)
        windows, panels = {}, {}
        for language in SOURCES:
            runes = rng(NAMESPACE, index, attempt, language, "runes").sample(list(range(1, 51)), 9)
            clips = []
            for body, (number, framed_length) in enumerate(zip(runes, LENGTHS)):
                length = framed_length - 1
                starts = legal_starts(books[language][number - 1], locations[language][number - 1],
                                      length, forbids, shifts, used[language][number])
                if not starts:
                    assert outcome == f"empty_{language}_{body}"
                    break
                rank = rng(NAMESPACE, index, attempt, language, "start", body).randrange(len(starts))
                clips.append([number, starts[rank], starts[rank] + length, len(starts), rank])
            if len(clips) != 9:
                break
            windows[language] = clips
            panels[language] = physical_panels(books[language], clips, shifts, perm)
            assert tuple(map(len, panels[language])) == LENGTHS
            assert all(body[0] == 66 and all(a != b for a, b in zip(body, body[1:])) for body in panels[language])
        if len(panels) != len(SOURCES):
            continue

        train_palette = {language: {g for body in packet[:6] for g in body[1:]}
                         for language, packet in panels.items()}
        test_palette = {language: {g for body in packet[6:] for g in body[1:]}
                        for language, packet in panels.items()}
        coverage = [len(train_palette[train] | test_palette[test]) for train, test in PAIRS]
        if min(coverage) < GLYPHS:
            assert coverage == outcome
            continue
        assert outcome == "accepted" and attempt == len(case["attempts"])
        assert (normalized_pairs(order), shifts, perm, windows) == (case["pairing"], case["shifts"],
                                                                 case["glyph_order"], case["windows"])
        assert set(Counter(shifts).values()) == {2}
        for language, clips in windows.items():
            for number, start, end, *_ in clips:
                assert all(end <= lo or hi <= start for lo, hi in used[language][number])
                used[language][number].append((start, end))
        return panels
    assert case["status"] == "proposal_cap" and len(case["attempts"]) == 256
    return None


def summarize(cases):
    complete = [case for case in cases if case["status"] == "complete"]
    summary = {"layouts": len(complete), "arms": {}}
    for train, test in PAIRS:
        label = f"{train}_{test}"
        summary["arms"][label] = {}
        for arm in ("plant", "euler"):
            rows = [case["arms"][f"{label}_{arm}"] for case in complete]
            if not rows:
                continue
            values = [row["gains"] for row in rows]
            means = [mean(data) for data in zip(*values)]
            summary["arms"][label][arm] = {
                "gain": means[0], "random_mean": mean(means[1:]),
                "random_range": [min(means[1:]), max(means[1:])],
                "sign_tail": sign_tail([row["contrast"] for row in rows]),
                "absolute_pooled": mean(row["absolute_pooled"] for row in rows),
                "absolute_separate": mean(row["absolute_separate"] for row in rows),
            }
    qualified = len(complete) == 16
    if complete:
        for train, test in PAIRS:
            if train == test:
                continue
            cross = summary["arms"][f"{train}_{test}"]
            homo = summary["arms"][f"{test}_{test}"]["plant"]
            cross["retained_gain_fraction"] = cross["plant"]["gain"] / homo["gain"]
            cross["absolute_cross_minus_same"] = cross["plant"]["absolute_pooled"] - homo["absolute_pooled"]
            qualified &= (cross["plant"]["gain"] >= .02 and cross["plant"]["sign_tail"]["p"] <= .05
                          and cross["euler"]["gain"] < .02)
    summary["qualified"] = qualified
    return summary


def main():
    begin = perf_counter()
    for path, pin in load(RESULTS / "cross_freeze.json")["sha256"].items():
        assert digest(ROOT / path) == pin, path
    seal = load(RESULTS / "cross_seal.json")
    generation = load(BULK / "cross_generation.json")
    packets_path, answers_path = BULK / "cross_packets.json", BULK / "cross_answers.json"
    scores_path = RESULTS / "cross_scores.json"
    assert digest(ROOT / "scripts/work/W350/score350.py") == seal["scorer_sha256"]
    assert digest(packets_path) == seal["packets_sha256"] == generation["public_sha256"]
    assert digest(scores_path) == seal["scores_sha256"]
    assert digest(answers_path) == generation["answer_sha256"]
    packets = {row["id"]: row for row in load(packets_path)}
    scores = {row["id"]: row for row in load(scores_path)}
    assert packets.keys() == scores.keys() and len(packets) == seal["tickets"]
    books = {language: independent_books(language) for language in SOURCES}
    locations = {language: [transition_locations(source) for source in book] for language, book in books.items()}
    occupied = {language: defaultdict(list) for language in SOURCES}
    for old in load(BULK / "primary_answers.json")["cases"]:
        for number, start, end, _, _ in old["windows"]:
            occupied[old["language"]][number].append((start, end))

    results, used = [], set()
    max_error = 0.0
    for case in load(answers_path):
        originals = rebuild(case, books, locations, occupied)
        result = {"index": case["index"], "status": case["status"], "proposals": len(case["attempts"])}
        results.append(result)
        if case["status"] != "complete":
            continue
        ids = case["tickets"]
        result["arms"] = {}
        result["tickets"] = ids
        twins = {language: packets[ids[f"{language}_{language}_euler"]]["panels"] for language in SOURCES}
        result["euler_moved"] = {language: audit_twin(originals[language], twins[language]) for language in SOURCES}
        matchings = [case["pairing"], *(normalized_pairs(phase_order(rng(NAMESPACE, case["index"], "random-pair", n)))
                                      for n in range(39))]
        for train, test in PAIRS:
            for arm, base in (("plant", originals), ("euler", twins)):
                label = f"{train}_{test}_{arm}"
                token = ids[label]
                assert sha256(f"{NAMESPACE}|{train}|{case['index']}|{test}_{arm}|ticket".encode()).hexdigest()[:24] == token
                used.add(token)
                packet = packets[token]
                assert packet["panels"] == base[train][:6] + base[test][6:]
                assert packet["matchings"] == matchings
                symbols, err = compare_ticket(packet, scores[token])
                max_error = max(max_error, err)
                contrasts = [difference(symbol, symbols[0]) for symbol in symbols[1:]]
                result["arms"][label] = {"gains": [log_score(delta) / 278 for delta in contrasts],
                                         "contrast": contrasts[0], "absolute_pooled": log_score(symbols[1]) / 278,
                                         "absolute_separate": log_score(symbols[0]) / 278}
    assert used == packets.keys() and len(results) == 16
    summary = summarize(results)
    for result in results:
        for arm in result.get("arms", {}).values():
            del arm["contrast"]
    report = {"summary": summary, "cases": results, "generation": generation,
              "verified_scores": len(used) * 41, "max_log_score_error": max_error,
              "replay_seconds": perf_counter() - begin}
    with (RESULTS / "cross_audit.json").open("x", encoding="utf-8") as handle:
        json.dump(report, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")
    print(json.dumps({key: value for key, value in report.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    main()
