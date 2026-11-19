"""Exhaustive seven-card comparison of decoded toy certificate sets."""
from hashlib import sha256
from itertools import combinations, permutations
import random

from et1445_check import certificate, compatible, decode
from et1445_inputs import encrypt
from lb1394_common import rows
from pt1436_gate import need
from rl1446_inputs import partial_map, relation_failures

TOY_SEED = 14467000


def sample(index):
    rng = random.Random(TOY_SEED + index)
    n, a = 7, 3
    identity = list(range(n))
    readers = [n * x // a for x in range(a)]
    choices = [[identity]]
    for x in (1, 2):
        legal = [identity]
        for i, j, k in combinations(identity, 3):
            for order in ((j, k, i), (k, i, j)):
                row = identity[:]
                row[i], row[j], row[k] = order
                if all((row[s] + 1) % n != readers[x] for s in readers):
                    legal.append(row)
        choices.append(legal)
    for attempt in range(1, 251):
        deck = rng.sample(identity, n)
        moves = [rng.choice(bank) for bank in choices]
        text = [[rng.randrange(a) for _ in range(6)] for _ in range(2)]
        offset1, offset2 = rng.randrange(1, 4), rng.randrange(1, 4)
        text[1][offset2:offset2+3] = text[0][offset1:offset1+3]
        witness = dict(q=deck, T=moves, plaintext=text)
        ciphertext, _ = encrypt(text, witness)
        if len(set(ciphertext[0]) | set(ciphertext[1])) < n:
            continue
        mask = [[-1]*6 for _ in text]
        if index % 2 == 0:
            mask[0][0] = text[0][0]
        window = dict(id=0, i=0, s=offset1, j=1, t=offset2, n=3)
        table = [partial_map(ciphertext, window)]
        baseline, related = set(), set()
        for q in permutations(identity):
            plain = decode(ciphertext, q, moves)
            if plain is None or not compatible(plain, mask):
                continue
            cert = q, tuple(map(tuple, plain))
            baseline.add(cert)
            # Compare decoded copies directly. The native checker gets only
            # the glyph map and its two starting offsets.
            if plain[0][offset1:offset1+3] == plain[1][offset2:offset2+3]:
                related.add(cert)
        if related and related < baseline:
            return (dict(ciphertext=ciphertext, crib=mask, language="en"), moves,
                    table, baseline, related, attempt)
    raise ValueError(f"No informative seven-card puzzle for seed {TOY_SEED + index}")


def normalize(output):
    return [entry["witness"] for entry in rows(output)]


def grade(text_path, expected, case, moves, chart):
    actual = set()
    records = normalize(text_path)
    for witness in records:
        ct, _ = encrypt(witness["plaintext"], witness)
        need(witness["T"] == moves and ct == case["ciphertext"] and
             compatible(witness["plaintext"], case["crib"]) and not relation_failures(witness, chart),
             "Illegal seven-card proof")
        actual.add(certificate(witness))
    need(actual == expected and len(records) == len(actual), "Seven-card certificate set differs")
    return dict(count=len(actual), sha256=sha256(repr(sorted(actual)).encode()).hexdigest())
