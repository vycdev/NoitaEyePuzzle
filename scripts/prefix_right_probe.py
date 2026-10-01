"""Finite necessary rank screen for emit / prefix reverse / right rotate.

This does not recover an initial deck. Registered suffix correspondences
are conditional plaintext-action equalities, never inferred cribs.
"""
from __future__ import annotations

from collections import Counter
from itertools import permutations, product
from pathlib import Path
import hashlib
import json
import random

from affine_action_probe import load_contexts

ROOT = Path(__file__).resolve().parents[1]
BOOKS = {"all83": list(range(83)), "ASCII32_uppercase_and_space": [0]+list(range(33, 59))}


def encode(ranks, initial):
    deck, out = list(initial), []
    for i, p in enumerate(ranks):
        assert 0 <= p < len(deck) and (i == 0 or p != 1)
        out.append(deck[p])
        deck[:p+1] = reversed(deck[:p+1])
        deck = deck[-1:]+deck[:-1]
    return out


def decode_positions(cipher, initial):
    """Independent absolute old-slot update, with no coordinate gauge."""
    n = len(initial)
    y = [initial.index(c) for c in range(n)]
    out = []
    for c in cipher:
        p = y[c]
        out.append(p)
        y = [((p-z if z <= p else z)+1) % n for z in y]
        assert sorted(y) == list(range(n)) and y[c] == 1
    return out


def g(q):
    assert q != 1
    return 2 if q == 0 else q


def supports(left, right, repeat, same=False):
    """Exact binary relation supports; both events follow an earlier emit."""
    assert 1 not in left and 1 not in right
    if not left or not right:
        return set(), set()
    if same:
        live = {q for q in left & right if (q == g(q)) == repeat}
        return live, live
    if repeat:
        a = {q for q in left if g(q) in right}
        return a, {g(q) for q in a}
    a = set(left) if len(right) > 1 else {q for q in left if any(t != g(q) for t in right)}
    image = {g(q) for q in left}
    b = set(right) if len(image) > 1 else right-image
    return a, b


def make_problem(cipher, specs, book, prefixes):
    events = [(name, i) for name, seq in cipher.items() for i in range(len(seq))]
    parent = {e: e for e in events}
    def find(e):
        while parent[e] != e:
            parent[e] = parent[parent[e]]
            e = parent[e]
        return e
    def join(a, b):
        a, b = find(a), find(b)
        if a != b:
            parent[max(a, b)] = min(a, b)
    for spec in specs:
        an, ai = spec["reference"]
        bn, bi = spec["other"]
        for k in range(spec["length"]):
            join((an, ai+k), (bn, bi+k))
    if prefixes:
        first = {}
        for name, seq in cipher.items():
            for i in range(len(seq)):
                key = tuple(seq[:i+1])
                if key in first:
                    join(first[key], (name, i))
                else:
                    first[key] = (name, i)
    roots = sorted({find(e) for e in events})
    rid = {r: i for i, r in enumerate(roots)}
    classes = {e: rid[find(e)] for e in events}
    members = [[] for _ in roots]
    domains = [set(book) for _ in roots]
    for e in events:
        v = classes[e]
        members[v].append(list(e))
        if e[1]:
            domains[v].discard(1)
    rows = []
    for name, seq in cipher.items():
        for i in range(2, len(seq)):
            rows.append({"message": name, "indices": [i-1, i],
                         "variables": [classes[name, i-1], classes[name, i]],
                         "cipher_return": seq[i] == seq[i-2]})
    return {"members": members, "initial_domains": [sorted(d) for d in domains],
            "constraints": rows, "prefixes": prefixes,
            "suffix_columns": sum(s["length"] for s in specs)}


def branch_state(problem, choices):
    returns = [r for r in problem["constraints"] if r["cipher_return"]]
    assert len(choices) == len(returns)
    par = list(range(len(problem["members"])))
    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for normal, row in zip(choices, returns):
        if normal:
            a, b = map(find, row["variables"])
            if a != b:
                par[max(a, b)] = min(a, b)
    ids = [find(i) for i in range(len(par))]
    ds = {}
    for i, d in enumerate(problem["initial_domains"]):
        r = ids[i]
        ds[r] = ds.get(r, set(d)) & set(d)
    return returns, ids, ds


