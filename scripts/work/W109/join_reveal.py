"""Evaluate the short-window joins, separately reading the sealed truth and tails."""

from collections import Counter
from hashlib import sha256
import sys

from check import field_rows, transitions
from common import GENERATED, ORDER, RESULTS, digest, read_json, write_json
from complete import verify_key
from join_fixture import DISCLOSE, LENGTH, WINDOWS


def parker_key(slopes, shift):
    q, n = slopes
    return [
        (shift + d * (q if pow(d, (ORDER - 1) // 2, ORDER) == 1 else n)) % ORDER
        for d in range(ORDER)
    ]


def window_replay(packet, answer):
    matrix, truth, full = [], [], []
    chart = packet["chart"]
    for i, (disclosure, reveal) in enumerate(zip(packet["windows"], answer["windows"])):
        assert len(reveal["letters"]) == LENGTH and len(reveal["glyphs"]) == LENGTH + 1
        assert disclosure["glyphs"] == reveal["glyphs"][:DISCLOSE + 1]
        clean = reveal["clean"]
        assert disclosure["options"][clean] == reveal["letters"][:DISCLOSE]
        rows = field_rows(transitions(reveal["glyphs"], reveal["letters"]), chart)
        tail_key = answer["other_slopes"] if answer["arm"] == "mixed" and i == WINDOWS - 1 else answer["slopes"]
        planted = parker_key(tail_key, answer["shift"])
        verify_key(rows, planted)
        options = {
            label: field_rows(transitions(disclosure["glyphs"], letters), chart)
            for label, letters in disclosure["options"].items()
        }
        assert len(options) == 1 + len(reveal["decoys"])
        for decoy in reveal["decoys"]:
            wrong = disclosure["options"][decoy["candidate"]]
            assert [j for j in range(DISCLOSE) if wrong[j] != reveal["letters"][j]] == [decoy["row"]]
            assert wrong[decoy["row"]] == decoy["rank"]
            assert decoy["rank"] in reveal["letters"][:DISCLOSE]
            verify_key(options[decoy["candidate"]], list(bytes.fromhex(decoy["key_hex"])))
        full.append(rows)
        matrix.append(options)
        truth.append(clean)
    return matrix, truth, full


def evaluate(packet, answer, report):
    options, truth, full = window_replay(packet, answer)
    local = {}
    for row in report["subsets"]:
        size = len(row["windows"])
        stats = local.setdefault(size, Counter())
        clean_tuple = [truth[i] for i in row["windows"]]
        is_clean = clean_tuple in row["survivors"]
        stats.update(
            menus=1, tested=row["tested"], locally_compatible=len(row["survivors"]),
            clean_compatible=is_clean, false_survivors=len(row["survivors"]) - is_clean,
        )
        if answer["arm"] == "shared":
            assert is_clean
    exact = Counter()
    for trial in report["exact"]:
        exact[trial["status"]] += 1
        if trial["status"] == "SAT":
            rows = [
                row for i, token in enumerate(trial["tuple"]) for row in options[i][token]
            ]
            verify_key(rows, list(bytes.fromhex(trial["key_hex"])))
    if answer["arm"] == "shared" and report["resolved"]:
        assert any(row["tuple"] == truth and row["status"] == "SAT" for row in report["exact"])

    selected = report["selected"]
    heldout = Counter()
    if selected is not None:
        projection = report["projection"]
        domains = projection["complete_domains"]
        determined = {int(d): y for d, y in projection["known"].items()}
        if domains is not None:
            determined.update({int(d): values[0] for d, values in domains.items() if len(values) == 1})
        for window in full:
            for x, b, y in window[DISCLOSE:]:
                heldout["rows"] += 1
                d = (b - x) % ORDER
                if d in determined:
                    heldout["forced"] += 1
                    heldout["correct"] += (x + determined[d]) % ORDER == y

    return {
        "language": answer["language"], "case": answer["case"], "arm": answer["arm"],
        "complete_menu": report["complete_menu"], "resolved": report["resolved"],
        "unique_selected": selected is not None,
        "true_selected": bool(selected is not None and selected == truth),
        "exact": exact, "local": local, "heldout": heldout,
    }


def summarize(cases):
    summary = {}
    for arm in ("shared", "mixed"):
        group = {"local": {}, "calibration": Counter(), "exact": Counter(), "heldout": Counter()}
        for case in cases.values():
            if case["arm"] != arm:
                continue
            stats = group["calibration"]
            stats.update(
                cases=1, complete_menu=case["complete_menu"], resolved=case["resolved"],
                selected=case["unique_selected"], true_selected=case["true_selected"],
                wrong_selected=case["unique_selected"] and not case["true_selected"],
                absent=case["resolved"] and not case["exact"]["SAT"],
                heldout_ge_36=case["heldout"]["correct"] >= 36,
                wrong_heldout=case["heldout"]["forced"] - case["heldout"]["correct"],
            )
            group["heldout"].update(case["heldout"])
            group["exact"].update(case["exact"])
            for size, data in case["local"].items():
                group["local"].setdefault(size, Counter()).update(data)
        summary[arm] = group
    return summary


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Pass the SHA-256 of join_sealed.json as stored.")
    seal_path = RESULTS / "join_sealed.json"
    assert sha256(seal_path.read_bytes()).hexdigest() == sys.argv[1]
    sealed = read_json(seal_path)
    public = read_json(GENERATED / "join_packets.json")
    assert digest(public) == sealed["input_sha256"]
    answers = read_json(GENERATED / "join_omitted.json")
    assert digest(answers) == public["commitment"]
    cases = {
        pid: evaluate(packet, answers["cases"][pid], sealed["reports"][pid])
        for pid, packet in public["packets"].items()
    }
    summary = summarize(cases)
    shared, mixed = (summary[arm]["calibration"] for arm in ("shared", "mixed"))
    success = (shared["true_selected"] >= 24 and shared["heldout_ge_36"] >= 20
               and not shared["wrong_selected"] and not shared["wrong_heldout"]
               and mixed["absent"] >= 30 and not mixed["selected"])
    write_json(RESULTS / "join_replay.json", {
        "seal_sha256": sys.argv[1], "cases": cases, "summary": summary, "qualified": success,
    })
    for name in ("shared", "mixed"):
        print(name, {k: dict(v) for k, v in summary[name].items() if k != "local"})
        print("local menus", {k: dict(v) for k, v in summary[name]["local"].items()})
    print(f"qualified={success}")


if __name__ == "__main__":
    main()
