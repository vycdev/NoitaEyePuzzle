"""Score rank-hidden decisions and suffix predictions against committed plants."""

from collections import Counter
from hashlib import sha256
import sys

from check import field_rows, transitions
from common import DISCLOSED, GENERATED, ORDER, RESULTS, digest, read_json, write_json
from complete import verify_key
from join_reveal import parker_key
from rank_fixture import build_rank
from rank_screen import DOSES

from screen import difference_audit


def scored_difference(rows, rank):
    supplied = [(s, rank[b], t) for s, b, t in rows]
    partial, report = difference_audit(supplied, ORDER)
    legal = not any(item["count"] for item in report.values())
    return supplied, partial, legal


def evaluate(packet, answer, report):
    chart = packet["chart"]
    source_codes = answer["codes"]
    full = field_rows(transitions(answer["glyphs"], source_codes), chart)
    assert answer["glyphs"][:DISCLOSED + 1] == packet["glyphs"]
    ranks = answer["rank_by_code"]
    assert len(set(ranks.values())) == len(ranks)
    actual, _, legal = scored_difference(full, ranks)
    assert legal
    verify_key(actual, parker_key(answer["slope"], answer["shift"]))
    loops = sum(s == t for s, _, t in full)
    if answer["arm"] == "no_double":
        assert loops == 0 and answer["glyphs"][0] in answer["legal_no_double_starts"]

    hidden_ok, supplied_ok = [], []
    selected, limits = None, False
    candidates = {}
    for kind, token in answer["candidate_ids"].items():
        labels = packet["candidates"][token]
        if kind == "clean":
            assert labels == source_codes[:DISCLOSED]
        rows = field_rows(transitions(packet["glyphs"], labels), chart)
        outcomes = {}
        for dose in DOSES:
            item = report[token][str(dose)]
            _, _, accepted_supplied = scored_difference(rows[:dose], ranks)
            witness, correct = item["witness"], None
            if witness is not None:
                witness = {int(b): rank for b, rank in witness.items()}
                assert set(witness) == set(labels[:dose]) and len(set(witness.values())) == len(witness)
                assert scored_difference(rows[:dose], witness)[2]
                shift = ranks[min(witness)]
                correct = all(value == (ranks[b] - shift) % ORDER for b, value in witness.items())
            assert item["status"] != "UNSAT_LOCAL" or not accepted_supplied
            unique = item["closed"] and item["count"] == 1
            if kind == "clean" and unique:
                assert correct
            if dose == DISCLOSED:
                if item["status"] == "SAT_LOCAL":
                    hidden_ok.append(kind)
                    selected = (rows, witness, unique)
                limits |= item["status"] == "UNKNOWN"
                if accepted_supplied:
                    supplied_ok.append(kind)
            outcomes[dose] = {
                "hidden": item["status"], "supplied_pass": accepted_supplied,
                "unique_rank_vector": unique, "first_rank_vector_true": correct,
                "solutions": item["count"], "closed": item["closed"],
                "components": item.get("components"),
            }
        candidates[kind] = outcomes

    complete = len(candidates) == 3
    unique_true = complete and hidden_ok == ["clean"] and not limits
    chosen = selected if unique_true else None
    heldout = Counter()
    if chosen is not None:
        disclosed, recovered, unique = chosen
        if unique:
            _, table, okay = scored_difference(disclosed, recovered)
            assert okay
            for s, b, t in full[DISCLOSED:]:
                heldout["total"] += 1
                if b in recovered:
                    heldout["known_codes"] += 1
                    d = (recovered[b] - s) % ORDER
                    if d in table:
                        heldout["forced"] += 1
                        heldout["correct"] += (s + table[d]) % ORDER == t
            assert heldout["correct"] == heldout["forced"]

    return {
        "language": answer["language"], "case": answer["case"], "arm": answer["arm"],
        "offset": answer["offset"], "rune": answer["rune"], "slope": answer["slope"],
        "legal_no_double_starts": len(answer["legal_no_double_starts"]), "loops": loops,
        "true_unique": unique_true, "true_unique_supplied": complete and supplied_ok == ["clean"],
        "complete_menu": complete, "heldout": heldout, "cases": candidates,
    }


def summarize(cases):
    groups = {}
    for case in cases.values():
        group = groups.setdefault(case["arm"], {"total": Counter(), "doses": {}, "heldout": Counter()})
        group["total"].update(
            packets=1, complete_menu=case["complete_menu"], true_unique=case["true_unique"],
            true_unique_known_ranks=case["true_unique_supplied"], self_loops=case["loops"],
        )
        group["heldout"].update(case["heldout"])
        for kind, outcomes in case["cases"].items():
            for dose, entry in outcomes.items():
                counts = group["doses"].setdefault(dose, {}).setdefault(kind, Counter())
                counts[entry["hidden"]] += 1
                counts["passes_with_known_ranks"] += entry["supplied_pass"]
                counts["unique_rank_vector"] += entry["unique_rank_vector"]
                counts["first_rank_vector_true"] += bool(entry["first_rank_vector_true"])
                counts["assignment_search_closed"] += entry["closed"]
                counts["assignments_seen"] += entry["solutions"]
    return groups


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Pass the SHA-256 of rank_sealed.json as stored.")
    path = RESULTS / "rank_sealed.json"
    assert sha256(path.read_bytes()).hexdigest() == sys.argv[1]
    sealed = read_json(path)
    public = read_json(GENERATED / "rank_packets.json")
    assert digest(public) == sealed["input_sha256"]
    reconstructed, omitted = build_rank()
    assert reconstructed == public and digest(omitted) == public["commitment"]
    cases = {
        pid: evaluate(packet, omitted["cases"][pid], sealed["reports"][pid])
        for pid, packet in public["packets"].items()
    }
    groups = summarize(cases)
    checks = Counter(
        renamings=sum(item["rename_replays"] for rows in sealed["reports"].values() for candidate in rows.values()
                      for item in candidate.values())
    )
    qualified = not omitted["missing"] and all(
        group["total"]["true_unique"] >= 24
        and group["total"]["complete_menu"] == 32
        and group["doses"][DISCLOSED]["clean"]["SAT_LOCAL"] == 32
        for group in groups.values()
    )
    write_json(RESULTS / "rank_replay.json", {
        "seal_sha256": sys.argv[1], "cases": cases, "groups": groups, "audit": checks,
        "qualified": qualified, "missing": omitted["missing"],
    })
    for name, group in groups.items():
        print(name, dict(group["total"]), dict(group["heldout"]))
        for dose, chunk in sorted(group["doses"].items()):
            print(dose, {kind: dict(data) for kind, data in chunk.items()})
    print(f"qualified={qualified}, audit={dict(checks)}")


if __name__ == "__main__":
    main()
