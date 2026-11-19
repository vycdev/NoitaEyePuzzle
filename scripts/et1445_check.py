"""Check Noita copy constraints against exhaustive seven-card puzzle answers."""
from hashlib import sha256
from itertools import combinations, permutations
import random

from et1445_inputs import encrypt, packet, partition, spread, tie_file, ties_hold
from lb1394_common import load, pin, rows
from pt1436_gate import need


def decode(ciphertext, deck, moves):
    n = len(deck)
    readers = {n * x // len(moves): x for x in range(len(moves))}
    messages = []
    for cards in ciphertext:
        current = deck
        text = []
        for card in cards:
            reader = current.index(card)
            if reader not in readers:
                return None
            x = readers[reader]
            text.append(x)
            current = tuple(current[(s + 1) % n] for s in moves[x])
        messages.append(text)
    return messages


def certificate(key):
    return tuple(key["q"]), tuple(map(tuple, key["plaintext"]))


def compatible(text, mask):
    return all(v == -1 or v == x for row, known in zip(text, mask, strict=True)
               for x, v in zip(row, known, strict=True))


def sample_toy(index):
    rng = random.Random(14457000 + index)
    n, a = 7, 3
    identity = list(range(n))
    for _ in range(200):
        q = rng.sample(identity, n)
        moves = [identity]
        for x in (1, 2):
            choices = [identity]
            readers = [n * k // a for k in range(a)]
            for i, j, k in combinations(identity, 3):
                permutation = identity[:]
                permutation[i], permutation[j], permutation[k] = j, k, i
                if all((permutation[s] + 1) % n != readers[x] for s in readers):
                    choices.append(permutation)
            moves.append(rng.choice(choices))
        text = [[rng.randrange(a) for _ in range(length)] for length in (7, 4)]
        key = dict(q=q, T=moves, plaintext=text)
        ct, _ = encrypt(text, key)
        if len(set(ct[0]) | set(ct[1])) != n:
            continue
        known = [[text[0][0], *([-1]*6)], [-1]*4]
        candidates = {}
        for deck in permutations(identity):
            decoded = decode(ct, deck, moves)
            if decoded is not None and compatible(decoded, known):
                candidates[deck] = decoded
        anchor = (0, 0)
        positions = [(b, t) for b, body in enumerate(text) for t in range(len(body)) if (b, t) != anchor]
        anchored = [(anchor, (b, t)) for b, t in positions if text[b][t] == text[0][0]]
        rng.shuffle(anchored)
        unanchored = [(p, q) for p, q in combinations(positions, 2)
                      if text[p[0]][p[1]] == text[q[0]][q[1]]]
        rng.shuffle(unanchored)
        for anchor_tie in anchored:
            pre_groups = partition([anchor_tie])
            effective = spread(known, pre_groups)
            pre = {q: txt for q, txt in candidates.items() if compatible(txt, effective)}
            if len(pre) < 2 or len(pre) == len(candidates):
                continue
            choices = unanchored if index % 2 else [None]
            for new_tie in choices:
                if new_tie and anchor_tie[1] in new_tie:
                    continue
                groups = partition([anchor_tie, new_tie] if new_tie else [anchor_tie])
                dyn = {q: txt for q, txt in pre.items() if ties_hold(txt, groups)}
                if not dyn or (new_tie and len(dyn) == len(pre)):
                    continue
                pack = dict(ciphertext=ct, crib=effective, language="en")
                return key, groups, pack, {"PRE": pre, "DYN": dyn}
    raise ValueError(f"No informative seven-card toy for seed {index}")


def grade_toy(tag, timing, expected, case, key, groups, run, stream):
    need(timing.get("returncode") == 0 and not timing.get("watchdog"), f"{tag} failed to finish")
    summary = load(run(tag))
    need(summary["status"] == "ALL" and summary["beam_pruned"] == 0,
         f"{tag} did not exhaust its exact search")
    records = [item["witness"] for item in rows(stream(tag, "texts.jsonl"))]
    actual = set()
    for witness in records:
        ct, _ = encrypt(witness["plaintext"], witness)
        need(witness["T"] == key["T"] and ct == case["ciphertext"]
             and compatible(witness["plaintext"], case["crib"])
             and (not groups or ties_hold(witness["plaintext"], groups)), f"{tag} illegal certificate")
        actual.add(certificate(witness))
    expected_set = {(deck, tuple(map(tuple, text))) for deck, text in expected.items()}
    need(actual == expected_set and len(records) == len(actual), f"{tag} certificate set mismatch")
    digest = sha256(repr(sorted(actual)).encode()).hexdigest()
    return dict(certificates=len(actual), expanded=summary["expanded"], certificate_set_sha256=digest,
                branches=pin(stream(tag, "expansions.jsonl")), timing=timing)


def toys(watch, binary, run, stream):
    proofs = {}
    for start in range(0, 24, 6):
        prepared, calls = {}, []
        for index in range(start, start + 6):
            key, groups, case, expected = sample_toy(index)
            for mode in ("PRE", "DYN"):
                tag = f"toy_{index:02}_{mode.lower()}"
                opts = ["--ties", tie_file(tag, groups)] if mode == "DYN" else []
                # Declare moves and leave the seven-card name map unknown.
                inp = packet(tag, case, 15, pinned_key=dict(q=[-1]*7, T=key["T"]),
                             n=7, a=3, width=0)
                calls.append((tag, [binary, inp, run(tag), *opts], 25))
                prepared[tag] = (expected[mode], case, key, groups if mode == "DYN" else [])
        timing = watch.children(calls)
        for tag, args in prepared.items():
            proofs[tag] = grade_toy(tag, timing[tag], *args, run, stream)
        watch.checkpoint("TOY_PROGRESS", completed=len(proofs), intended=48)
    watch.checkpoint("TOY", status="PASS", toy_cases=24, decks_per_case=5040,
                     both_arms_same_constraint_cases=12, dyn_unanchored_reductions=12, results=proofs)
