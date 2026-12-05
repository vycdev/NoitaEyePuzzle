"""Bounded exact decision of anonymous one-letter dictionary coverage, with proof replay."""

import argparse
from collections import Counter, defaultdict
import hashlib
from itertools import permutations, product
import json
from pathlib import Path
from time import perf_counter, process_time

from anchors import candidates, compatible, independent_candidates, independent_compatible, indices
from audit import seeded, source, word_slices
from power import BULK, hash_file, protocol_hash, read, save


OUT = BULK.parents[1] / "results/work/W409"
HEADER = "### Follow-up 9 — Try an exact unanchored one-letter coverage decision"
CPU_CAP = 12
REPLAY_CAP = 20
NODE_CAP = 40_000
STAGE = "global"


class Limit(Exception):
    pass


def threshold(total, wins):
    return (20 * wins - 3 * total) // 20 + 1 if total and 20 * wins >= 7 * total else None


def build():
    frozen = protocol_hash(HEADER)
    views, names, prior = read("allograph_views"), read("allograph_answers"), read("power_answers")
    lexical_report = json.loads((OUT / "lexical.json").read_bytes())
    lexical = {(row["edition"], row["packet"], row["arm"]): row for row in lexical_report["rows"]}
    groups, truths = {edition: {} for edition in ("EN", "FI")}, {}
    for ticket, (edition, packet, arm) in names["lookup"].items():
        mapping = prior["editions"][edition]["packets"][packet]["naming"]
        tags = sorted(label for tag, label in mapping.items() if len(tag) > 1)
        words = Counter(tuple(word) for body in views[ticket][6:12] for word in word_slices(body)
                        if any(label in tags for label in word))
        witness = lexical[edition, packet, arm]
        total, wins = witness["marked_words"], witness["two_letter_hits"]
        assert sum(words.values()) == total
        groups[edition][ticket] = {"tags": tags, "words": list(words.items()), "target": threshold(total, wins)}
        truths[ticket] = {"edition": edition, "packet": packet, "arm": arm, "total": total, "pair_hits": wins}
    for edition, bank in groups.items():
        book, _ = source(edition)
        vocabulary = sorted({word for runo in range(1, 17) for word in book[runo]})
        save(f"{STAGE}_{edition}_views", {"vocabulary": vocabulary, "cases": bank})
    save(f"{STAGE}_answers", {"lookup": truths, "protocol_sha256": frozen})


def compile_case(raw_case, vocabulary):
    tags = set(raw_case["tags"])
    words = [tuple(word) for word, _ in raw_case["words"]]
    weights = [n for _, n in raw_case["words"]]
    by_length = defaultdict(list)
    for word in vocabulary:
        by_length[len(word)].append(word)
    ordinary = {label for word in words for label in word} - tags
    maps = [candidates(word, tags, by_length[len(word)]) for word in words]
    letter_bits = {letter: 1 << i for i, letter in enumerate(sorted(set("".join(vocabulary))))}
    for word, mappings in zip(words, maps):
        independent = independent_candidates(word, tags, by_length[len(word)])
        assert {tuple(mapping[label] for label in dict.fromkeys(word)) for mapping in mappings} == independent
    conflicts = [set() for _ in words]
    for i, left in enumerate(maps):
        if not left:
            continue
        for j in range(i + 1, len(maps)):
            if maps[j] and not compatible(left, maps[j], ordinary, letter_bits):
                assert not independent_compatible(left, maps[j], ordinary)
                conflicts[i].add(j)
                conflicts[j].add(i)
    return words, weights, maps, ordinary, conflicts


def partition_conflicts(weights, conflicts):
    groups = []
    order = sorted(range(len(weights)), key=lambda i: (-weights[i], -len(conflicts[i]), i))
    for i in order:
        for clique in groups:
            if all(j in conflicts[i] for j in clique):
                clique.append(i)
                break
        else:
            groups.append([i])
    assert sorted(i for group in groups for i in group) == list(range(len(weights)))
    assert all(j in conflicts[i] for group in groups for i in group for j in group if j != i)
    return groups


def compile_masks(choices, ordinary):
    restrictions, forbidden, label_sets = [], [], []
    for possible in choices:
        signed = defaultdict(int)
        occupied = defaultdict(int)
        for i, mapping in enumerate(possible):
            mask = 1 << i
            for label, char in mapping.items():
                signed[label, char] |= mask
                if label in ordinary:
                    occupied[char] |= mask
        restrictions.append(signed)
        forbidden.append(occupied)
        label_sets.append(set(possible[0]) if possible else set())
    return restrictions, forbidden, label_sets