def finite_branch(problem, choices):
    returns, ids, ds = branch_state(problem, choices)
    trace = []
    bad = next((r for r in sorted(ds) if not ds[r]), None)
    for j, (normal, row) in enumerate(zip(choices, returns)):
        for side, v in enumerate(row["variables"]):
            r = ids[v]
            keep = ds[r]-{0, 1} if normal else ({0} if side == 0 else {2})
            removed = sorted(ds[r]-keep)
            if removed:
                ds[r] &= keep
                trace.append({"stage": "return_branch", "return": j, "side": side,
                              "root": r, "removed": removed})
            if not ds[r]:
                bad = r
                break
        if bad is not None:
            break
    passes = 0
    while bad is None:
        passes += 1
        changed = False
        for ci, row in enumerate(problem["constraints"]):
            if row["cipher_return"]:
                continue
            a, b = [ids[v] for v in row["variables"]]
            sp = supports(set(ds[a]), set(ds[b]), False, a == b)
            for side, (r, keep) in enumerate(zip((a, b), sp)):
                removed = sorted(ds[r]-keep)
                if removed:
                    ds[r] &= keep
                    trace.append({"stage": "nonreturn", "pass": passes, "row": ci,
                                  "side": side, "root": r, "removed": removed})
                    changed = True
                if not ds[r]:
                    bad = r
                    break
            if bad is not None:
                break
        if not changed:
            break
    serial = [[r, sorted(ds[r])] for r in sorted(ds)]
    result = {"choices": "".join(str(int(v)) for v in choices),
              "choice_meaning": "0: previous rank0/current rank2; 1: equal ranks at least2",
              "outcome": "contradiction" if bad is not None else "incomplete_nonempty_domains",
              "collapsed_variables": len(ds), "passes": passes, "trace": trace,
              "domain_size_counts": dict(sorted(Counter(map(len, ds.values())).items())),
              "singleton_roots": [[r, next(iter(ds[r]))] for r in sorted(ds) if len(ds[r]) == 1],
              "final_domains_sha256": hashlib.sha256(json.dumps(serial, separators=(",", ":")).encode()).hexdigest()}
    if bad is not None:
        result["empty_root"] = bad
    return result, ids, ds


def replay_branch(problem, result):
    choices = [int(x) for x in result["choices"]]
    returns, ids, ds = branch_state(problem, choices)
    application = None
    for red in result["trace"]:
        if red["stage"] == "return_branch":
            row = returns[red["return"]]
            r = ids[row["variables"][red["side"]]]
            keep = ds[r]-{0, 1} if choices[red["return"]] else ({0} if red["side"] == 0 else {2})
        else:
            key = red["pass"], red["row"]
            if key != application:
                row = problem["constraints"][red["row"]]
                a, b = [ids[v] for v in row["variables"]]
                sp = supports(set(ds[a]), set(ds[b]), False, a == b)
                application = key
            r = (a, b)[red["side"]]
            keep = sp[red["side"]]
        assert r == red["root"] and sorted(ds[r]-keep) == red["removed"]
        ds[r] &= keep
    serial = [[r, sorted(ds[r])] for r in sorted(ds)]
    assert hashlib.sha256(json.dumps(serial, separators=(",", ":")).encode()).hexdigest() == result["final_domains_sha256"]
    if result["outcome"] == "contradiction":
        assert not ds[result["empty_root"]]


def capacity_witness(problem, book):
    """A rank-only witness; deliberately supplies no deck or decoded text."""
    nreturns = sum(r["cipher_return"] for r in problem["constraints"])
    result, ids, ds = finite_branch(problem, [1]*nreturns)
    assert result["outcome"] == "incomplete_nonempty_domains"
    active = sorted({ids[v] for row in problem["constraints"] if row["cipher_return"] for v in row["variables"]})
    colors = [q for q in book if q not in (0, 1, 2)]
    assert len(colors) >= len(active)
    value = {r: 0 for r in ds}
    value.update(zip(active, colors))
    ranks = [value[ids[v]] for v in range(len(problem["members"]))]
    assert all(ranks[v] in ds[ids[v]] for v in range(len(ranks)))
    for row in problem["constraints"]:
        a, b = [ranks[v] for v in row["variables"]]
        assert (b == g(a)) == row["cipher_return"]
    return {"status": "satisfies necessary rank relations only; no deck or plaintext",
            "rank_values_by_original_action_class": ranks, "support": sorted(set(ranks)),
            "all_normal_return_branch": True}


