#!/usr/bin/env python3
"""Generate fresh evaluator-separated inverse-deck fixtures; never read Eye data."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import secrets

ALPHABETS = {
    "EN27": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ",
    "FI30": "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ",
    "EN31": "ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?",
    "FI34": "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?",
}
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
GROUPS = (("east1", "west1", "east2"), ("east4", "west4", "east5"))
CRIB_LENGTHS = (7, 9, 12, 16)
ANCHORS = ("ONCE UPON A TIME", "OLIPA KERRAN PIENI", "ONCE UPON A TIME", "OLIPA KERRAN PIENI")


def encode(text, alphabet, book, offset):
    deck = list(book)
    output = []
    for char in text:
        cut = (alphabet.index(char) + offset) % 83
        output.append(deck[cut])
        rotated = deck[cut:] + deck[:cut]
        shuffled = [None] * 83
        for position, card in enumerate(rotated):
            destination = pow(position, -1, 83) if position else 0
            shuffled[destination] = card
        deck = shuffled
    return output


def write(path, obj):
    raw = (json.dumps(obj, ensure_ascii=True, indent=2, sort_keys=True) + "\n").encode("ascii")
    path.write_bytes(raw)
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", help="Reproduction only, publish after sealed evaluation.")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    seed = args.seed if args.seed is not None else secrets.token_hex(32)
    rng = random.Random(int(seed, 16))
    packet = {"schema": "inverse_frontier_gate_inputs_v1", "cases": []}
    answers = {"schema": "inverse_frontier_gate_answers_v1", "seed_hex": seed, "cases": []}
    for index, (aid, alphabet) in enumerate(ALPHABETS.items()):
        book = list(range(83))
        rng.shuffle(book)
        offset = rng.randrange(1, 84 - len(alphabet))
        crib = ANCHORS[index][:CRIB_LENGTHS[index]]
        assert len(crib) == CRIB_LENGTHS[index] and set(crib) <= set(alphabet)
        plaintext = {name: "".join(rng.choice(alphabet) for _ in range(length - 1))
                     for name, length in zip(NAMES, LENGTHS)}
        common24 = crib + plaintext["east1"][len(crib):24]
        common20 = plaintext["east4"][:20]
        for group, prefix in zip(GROUPS, (common24, common20)):
            for name in group:
                plaintext[name] = prefix + plaintext[name][len(prefix):]
        messages = {}
        for name in NAMES:
            cipher = encode(plaintext[name], alphabet, book, offset)
            assert all(a != b for a, b in zip(cipher, cipher[1:]))
            # Metadata is unused by the cipher. Avoid an accidental wire repeat.
            metadata = rng.choice([x for x in range(83) if x != cipher[0]])
            messages[name] = [metadata] + cipher
        case_id = "GATE21-%02d" % (index + 1)
        packet["cases"].append({"id": case_id, "inventory_id": aid, "messages": messages,
                                "crib": {"group": "G24", "text": crib, "canonical_start": 1}})
        answers["cases"].append({"id": case_id, "inventory_id": aid, "B": book, "v": offset,
                                 "plaintext": plaintext,
                                 "observed_labels": len(set(c for msg in messages.values() for c in msg[1:])),
                                 "initial_book_affine": all((book[i] - book[0]) % 83 == i * ((book[1] - book[0]) % 83) % 83 for i in range(83))})
    manifest = {"INPUT_PACKET.json": write(args.out / "INPUT_PACKET.json", packet),
                "ANSWERS.json": write(args.out / "ANSWERS.json", answers),
                "generator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "seed_commitment_sha256": hashlib.sha256(seed.encode("ascii")).hexdigest(),
                "canonical_reads": 0, "resamples": 0, "cases": 4,
                "separation": "Answers outside solver worktree; no OS-enforced-blinding claim."}
    write(args.out / "MANIFEST.json", manifest)
    print(json.dumps(manifest, sort_keys=True))


if __name__ == "__main__":
    main()