def find(raw_case, compiled, groups, cpu_cap=CPU_CAP, nodes_cap=NODE_CAP):
    _, weights, choices, ordinary, _ = compiled
    restrictions, forbidden, variables = compile_masks(choices, ordinary)
    initial = {i: (1 << len(cands)) - 1 for i, cands in enumerate(choices) if cands}
    proof = []
    visited = 0
    start = process_time()

    def walk(live, binding, needed):
        nonlocal visited
        visited += 1
        if visited > nodes_cap or process_time() - start >= cpu_cap:
            raise Limit
        active = {}
        for i, mask in live.items():
            if variables[i].issubset(binding):
                needed -= weights[i]
            else:
                active[i] = mask
        if needed <= 0:
            return binding
        available = sum(max((weights[i] for i in clique if i in active), default=0) for clique in groups)
        if available < needed:
            proof.append(-1)
            return None
        point = min(active, key=lambda i: (bin(active[i]).count("1"), -weights[i], i))
        proof.append(point)
        remainder = {i: mask for i, mask in active.items() if i != point}
        for index in indices(active[point]):
            proposal = choices[point][index]
            added = [(label, value) for label, value in proposal.items() if label not in binding]
            masks = {}
            for i, mask in remainder.items():
                for label, value in added:
                    if label in variables[i]:
                        mask &= restrictions[i][label, value]
                    elif label in ordinary:
                        mask &= ~forbidden[i][value]
                    if not mask:
                        break
                if mask:
                    masks[i] = mask
            witness = walk(masks, {**binding, **proposal}, needed - weights[point])
            if witness is not None:
                return witness
        return walk(remainder, binding, needed)

    try:
        answer = walk(initial, {}, raw_case["target"])
        status = "exists" if answer is not None else "absent"
    except Limit:
        answer, status = None, "cap"
    result = {"status": status, "nodes": visited, "seconds": process_time() - start}
    if status == "absent":
        result["proof"] = proof
    elif status == "exists":
        result["witness"] = answer
    return result


def matches_binding(proposal, binding, used, ordinary):
    for label, char in proposal.items():
        anchor = binding.get(label)
        if anchor is not None and anchor != char:
            return False
        if label in ordinary and char in used and used[char] != label:
            return False
    return True


def verify_exists(compiled, target, certificate):
    words, weights, choices, ordinary, _ = compiled
    witness = {int(label): char for label, char in certificate.items()}
    inserted = [char for label, char in witness.items() if label in ordinary]
    assert len(inserted) == len(set(inserted))
    actual = 0
    for word, weight, dictionary in zip(words, weights, choices):
        if all(label in witness for label in word):
            rebuilt = {label: witness[label] for label in word}
            if rebuilt in dictionary:
                actual += weight
    assert actual >= target
    return actual


def verify_absent(compiled, target, cover, proof, cpu_cap=REPLAY_CAP):
    _, weights, choices, ordinary, conflicts = compiled
    assert sorted(i for clique in cover for i in clique) == list(range(len(weights)))
    assert all(b in conflicts[a] for clique in cover for a in clique for b in clique if a != b)
    start = process_time()
    count = 0
    lines = iter(proof)

    def visit(live, assigned, left):
        nonlocal count
        count += 1
        if process_time() - start >= cpu_cap:
            raise Limit
        ready = {}
        for i, remaining in live.items():
            if remaining[0].keys() <= assigned.keys():
                left -= weights[i]
            else:
                ready[i] = remaining
        assert left > 0
        cell = next(lines)
        if cell == -1:
            bound = sum(max((weights[i] for i in clique if i in ready), default=0) for clique in cover)
            assert bound < left
            return
        assert cell in ready
        selected = ready.pop(cell)
        for candidate in selected:
            extended = dict(assigned)
            extended.update(candidate)
            occupied = {char: label for label, char in extended.items() if label in ordinary}
            assert len(occupied) == sum(label in ordinary for label in extended)
            updated = {}
            for i, pool in ready.items():
                allowed = [assignment for assignment in pool if matches_binding(assignment, extended, occupied, ordinary)]
                if allowed:
                    updated[i] = allowed
            visit(updated, extended, left - weights[cell])
        visit(ready, assigned, left)

    visit({i: pool for i, pool in enumerate(choices) if pool}, {}, target)
    assert next(lines, None) is None and count == len(proof)
    return count, process_time() - start


def solve(edition):
    bank = read(f"{STAGE}_{edition}_views")
    out = {}
    stage_start = perf_counter()
    for key, case in bank["cases"].items():
        if case["target"] is None:
            record = {"status": "coverage_floor", "nodes": 0, "seconds": 0}
        else:
            compiled = compile_case(case, bank["vocabulary"])
            cover = partition_conflicts(compiled[1], compiled[-1])
            record = find(case, compiled, cover)
            record["cover"] = cover
            print(f"{edition} {key} {record['status']} {record['nodes']} nodes {record['seconds']:.3f}s", flush=True)
        out[key] = record
    checksum = save(f"{STAGE}_{edition}_scores", out)
    save(f"{STAGE}_{edition}_seal", {"views_sha256": hash_file(BULK / f"{STAGE}_{edition}_views.json"),
                                      "scores_sha256": checksum, "code_sha256": hash_file(Path(__file__)),
                                      "total_seconds": perf_counter() - stage_start})


