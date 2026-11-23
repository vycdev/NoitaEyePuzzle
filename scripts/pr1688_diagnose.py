"""Establish the minimum changed W4 rows on the three opened 1685 misses."""

from collections import Counter
from itertools import combinations

import ep1681_worker as one
from fm1577_common import awake, encrypt, read, replay
from pr1688_runtime import OLD, OUT, WORK, begin, checkpoint, pin
from pr1688_search import ranked_rows
from sl1685_run import crop

MISSES = ("open700-fi0", "open660-fi0", "open660-en1")


def diagnose(stop):
    one.LIBRARY = WORK / "tmp/diagnosis.dylib"
    cases = {}
    for name in MISSES:
        assert awake() < stop
        source = OLD / "tmp" / f"{name}-pool-input.json"
        answer = OLD / "evaluator" / f"{name}.answer.json"
        selection = OLD / "keys" / f"{name}-selection.json"
        data, truth = read(source), read(answer)
        packet, anchor = data["packet"], data["key"]
        if selection.is_file():
            anchor = read(selection)
        assert anchor["q"] == data["key"]["q"] == truth["q"]
        assert replay(packet, truth, "W4") == 9
        assert encrypt(truth["plaintext"], anchor["q"], anchor["T"], packet["sites"]) != packet["ciphertext"]
        first, cuts, _ = one.suffix_touches(packet, data["key"])
        prefix = crop(packet, int(name[4:7]))
        exact, records = one.sweep(packet, anchor, truth["plaintext"], data["weak"], -2,
                                   WORK / "tmp" / f"{name}-exact.json", min(stop, awake()+90))
        one_rows = {row for row, _, _ in records}
        assert exact["status"] == "COMPLETE"
        used = Counter(x for line in prefix["crib"] for x in line)
        hidden = Counter(x for text, crib in zip(truth["plaintext"], packet["crib"], strict=True)
                         for x, y in zip(text, crib, strict=True) if y is None)
        proof, records = one.sweep(prefix, anchor, prefix["crib"], data["weak"], -2,
                                   WORK / "tmp" / f"{name}-prefix.json", min(stop, awake()+90))
        assert proof["status"] == "COMPLETE"
        unforced = {row for row, _, _ in records}
        accepted = selection.is_file()
        candidates, ranked = ranked_rows(packet, first, cuts, unforced, accepted)
        assert all(row in unforced for row in ranked if not used[row])
        moved = [i for i, (left, right) in enumerate(zip(anchor["T"], truth["T"], strict=True))
                 if left != right]
        witnesses = []
        minimum = 1 if one_rows else 2
        for rows in combinations(moved, minimum):
            replacements = [truth["T"][row] if row in rows else value
                            for row, value in enumerate(anchor["T"])]
            candidate = dict(q=anchor["q"], T=replacements, plaintext=truth["plaintext"])
            if encrypt(truth["plaintext"], candidate["q"], replacements, packet["sites"]) != packet["ciphertext"]:
                continue
            assert replay(packet, candidate, "W4") == 9
            repaired = [i for i, (left, right) in enumerate(zip(data["key"]["T"], replacements, strict=True))
                        if left != right]
            pairs = []
            for pair in combinations(candidates, 2):
                if not set(repaired).issubset(pair):
                    continue
                fixed = data["fixed"]
                if accepted and pair[1] not in unforced:
                    fixed = one.reopen(fixed, first, cuts, pair[0])
                if all(x is None or x == y for need, text in zip(fixed, truth["plaintext"], strict=True)
                       for x, y in zip(need, text, strict=True)):
                    pairs.append(pair)
            witnesses.append(dict(changed_rows=rows, reachable_pairs=pairs))
        assert witnesses
        involved = sorted(set().union(*(row["changed_rows"] for row in witnesses)))
        cases[name] = dict(input=pin(source), answer=pin(answer),
                           anchor=pin(selection) if selection.is_file() else
                           pin(OLD / "keys" / f"{name}-crop-key.json"),
                           anchor_kind="selected" if selection.is_file() else "crop",
                           minimum_changed_rows=minimum,
                           minimum_witnesses=witnesses, one_row_exact_rows=sorted(one_rows),
                           one_row_exhaustion=exact, individually_unforced_prefix_rows=sorted(unforced),
                           ranked_candidates=candidates,
                           rows=[dict(row=x, supplied_sightings=used[x], hidden_sightings=hidden[x],
                                      suffix_only=used[x] == 0 and hidden[x] > 0,
                                      individually_unforced=x in unforced, answer_free_rank=ranked.index(x)+1)
                                 for x in involved],
                           triggers_repair=len(candidates) == 2,
                           reachable=any(row["reachable_pairs"] for row in witnesses))
    reached = sum(row["reachable"] for row in cases.values())
    return checkpoint("Stage 0 diagnosis", "PASS" if reached >= 2 else "STOP", reached=reached, cases=cases)
