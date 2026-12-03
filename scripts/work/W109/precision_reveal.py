"""Verify clean-reference suffix predictions after sealing the error screen."""

from collections import Counter
from hashlib import sha256
import sys
from time import perf_counter

from common import DISCLOSED, GENERATED, ORDER, RESULTS, TOTAL, digest, read_json, write_json
from precision_fixture import build_precision


def inverse_replay(rows, theta):
    assert set(theta) == set(range(ORDER))
    undo = {(d - y) % ORDER: d for d, y in enumerate(theta)}
    assert len(undo) == ORDER
    return all(x == (b - undo[(b - y) % ORDER]) % ORDER for x, b, y in rows)


def repair_rows(rows, kind, candidate):
    if kind == "edit":
        i, wrong = candidate
        assert rows[i][1] != wrong
        x, _, y = rows[i]
        return rows[:i] + [(x, wrong, y)] + rows[i + 1:]
    left, right = candidate
    return [(x, right if b == left else left if b == right else b, y) for x, b, y in rows]


def reveal_one(packet, answer, report):
    labels = answer["labels"]
    glyphs = answer["glyphs"]
    assert glyphs[0] == answer["reset"] and len(glyphs) == TOTAL + 1
    assert glyphs[:DISCLOSED + 1] == packet["glyphs"] and labels[:DISCLOSED] == packet["labels"]
    chart = packet["chart"]
    rows = [(chart[x], b, chart[y]) for x, b, y in zip(glyphs, labels, glyphs[1:])]
    assert inverse_replay(rows, answer["theta"])
    known = {int(d): y for d, y in report["projection"]["known"].items()}
    prefix = rows[:DISCLOSED]
    assert known == {(b - x) % ORDER: (y - x) % ORDER for x, b, y in prefix}
    if report["clean_key_hex"] is not None:
        assert inverse_replay(prefix, list(bytes.fromhex(report["clean_key_hex"])))

    replayed_examples = {}
    for kind, example in report["doses"][str(DISCLOSED)]["examples"].items():
        if example["status"] == "SAT":
            trial = repair_rows(prefix, kind.split("/")[0], example["candidate"])
            alternative = list(bytes.fromhex(example["key_hex"]))
            assert inverse_replay(trial, alternative) and not inverse_replay(trial, answer["theta"])
            replayed_examples[kind] = example["candidate"]

    domains = report["projection"]["complete_domains"]
    if domains is not None:
        forward = {int(d): set(values) for d, values in domains.items()}
        assert len(forward) == ORDER
        assert all(y in forward[d] for d, y in enumerate(answer["theta"]))
    else:
        forward = {d: {y} for d, y in known.items()}
    incoming = {y: {d for d, increments in forward.items() if y in increments} for y in range(ORDER)}

    heldout = Counter()
    first_new = None
    for i, (x, b, y) in enumerate(rows[DISCLOSED:], DISCLOSED):
        d, increment = (b - x) % ORDER, (y - x) % ORDER
        possible_y = forward.get(d, set())
        possible_d = incoming[increment]
        heldout["total"] += 1
        heldout["repeated_d"] += d in known
        if len(possible_y) == 1:
            predicted_y = (x + next(iter(possible_y))) % ORDER
            assert predicted_y == y
            heldout["forward_correct"] += 1
            if d not in known:
                heldout["forward_new_correct"] += 1
                if first_new is None:
                    first_new = {"row": i, "starting_glyph": glyphs[i], "given_letter_rank": b,
                                 "predicted_glyph": glyphs[i + 1], "difference": d, "increment": increment}
        if len(possible_d) == 1:
            predicted_b = (x + next(iter(possible_d))) % ORDER
            assert predicted_b == b
            heldout["inverse_correct"] += 1
            heldout["inverse_new_correct"] += d not in known
        assert (len(possible_y) == 1) == (len(possible_d) == 1)

    score = report["doses"][str(DISCLOSED)]
    unique = {}
    for menu in ("edit", "swap"):
        exact = score["exact"][menu]
        unique[menu] = report["clean_status"] == "SAT" and not (exact.get("SAT", 0) or exact.get("UNKNOWN", 0))
    return {
        "language": answer["language"], "case": answer["case"], "arm": answer["arm"],
        "rune": answer["rune"], "offset": answer["offset"], "source_sha256": answer["source_sha256"],
        "first_new_prediction": first_new, "heldout": heldout, "unique_full": unique,
        "decoy_key_examples_replayed": replayed_examples,
    }