def tiny():
    draw = seeded(STAGE, "tiny")
    alphabet = "ABC"
    forms = ["".join(chars) for width in (3, 4) for chars in product(alphabet, repeat=width)]
    attempts, outcomes = 0, Counter()
    for case_number in range(64):
        vocab = [word for word in forms if draw.randrange(3) == 0]
        specs = [(0, 1, 3), (0, 1, 2, 4), (0, 2, 1, 3), (3, 1, 0), (3, 2, 4), (4, 0, 3)]
        words = draw.sample(specs, draw.randrange(3, len(specs) + 1))
        weights = [draw.randrange(1, 5) for _ in words]
        total = sum(weights)
        target = draw.randrange(1, total + 1)
        block = {"tags": (3, 4), "words": list(zip(words, weights)), "target": target}
        exact = 0
        for letters in product(permutations(alphabet), product(alphabet, repeat=2)):
            assignment = letters[0] + letters[1]
            matched = sum(weight for word, weight in zip(words, weights)
                          if "".join(assignment[label] for label in word) in vocab)
            exact = max(exact, matched)
            attempts += 1
        compiled = compile_case(block, vocab)
        cover = partition_conflicts(compiled[1], compiled[-1])
        prediction = find(block, compiled, cover)
        expected = "exists" if exact >= target else "absent"
        assert prediction["status"] == expected, case_number
        if expected == "exists":
            verify_exists(compiled, target, prediction["witness"])
        else:
            verify_absent(compiled, target, cover, prediction["proof"])
        outcomes[expected] += 1
        for wins in range(total + 1):
            goal = threshold(total, wins)
            preferred = 20 * wins >= 7 * total and 20 * (wins - exact) >= 3 * total
            assert preferred == (goal is not None and exact < goal)
    assert all(outcomes[mode] for mode in ("exists", "absent"))
    return {"fixtures": 64, "full_mappings": attempts, "outcomes": outcomes}


def audit():
    start = perf_counter()
    fixtures = tiny()
    annotations = read(f"{STAGE}_answers")
    protocol = protocol_hash(HEADER)
    assert annotations["protocol_sha256"] == protocol
    seals, rows = {}, []
    for edition in ("EN", "FI"):
        bank = read(f"{STAGE}_{edition}_views")
        scores = read(f"{STAGE}_{edition}_scores")
        seal = read(f"{STAGE}_{edition}_seal")
        assert seal["views_sha256"] == hash_file(BULK / f"{STAGE}_{edition}_views.json")
        assert seal["scores_sha256"] == hash_file(BULK / f"{STAGE}_{edition}_scores.json")
        assert seal["code_sha256"] == hash_file(Path(__file__))
        seals[edition] = seal
        for ticket, case in bank["cases"].items():
            truth = annotations["lookup"][ticket]
            goal = threshold(truth["total"], truth["pair_hits"])
            assert goal == case["target"]
            candidate = scores[ticket]
            status = candidate["status"]
            row = {**truth, "ticket": ticket, "target": goal, "nodes": candidate["nodes"], "solve_cpu": candidate["seconds"]}
            if status in ("absent", "exists"):
                compiled = compile_case(case, bank["vocabulary"])
                if status == "exists":
                    row["verified_one_letter_coverage"] = verify_exists(compiled, goal, candidate["witness"])
                else:
                    try:
                        length, elapsed = verify_absent(compiled, goal, candidate["cover"], candidate["proof"])
                        row["proof_nodes"] = length
                        row["replay_cpu"] = elapsed
                        row["proof_sha256"] = hashlib.sha256(json.dumps(candidate["proof"]).encode()).hexdigest()
                    except Limit:
                        status = "audit_cap"
            elif status == "coverage_floor":
                assert goal is None
            else:
                assert status == "cap"
            row["status"] = status
            rows.append(row)
            if status != "coverage_floor":
                print(f"{edition} {ticket} {status} {row.get('proof_nodes', '')}", flush=True)
    summary = {f"{edition}-{arm}": Counter(row["status"] for row in rows if (row["edition"], row["arm"]) == (edition, arm))
               for edition, arm in product(("EN", "FI"), ("compressed", "allograph"))}
    print(dict(summary))
    report = {"protocol_sha256": protocol, "seals": seals, "fixtures": fixtures, "summary": summary, "rows": rows,
              "answers_sha256": hash_file(BULK / f"{STAGE}_answers.json"), "audit_seconds": perf_counter() - start}
    (OUT / "global.json").write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("stage", choices=("build", "EN", "FI", "audit"))
    command = arguments.parse_args().stage
    if command == "build":
        build()
    elif command == "audit":
        audit()
    else:
        solve(command)
