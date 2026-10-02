"""Preserve paired-return evidence and recompute tiny literal proof controls.

No producer import, archived source execution, solver, game-file read or
full-size domain propagation. Saved real fixed points remain archived evidence.
"""
from collections import defaultdict
from itertools import permutations, product
from pathlib import Path
import ast
import csv
import hashlib
import io
import json

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results/adjacent_paired_return_attempt.json"
ARCHIVE_SHA = "4fbfa715bc4b2bfd754f7c452a904cf5d443dc37199fa9cd9fdae44a29092d03"
RAW_SHA = "2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4"
RECIPE = "scratch/paired_domain_gate/recipe.json"
ATTEMPT = "scratch/paired_domain_gate/attempt.json"
BOOKS = {"contiguous_english27": list(range(27)),
         "contiguous_finnish30": list(range(30)),
         "ASCII32_uppercase_and_space": [0] + list(range(33,59)),
         "raw_ASCII_uppercase_and_space_mod83": sorted({32}|{ord(c)%83 for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}),
         "arbitrary_unbounded_rank_alphabet": list(range(83))}
sha = lambda data: hashlib.sha256(data).hexdigest()


def materialized_categories(n, ranks):
    deck = list(range(n))
    deck[0], deck[1] = deck[1], deck[0]  # A0 at1, B1 at0 after omitted A.
    out = []
    for q in ranks:
        out.append("A" if deck[q] == 0 else "B" if deck[q] == 1 else ".")
        deck = deck[q:] + deck[:q]
        deck[0], deck[1] = deck[1], deck[0]
    return "".join(out)


def tiny_proofs():
    domains = ({0}, {2,4}, {0,3}, {4})
    word = "B.AB"
    projections = {"A": [], "B": []}
    paired = []
    # Independent one-card projections retain disjoint correlated rank words.
    for ranks in product(*domains):
        valid = {}
        for target in ("A", "B"):
            starts = (1,) if target == "A" else (0,2,3,4)
            valid[target] = False
            for start in starts:
                z, ok = start, True
                for kind, q in zip(word, ranks):
                    if (z == q) != (kind == target):
                        ok = False
                        break
                    z = (z-q) % 5
                    z = 1-z if z < 2 else z
                valid[target] |= ok
            if valid[target]:
                projections[target].append(list(ranks))
        if all(valid.values()):
            paired.append(list(ranks))
    assert projections == {"A": [[0,2,3,4],[0,4,0,4]],
                           "B": [[0,2,0,4],[0,4,3,4]]} and paired == []
    for supported in projections.values():
        assert [set(row[i] for row in supported) for i in range(4)] == list(domains)
    # All three binary two-gap observations are nonreturns at this fixed point.
    for a, b in zip(domains, domains[1:]):
        inverse = lambda q: 0 if q == 0 else 6-q
        assert {q for q in a if any(r != inverse(q) for r in b)} == a
        assert {r for r in b if any(r != inverse(q) for q in a)} == b
    keys, solutions = 0, 0
    for tail in permutations(range(1,5)):
        deck = list(tail[:1]+(0,)+tail[1:])
        ranks = []
        for card in (1,2,0,1):
            q = deck.index(card)
            ranks.append(q)
            deck = deck[q:] + deck[:q]
            deck[0], deck[1] = deck[1], deck[0]
        solutions += all(q in d for q, d in zip(ranks, domains))
        keys += 1
    assert keys == 24 and solutions == 0
    low_rank_words = 0
    for n in (5,7,9,11):
        maximum = (n-3)//2
        for tail in product(range(maximum+1), repeat=5):
            assert materialized_categories(n, [0,*tail]) != "B..A.B"
            low_rank_words += 1
    assert low_rank_words == 4424
    for n in (5,7,9,11,83):
        maximum = (n-1)//2
        assert materialized_categories(n, [0,maximum,maximum,0,0,2]) == "B..A.B"
    return {"five_card_fullkeys": keys, "five_card_solutions": solutions,
            "separate_projection_rank_words": projections,
            "low_rank_complete_word_controls": low_rank_words,
            "generic_outside_bound_positives": 5,
            "boundary_positives_allow_adjacent00_not_collapsed_spaces": True}


def selection(cipher):
    result = []
    for name, seq in cipher.items():
        returns = []
        # Match pairs explicitly; no producer last-occurrence helper.
        for a in range(len(seq)):
            later = next((i for i in range(a+1,len(seq)) if seq[i] == seq[a]), None)
            if later is not None:
                returns.append((a,later,seq[a]))
        for a, ap, A in sorted(returns):
            for b, bp, B in sorted(returns):
                if A != B and a < b < ap < bp and bp-a <= 12:
                    result.append({"message": name, "indices": [a,b,ap,bp],
                                   "tracked_cards": [A,B], "span": bp-a,
                                   "categories": "".join("A" if c == A else "B" if c == B else "."
                                                         for c in seq[a:bp+1])})
    return result


