"""Materialized 1648 score oracle on small and listable practice pools."""

from pathlib import Path
from random import Random

import numpy as np

from fm1577_common import awake, read, write
from ore1638_checks import literal_emit
from ps1648_selector import load_model, profiles, select_pool
from sr1652_panel import reading_hash
from sr1652_rule import candidate_score, select
from sr1652_runtime import RULE
from sr1664_pool import Pool, search
from sr1664_toys import crop_used_toy, literal_sets
from tr1663_toys import toy
from ss1666_pool import MODELS, WORK, NativePool


def large_case(seed):
    rng = Random(seed)
    n = 7
    identity = list(range(n))
    sites = rng.sample(range(n), n)
    key = dict(q=rng.sample(range(n), n), T=[identity.copy() for _ in range(n)])
    text = [[x]*(n+1) for x in range(2, n)]
    crib = [row.copy() for row in text]
    for _ in range(4):
        row = [rng.randrange(n)]
        for _ in range(22):
            choices = [x for x in range(n) if (sites[x]+1) % n != sites[row[-1]]]
            row.append(rng.choice(choices))
        text.append(row)
        crib.append(row[:1]+[None]*(len(row)-1))
    cipher = literal_emit(text, key, sites)
    assert all(all(a != b for a, b in zip(line, line[1:])) for line in cipher)
    return dict(n=n, a=n, sites=sites, names=[], moves=[], ciphertext=cipher, crib=crib), key


def material_scores(pool, crib, table):
    """Return the sorted readings and exact individual scores in the stock addition order."""
    rows = sorted(pool)
    matrices = [np.frombuffer(b"".join(reading[b] for reading in rows), dtype=np.uint8).reshape(
        len(rows), len(known)) for b, known in enumerate(crib)]
    profile = profiles({5: table}, matrices, crib, len(rows))[5]
    total = np.zeros(len(rows), dtype=np.float64)
    for body, known in zip(matrices, crib, strict=True):
        changes = np.any(body != body[0], axis=0)
        for i in range(4, len(known)):
            if known[i] is not None or not changes[i-4:i+1].any():
                continue
            codes = np.zeros(len(rows), dtype=np.int32)
            for j in range(i-4, i+1):
                codes = 27*codes + body[:, j]
            total += table[codes]
    if profile.best is None:
        return [(None, row) for row in rows[:2]], profile
    total /= profile.scored_letters
    order = np.argsort(-total, kind="stable")
    assert profile.best == total[order[0]]
    return [(float(total[i]), rows[i]) for i in order[:2]], profile


def verify_one(index, seed, packet, key, expected, table, stem, repairs=2):
    graph = NativePool(packet, key, awake()+180, repairs).summarize(table, stem.with_suffix(".progress.json"))
    assert graph["status"] == "COMPLETE", (index, graph["status"])
    top, profile = material_scores(expected, packet["crib"], table)
    assert graph["profiles"]["5"]["evidence"] == dict(profile.evidence(), median=None), (index, graph, profile)
    actual = [(s, tuple(map(bytes, c["plaintext"]))) for s, c in zip(graph["top_scores"], graph["top"], strict=True)]
    assert actual == top, (index, actual, top)
    return graph, profile, dict(index=index, seed=seed, repairs=repairs, readings=len(expected),
                                score_profile=graph["profiles"]["5"]["evidence"],
                                top=[dict(score=score, sha256=reading_hash(certificate))
                                     for score, certificate in zip(graph["top_scores"], graph["top"], strict=True)],
                                graph=read(stem.with_suffix(".progress.json")))


def run(output, cutoff):
    directory = WORK / "tmp"
    table = load_model(MODELS / "model_en.ngram.gz")[5]
    prior = read(WORK.parents[1] / "results/tworow770_1663_20261123/TOYS.json")["cases"]
    older = read(WORK.parents[1] / "results/suffixrepair770_1664_20261123/TOYS.json")["cases"]
    tests = []
    for i in range(12):
        if i < 10:
            seed = older[i]["seed"]
            if i < 6:
                packet, key, truth = toy(seed, prior[i]["planted_wrong_rows"])
            elif i < 8:
                packet, key, truth = toy(seed, 2)
            else:
                packet, key, truth = crop_used_toy(seed)
            literal, _, _ = literal_sets(packet, key, tuple(map(bytes, truth)))
            assert [len(group) for group in literal] == older[i]["distinct_readings_at_k"]
            expected = literal[2]
        else:
            seed = 16661000+i
            packet, key = large_case(seed)
            stream = directory / f"toy-{i}.material.bin"
            result = search(packet, key, stream, awake()+180, cap=500_000)
            assert result["status"] == "COMPLETE", result
            count = result["distinct_texts"]
            assert count > 10_000, count
            pool = Pool(stream, packet, key, count)
            expected = {tuple(map(bytes, pool.candidate(j)["plaintext"])) for j in range(count)}
            assert len(expected) == count
        graph, profile, receipt = verify_one(i, seed, packet, key, expected, table, directory / f"toy-{i}")
        tests.append((packet, expected, graph, profile, receipt))
        print(f"Parity case {i}, seed {seed}, {len(expected)} readings", flush=True)

    cases = []
    for i, (packet, expected, graph, profile, receipt) in enumerate(tests):
        refs = [tests[j][3].evidence() for j in range(len(tests))
                if j != i and tests[j][3].best is not None][:2]
        for references in ([], refs):
            stock_pick, _, stock_reason = select_pool(expected, packet["crib"], {5: table}, references, RULE)
            reference_winner = None
            eligible = None
            if len(expected) == 1 or profile.winner is not None:
                text = next(iter(expected)) if len(expected) == 1 else sorted(expected)[profile.winner]
                reference_winner = dict(plaintext=[list(row) for row in text])
                opened = [b for b, known in enumerate(packet["crib"]) if None in known and len(known) > 4]
                eligible = dict(certificate=reference_winner,
                                **candidate_score(table, packet, reference_winner, opened))
            reference = dict(status="COMPLETE",
                             profiles={"5": dict(evidence=profile.evidence(),
                                                 best=reference_winner if profile.winner is not None else None)},
                             absolute=dict(eligible=eligible))
            graph_decision = select(graph, references, RULE, cutoff)
            expected_decision = select(reference, references, RULE, cutoff)
            hash_pick = lambda choice: reading_hash(choice) if choice is not None else None
            assert (hash_pick(graph_decision[0]), *graph_decision[1:]) == (
                hash_pick(expected_decision[0]), *expected_decision[1:]), (i, graph_decision, expected_decision)
            if stock_pick is not None:
                assert tuple(map(bytes, graph_decision[0]["plaintext"])) == stock_pick
            receipt.setdefault("decisions", []).append(dict(references=len(references), stock_reason=stock_reason,
                                                              decision=graph_decision[1],
                                                              branch=graph_decision[2],
                                                              selected=hash_pick(graph_decision[0])))
        cases.append(receipt)
    write(output, dict(status="PASS", cases=cases, materialized_decision_checks=2*len(cases)))
