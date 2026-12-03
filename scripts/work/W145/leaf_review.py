"""Re-encrypt both pure shared-key worlds behind a terminal-coordinate ambiguity."""

import argparse
from collections import Counter
from time import process_time

from audit import load_sealed
from followup_review import open_omitted, replay_plant
from query_review import check_trial
from reveal import planted_key, verify_menu
from settings import ORDER, RESULTS, corrected_chart, digest, write_json
from verify import physical_tables

AUDIT_CPU = 100


def inspect(answer, packet, record, runes):
    moves = replay_plant(packet, answer, runes)
    chart = answer["chart"]
    p = ORDER
    dose = answer["dose"]
    ranks = dict(answer["ranks"])
    alternate_chart = answer["second_chart"]
    alternate_key = tuple(answer["second_key"])
    base_key = planted_key(answer["base_parameters"])
    assert chart == packet["chart"] and alternate_chart == corrected_chart(chart, answer["fault_pair"])
    used = [glyph for window in packet["windows"] for glyph in window["glyphs"]]
    leaf, unseen = answer["fault_pair"]
    assert used.count(leaf) == 1 and leaf == packet["windows"][3]["glyphs"][-1]
    assert unseen == min(set(range(p)) - set(used))

    forward, reverse = physical_tables(alternate_chart, ranks, alternate_key)
    early_differences = []
    differences = []
    for i, (window, source, other) in enumerate(zip(packet["windows"], answer["windows"],
                                                   answer["alternative_paths"])):
        states = source["glyphs"]
        names = source["names"]
        assert states[:dose + 1] == other[:dose + 1] == window["glyphs"]
        assert all(forward[b][s] == t and reverse[b][t] == s and s != t
                   for s, b, t in zip(other, names, other[1:]))
        moves += len(other) - 1
        for s, b, t in zip(states[:dose], names, states[1:dose + 1]):
            d = (ranks[b] - chart[s]) % p
            y = (chart[t] - chart[s]) % p
            early_differences.append(d)
            assert base_key[d] == y
            assert alternate_key[d] == (alternate_chart[t] - alternate_chart[s]) % p
        differing = [j for j in range(dose + 1, dose + 9) if states[j] != other[j]]
        differences.append(differing)
    target = answer["target_difference"]
    assert early_differences[-1] == target and early_differences.count(target) == 1
    assert (base_key[target], alternate_key[target]) == (answer["old_increment"], answer["new_increment"])
    assert base_key[target] != alternate_key[target]
    verified = [c for c, t in zip(record["menu"], record["joined"]) if t["status"] == "SAT"]
    assert [] in verified and answer["fault_pair"] in verified
    return {"language": answer["language"], "case": answer["case"], "dose": dose,
            "known_charts": verified, "fault_pair": answer["fault_pair"],
            "key_entry_changes": sum(a != b for a, b in zip(base_key, alternate_key)),
            "training_difference_count": len(set(early_differences)),
            "suffix_differences": differences, "moves": moves, "search": answer["counts"]}


def verify_menu_trials(public, seal, deadline):
    counts = Counter()
    for label, recorded in seal["packets"].items():
        packet = public["packets"][label]
        verify_menu(packet, recorded)
        for correction, trial in zip(recorded["menu"], recorded["joined"]):
            chart = corrected_chart(packet["chart"], correction)
            check_trial(chart, packet["windows"], trial, deadline, counts)
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seal_sha256")
    args = parser.parse_args()
    start = process_time()
    public, seal = load_sealed("leaf", args.seal_sha256)
    audit = verify_menu_trials(public, seal, start + AUDIT_CPU - 5)
    audit_cpu = process_time() - start
    omitted, runes = open_omitted(public, "leaf")
    cases = []
    example = None
    for label, answer in sorted(omitted["cases"].items(), key=lambda item: (
            -item[1]["dose"], item[1]["language"], item[1]["case"])):
        packet = public["packets"][label]
        result = inspect(answer, packet, seal["packets"][label], runes[answer["language"]])
        cases.append(result)
        if example is None and any(result["suffix_differences"]):
            example = {"packet": packet, "answer": answer, "evaluation": result}
    totals = {}
    for dose in (28, 36):
        reached = [r for r in cases if r["dose"] == dose]
        missed = [r for r in omitted["missing"] if r["dose"] == dose]
        assert len(reached) + len(missed) == 16
        totals[dose] = {"explicit_pairs": len(reached), "missed": len(missed),
                        "divergent_pairs": sum(any(r["suffix_differences"]) for r in reached),
                        "physical_moves": sum(r["moves"] for r in reached)}
    summary = {"seal_sha256": args.seal_sha256, "public_sha256": digest(public),
               "omitted_sha256": public["commitment"], "checker_cpu_seconds": seal["cpu_seconds"],
               "audit": audit, "audit_cpu_seconds": audit_cpu, "review_total_cpu_seconds": process_time() - start,
               "counts": seal["counts"], "missing": omitted["missing"], "totals": totals,
               "cases": cases, "example": example}
    write_json(RESULTS / "leaf_receipt.json", summary)
    print(totals)
    print(f"audit {audit} in {audit_cpu:.3f} CPU s")


if __name__ == "__main__":
    main()