def replay():
    raw = ARCHIVE.read_bytes()
    assert sha(raw) == ARCHIVE_SHA and b"\r" not in raw
    archive = json.loads(raw)
    assert archive["schema"] == "adjacent_paired_return_optional_archive_v1"
    assert archive["actual_Eye_paired_domain_inference_executed"]
    assert not archive["actual_Eye_key_search_executed"]
    assert not archive["solution_or_new_model_exclusion_claimed"] and not archive["key_or_plaintext_recovered"]
    assert archive["independent_resets_no_motifs"] and not archive["ninth_used_for_inference"]
    members, decoded = archive["frozen_members"], {}
    assert len(members) == 22
    for path, item in members.items():
        assert path.startswith(("scratch/", "scripts/")) and ".." not in Path(path).parts
        data = item["utf8_exact_contents"].encode("utf-8")
        assert sha(data) == item["sha256"] and len(data) == item["byte_length"]
        if path.endswith(".py"):
            ast.parse(data)  # AST only; bytes preserve an original UTF-8 BOM if present.
        else:
            assert path.endswith(".json")
            decoded[path] = json.loads(data)
    recipe, attempt = decoded[RECIPE], decoded[ATTEMPT]
    assert members[RECIPE]["sha256"] == archive["frozen_recipe_sha256"] == attempt["recipe_sha256"]
    assert members[ATTEMPT]["sha256"] == archive["frozen_attempt_sha256"]
    assert decoded["scratch/paired_domain_gate/started.json"] == {
        "recipe_sha256": archive["frozen_recipe_sha256"], "single_frozen_attempt": True}
    for path, digest in recipe["owner_hashes"].items():
        assert members[path]["sha256"] == digest
    assert recipe["books"] == BOOKS and len(recipe["baseline"]) == len(attempt["results"]) == 5
    assert recipe["events"] == 914 and recipe["size"] == 83
    assert recipe["maximum_pair_union_span"] == 12
    assert recipe["observed_no_adjacent_repeats_required"]
    assert not recipe["common_reset_assumed"] and not recipe["literal_prefix_ranks_linked"]
    assert not recipe["motif_plaintext_assumed"] and not recipe["ninth_used_for_inference"]
    assert attempt["single_frozen_attempt"] and not attempt["key_or_plaintext_recovered"]

    raw = (ROOT / "data/raw/ngraham_trigrams.csv").read_bytes()
    assert sha(raw) == RAW_SHA == recipe["source_sha256"] == archive["raw_corpus_sha256"]
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8"))))
    cipher = {row[1]: [int(x) for x in row[2:] if x][1:] for row in rows[1:9]}
    assert list(cipher) == recipe["training_names"] and sum(map(len,cipher.values())) == 914
    assert all(a != b for seq in cipher.values() for a,b in zip(seq,seq[1:]))
    windows = selection(cipher)
    assert windows == recipe["paired_window_selection"] and len(windows) == 34
    assert len({w["categories"] for w in windows}) == 17
    events = sorted((n,i) for n,s in cipher.items() for i in range(len(s)))
    index = {e:i for i,e in enumerate(events)}
    constraints = []
    for name, seq in cipher.items():
        for i in range(2,len(seq)):
            constraints.append([(name,i-1),(name,i)])
        for a in range(len(seq)):
            b = next((i for i in range(a+1,len(seq)) if seq[i] == seq[a]), None)
            if b is not None and b-a >= 3:
                constraints.append([(name,i) for i in range(a+1,b+1)])
    assert len(constraints) == 1312
    constraints += [[(w["message"],i) for i in range(w["indices"][0]+1,w["indices"][3]+1)] for w in windows]

    post = decoded["scratch/paired_gate_postcheck.json"]
    assert post["status"].startswith("PASS") and not post["producer_or_peer_module_imported"]
    assert post["recipe_sha256"] == members[RECIPE]["sha256"]
    assert post["attempt_sha256"] == members[ATTEMPT]["sha256"]
    assert post["source_sha256"] == members["scratch/paired_gate_postcheck.py"]["sha256"]
    assert post["freeze_sha256"] == members["scratch/paired_gate_postcheck_prepared.json"]["sha256"]
    assert not post["work_counters_verified"]
    pre = decoded["scratch/paired_gate_precheck.json"]
    assert pre["status"].startswith("PASS")
    assert pre["auditor_source_sha256"] == members["scratch/paired_gate_precheck.py"]["sha256"]
    assert pre["frozen_recipe_sha256"] == members[RECIPE]["sha256"]
    plant = "scratch/adjacent_matched_crib/private_fixture.json"
    assert recipe["controls"]["whole_N83_plant"]["fixture_sha256"] == members[plant]["sha256"]
    assert pre["whole_N83_plant"]["fixture_sha256"] == members[plant]["sha256"]
    assert pre["whole_N83_plant"]["all_true_ranks_retained"]
    assert not pre["whole_N83_plant"]["key_truth_ranks_seed_ninth_supplied_to_filters"]
    assert recipe["controls"]["whole_N83_plant"]["all_true_ranks_retained_after_entire_procedure"]

    summary = []
    results = {}
    for baseline, row, audit in zip(recipe["baseline"], attempt["results"], post["audits"]):
        name = baseline["book"]
        assert name == row["book"] == audit["book"] and audit["status"].startswith("PASS")
        assert baseline["rank_variables"] == 914
        assert baseline["two_gap_constraints"] == 898 and baseline["single_return_constraints"] == 414
        if "result" not in row:
            assert name == "contiguous_english27" and baseline["outcome"] == "contradiction"
            summary.append({"book": name, "paired_filter_executed": False,
                            "outcome": "already_rejected_by_old_baseline", "new_model_exclusion": False})
            continue
        result = row["result"]
        masks = [sum(1 << q for q in d) for d in baseline["result"]["final_domains"]]
        before = sum(m.bit_count() for m in masks)
        for change in result["reductions"]:
            removed = sum(1 << q for q in change["removed"])
            v = change["variable"]
            assert masks[v] & removed == removed
            masks[v] &= ~removed
        assert masks == result["final_domain_masks"] and all(masks)
        after = sum(m.bit_count() for m in masks)
        assert before == audit["domain_values_before"] and after == audit["domain_values_after"]
        assert before-after == audit["additional_domain_values_removed"]
        assert len(result["reductions"]) == audit["reductions"] and result["sweeps"] == audit["sweeps"]
        assert audit["all_recorded_reductions_and_final_domains_exact"] and audit["all_unchanged_applications_checked"]
        assert result["outcome"] == "incomplete_nonempty_domains"
        if name == "contiguous_finnish30":
            assert result["reductions"] == [{"sweep": 1, "kind": "paired", "constraint": 25,
                "occurrence": 0, "variable": index["West 2",73], "removed": [0]}]
            assert windows[25]["indices"] == [72,73,76,78] and windows[25]["categories"] == "AB..A.B"
        else:
            assert result["reductions"] == []
        summary.append({"book": name, "paired_filter_executed": True, "baseline_domain_values": before,
                        "final_domain_values": after, "additional_domain_values_removed": before-after,
                        "additional_reductions": len(result["reductions"]), "sweeps": result["sweeps"],
                        "outcome": result["outcome"], "new_model_exclusion": False})
        results[name] = masks
    assert summary == archive["summary"]

    prefixes = defaultdict(list)
    for name, seq in cipher.items():
        for i in range(len(seq)):
            prefixes[tuple(seq[:i+1])].append((name,i))
    shared = [items for items in prefixes.values() if len(items) > 1]
    assert len(shared) == 42 and sum(map(len,shared)) == 131
    joined = {e:("single",e) for e in events}
    for g, items in enumerate(shared):
        for e in items:
            joined[e] = ("prefix",g)
    assert all(len({joined[e] for e in row}) == len(row) for row in constraints)
    assert all(len({masks[index[e]] for e in items}) == 1 for masks in results.values() for items in shared)
    for path in ("scratch/paired_prefix_independent_assessment.json", "scratch/paired_prefix_stability_audit.json"):
        audit = decoded[path]
        assert audit["status"].startswith("PASS") and audit["recipe_sha256"] == members[RECIPE]["sha256"]
        assert audit["attempt_sha256"] == members[ATTEMPT]["sha256"]
        assert audit["source_sha256"] == members[path[:-5]+".py"]["sha256"]
    proof = decoded["scratch/paired_zero_rank_proof.json"]
    assert proof["status"].startswith("PASS")
    assert proof["source_sha256"] == members["scratch/paired_zero_rank_proof.py"]["sha256"]
    controls = tiny_proofs()
    assert controls["low_rank_complete_word_controls"] == proof["total_rank_words_checked"]
    return {"archive_sha256": ARCHIVE_SHA, "frozen_members_verified": len(members),
            "raw_window_selection_verified": True, "saved_summary_verified": summary,
            "literal_prefix_GAC_nonimprovement_rechecked": True, "tiny_proofs_recomputed": controls,
            "archived_python_executed": False, "producer_imported": False,
            "full_size_domain_propagation_regenerated": False,
            "saved_independent_real_fixedpoint_audit_verified": True,
            "saved_real_work_counters_independently_verified": False,
            "actual_Eye_key_search": False, "key_or_plaintext_recovered": False}


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