def summarize(cases, reports):
    result = {}
    for arm in ("quadratic", "sparse", "all"):
        for language in ("en", "fi", "all"):
            section = {"heldout": Counter(), "exact": {"edit": Counter(), "swap": Counter()},
                       "nearby": {}, "calibration": Counter(), "support": {}}
            for packet_id, case in cases.items():
                if arm not in ("all", case["arm"]) or language not in ("all", case["language"]):
                    continue
                report = reports[packet_id]
                calibration = section["calibration"]
                calibration["cases"] += 1
                calibration["verified_projections"] += report["projection"]["complete_domains"] is not None
                calibration["complete_key_queries"] += report["projection"]["queries"]
                calibration["capped_key_queries"] += report["projection"]["capped_queries"]
                calibration["clean_keys"] += report["clean_status"] == "SAT"
                calibration["single_complete_key"] += (
                    report["projection"]["complete_domains"] is not None
                    and report["projection"]["solutions_visited"] == 1
                )
                calibration["sat_example_replays"] += len(case["decoy_key_examples_replayed"])
                section["heldout"].update(case["heldout"])
                for dose, scored in report["doses"].items():
                    calibration["translation_replays"] += scored["shifted_key_verified"]
                    area = section["nearby"].setdefault(dose, {"edits": {}, "swaps": {}})
                    for kind in ("edits", "swaps"):
                        for support, totals in scored[kind].items():
                            area[kind].setdefault(support, Counter()).update(totals)
                    if int(dose) == DISCLOSED:
                        for menu in ("edit", "swap"):
                            exact = scored["exact"][menu]
                            section["exact"][menu].update(exact)
                            calibration[f"{menu}_fully_unique"] += case["unique_full"][menu]
                            calibration[f"{menu}_sat_decoy_cases"] += bool(exact.get("SAT", 0))
                            calibration[f"{menu}_unknown_decoy_cases"] += bool(exact.get("UNKNOWN", 0))
            result[f"{arm}_{language}"] = section
    return result


def main():
    start = perf_counter()
    if len(sys.argv) != 2:
        raise SystemExit("Pass the separately recorded canonical SHA-256 of the sealed precision decisions.")
    seal_path = RESULTS / "precision_sealed.json"
    sealed_bytes = seal_path.read_bytes()
    assert sealed_bytes.endswith(b"\n")
    seal_sha = sha256(sealed_bytes[:-1]).hexdigest()
    assert seal_sha == sys.argv[1]
    scored = read_json(seal_path)
    packet = read_json(GENERATED / "precision_packets.json")
    assert digest(packet) == scored["input_sha256"]
    reconstructed, omitted = build_precision()
    assert reconstructed == packet and digest(omitted) == packet["commitment"]
    cases = {
        pid: reveal_one(item, omitted["cases"][pid], scored["reports"][pid])
        for pid, item in packet["packets"].items()
    }
    summary = summarize(cases, scored["reports"])
    receipt = {"cases": cases, "summary": summary, "seconds": perf_counter() - start,
               "seal_sha256": seal_sha, "commitment": digest(omitted)}
    write_json(RESULTS / "precision_replay.json", receipt)
    for name in ("quadratic_all", "sparse_all", "all_all"):
        group = summary[name]
        print(name, dict(group["calibration"]), dict(group["heldout"]),
              dict(group["exact"]["edit"]), dict(group["exact"]["swap"]))
        for dose, menus in sorted(group["nearby"].items(), key=lambda item: int(item[0])):
            print(dose, dict(menus["edits"]["all"]), dict(menus["swaps"]["all"]))
    print(f"{receipt['seconds']:.3f}s")


if __name__ == "__main__":
    main()