def controls(raw, raw_specs):
    words = events = update_cases = 0
    for n in (3, 4, 5):
        for key in permutations(range(n)):
            for p0 in range(n):
                for tail in product([q for q in range(n) if q != 1], repeat=2):
                    ranks = [p0, *tail]
                    cipher = encode(ranks, key)
                    assert decode_positions(cipher, key) == ranks
                    assert cipher[1] != cipher[0] and cipher[2] != cipher[1]
                    assert (cipher[2] == cipher[0]) == (ranks[2] == g(ranks[1]))
                    words += 1
                    events += 3
        for p in range(n):
            physical = list(range(n))
            physical[:p+1] = reversed(physical[:p+1])
            physical = physical[-1:]+physical[:-1]
            for z in range(n):
                assert physical.index(z) == ((p-z if z <= p else z)+1) % n
                update_cases += 1
    binary_cases = 0
    for n in (3, 5):
        allowed = [q for q in range(n) if q != 1]
        subsets = [{q for j, q in enumerate(allowed) if mask >> j & 1} for mask in range(1 << len(allowed))]
        for left, right, repeat, same in product(subsets, subsets, (False, True), (False, True)):
            actual = [set(), set()]
            for q, p in product(left, right):
                if (not same or q == p) and ((p == g(q)) == repeat):
                    actual[0].add(q)
                    actual[1].add(p)
            assert list(supports(left, right, repeat, same)) == actual
            binary_cases += 1
    rng = random.Random(8310701)
    random_events = 0
    for n in (11, 83):
        for _ in range(20):
            key = list(range(n))
            rng.shuffle(key)
            ranks = [rng.randrange(n)]+[rng.choice([q for q in range(n) if q != 1]) for _ in range(179)]
            cipher = encode(ranks, key)
            assert decode_positions(cipher, key) == ranks
            assert all(cipher[i] != cipher[i-1] for i in range(1, len(cipher)))
            assert all((cipher[i] == cipher[i-2]) == (ranks[i] == g(ranks[i-1])) for i in range(2, len(cipher)))
            random_events += len(ranks)
    bodies = {name: seq[1:] for name, seq in raw.items()}
    suffix_specs = [{**s, "length": s["length"]-1} for s in raw_specs]
    plants = []
    for common in (False, True):
        for family, book in BOOKS.items():
            problem = make_problem(bodies, suffix_specs, book, common)
            values = [rng.choice([q for q in d if q != 1]) for d in problem["initial_domains"]]
            by_event = {tuple(e): v for v, members in enumerate(problem["members"]) for e in members}
            late_events = [(name, i-1) for name, i in (raw_specs[12]["reference"],
                           raw_specs[12]["other"], raw_specs[13]["other"])]
            late_classes = [by_event[e] for e in late_events]
            assert len(set(late_classes)) == 3
            late_values = rng.sample([q for q in book if q != 1], 3)
            for v, q in zip(late_classes, late_values):
                values[v] = q
            ranks = {name: [None]*len(seq) for name, seq in bodies.items()}
            for v, members in enumerate(problem["members"]):
                for name, i in members:
                    ranks[name][i] = values[v]
            key = list(range(83))
            rng.shuffle(key)
            keys, cipher = {}, {}
            for name, seq in ranks.items():
                if not common:
                    rng.shuffle(key)
                keys[name] = list(key)
                cipher[name] = encode(seq, key)
                assert decode_positions(cipher[name], key) == seq
            for s in raw_specs:
                an, ai = s["reference"]
                bn, bi = s["other"]
                x = cipher[an][ai-1:ai-1+s["length"]]
                y = cipher[bn][bi-1:bi-1+s["length"]]
                assert all((x[i] == x[j]) == (y[i] == y[j]) for i in range(len(x)) for j in range(len(x)))
            planted_problem = make_problem(cipher, suffix_specs, book, common)
            choices = []
            for row in planted_problem["constraints"]:
                if row["cipher_return"]:
                    name, (a, _) = row["message"], row["indices"]
                    choices.append(int(ranks[name][a] != 0))
            result, ids, ds = finite_branch(planted_problem, choices)
            replay_branch(planted_problem, result)
            assert result["outcome"] == "incomplete_nonempty_domains"
            for v, members in enumerate(planted_problem["members"]):
                assert all(ranks[name][i] in ds[ids[v]] for name, i in members)
            plants.append({"common_reset": common, "rank_family": family,
                           "events": sum(map(len, ranks.values())), "matched_suffix_columns": 191,
                           "all14_cipher_window_patterns_match": True,
                           "late_window_first_actions": late_values,
                           "late_window_first_actions_all_distinct": True,
                           "initial_decks": keys, "plaintext_positions": ranks, "ciphertext": cipher,
                           "true_branch": result["choices"], "true_ranks_retained": True,
                           "control_limit": "True branch is supplied only for calibration; no blind deck-key recovery."})
    return {"seed": 8310701, "literal_exhaustive_rank_words": words,
            "literal_exhaustive_events": events, "literal_slot_updates": update_cases,
            "exhaustive_binary_support_cases": binary_cases, "random_physical_events": random_events,
            "full_nine_message_plants": plants}


def main():
    raw, raw_specs = load_contexts()
    checks = controls(raw, raw_specs)
    cipher = {name: seq[1:] for name, seq in raw.items()}
    specs = [{**s, "length": s["length"]-1} for s in raw_specs]
    audits = []
    for common in (False, True):
        for family, book in BOOKS.items():
            problem = make_problem(cipher, specs if common else [], book, common)
            returns = [r for r in problem["constraints"] if r["cipher_return"]]
            assert len(returns) == 5
            branches = []
            for choices in product((0, 1), repeat=len(returns)):
                result, _, _ = finite_branch(problem, choices)
                replay_branch(problem, result)
                branches.append(result)
            audits.append({"policy": "common_reset_191_registered_suffixes" if common else "independent_resets_no_motifs",
                           "rank_family": family, "allowed_ranks": book,
                           "action_classes": len(problem["members"]), "relations": len(problem["constraints"]),
                           "gap2_return_rows": returns, "branches": branches,
                           "surviving_branches": sum(b["outcome"] != "contradiction" for b in branches),
                           "necessary_rank_capacity_witness": capacity_witness(problem, book)})
    result = {"status": "RIGHT PREFIX-REVERSE NECESSARY RELATIONS PASS; no Eye key or plaintext",
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "marker_policy": "separate; zero-based body indices", "deck_size": 83,
              "frozen_rule": "emit D[p]; reverse positions0..p; cyclic right rotate1",
              "post_emission_selected_slot": 1, "no_repeat_rule": "p1 forbidden after first event; first unrestricted",
              "gap2_law": "c_i=c_(i-2) iff p_i=G(p_(i-1)); G(0)=2,G(q)=q forq>=2",
              "coordinate_gauge": "Initial physical order stays arbitrary; no cyclic/card-zero gauge used.",
              "controls": checks, "audits": audits,
              "limits": ["All branches are necessary rank constraints only; no common deck has been recovered.",
                         "The 191 suffix-action equalities are conditional, not guaranteed plaintext cribs.",
                         "Identical ciphertext prefixes imply identical action ranks only under common reset.",
                         "Known-key planted replay is not blind83 recovery; no Eye unknown-key solver was run."]}
    path = ROOT / "results/prefix_right_probe.json"
    path.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"controls": {k: v for k, v in checks.items() if k != "full_nine_message_plants"},
                      "audits": [{k: a[k] for k in ("policy", "rank_family", "surviving_branches")} for a in audits]}, indent=2))


if __name__ == "__main__":
    main()
