"""Prepare W144's synthetic packets and separate evaluator disclosures."""

import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import secrets
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
BULK = ROOT / "generated/work_W144"
RESULTS = ROOT / "results/work/W144"
sys.path.insert(0, str(ROOT / "scripts/work/W089"))
from paired import BOOK_NUMBERS, LENGTHS, WindowDraws, book_runes, control_invariants, try_decoy


ALPHABETS = {"EN": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ", "FI": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "}
RETOOL = {
    "scripts/near_class_recovery_gate_20261025.py": ("legal", "physical"),
    "scripts/near_class_cycle_view_20261026.py": ("cycle_lengths", "single83"),
    "scripts/lag83_and_progressive_form_20261027.py": ("coordinates",),
    "scripts/ring_coverage_solver_20261027.py": ("ring_key", "ring_legal", "encrypt_ring"),
}
INPUTS = (
    "scripts/ring_plaintext_identifiability_20261027.py",
    "scripts/ring_plaintext_identifiability_20261027.cpp",
    "scripts/work/W089/paired.py",
    "scripts/work/W089/decoys.py",
    "scripts/work/W028/hidden_cuts.py",
    "data/reference_texts/kalevala_manifest.json",
    "data/reference_texts/kalevala_english_pg5186.txt",
    "data/reference_texts/kalevala_finnish_pg7000.txt",
    *RETOOL,
)


def dump(path, contents):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(contents, handle, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        handle.write("\n")


def load(path):
    return json.loads(path.read_bytes())


def pin(path):
    data = path.read_bytes()
    return dict(path=path.relative_to(ROOT).as_posix(), bytes=len(data),
                sha256=hashlib.sha256(data).hexdigest())


def pins(paths):
    return [pin(ROOT / path) for path in paths]


def freeze():
    frozen = pins([
        "notes/work/WORK_W144.md",
        "scripts/work/W144/packets.py",
        "scripts/work/W144/fibre.cpp",
        "scripts/work/W144/score.py",
        "scripts/work/W144/verify.py",
        *INPUTS,
    ])
    dump(BULK / "freeze.json", frozen)


def historical():
    """Borrow only definitions, avoiding the Windows driver and its side effects."""
    namespace = {"itertools": itertools}
    for path, names in RETOOL.items():
        source = ast.parse((ROOT / path).read_text(encoding="utf-8"))
        nodes = [node for node in source.body if isinstance(node, ast.FunctionDef) and node.name in names]
        assert {node.name for node in nodes} == set(names)
        exec(compile(ast.Module(body=nodes, type_ignores=[]), path, "exec"), namespace)
    return namespace


def read_book(language):
    alphabet = ALPHABETS[language]
    runes, _ = book_runes(language)
    source = [" ".join("".join(c if c in alphabet else " " for c in rune).split()) for rune in runes]
    return source[:25], source[25:]


def encoding(alphabet):
    return {letter: i for i, letter in enumerate(alphabet)}


def hidden_names(training, alphabet):
    counts = Counter(itertools.chain.from_iterable(training))
    most_frequent = sorted(alphabet, key=lambda letter: (-counts[letter], letter))[:5]
    return sorted(alphabet.index(letter) for letter in most_frequent)


def bodies(vector):
    start = 0
    for width in LENGTHS:
        yield vector[start:start + width]
        start += width
    assert start == len(vector)


def disclose(ring, hidden):
    return [name if name not in hidden else -1 for name in ring["lambda_"]]


def encode_source(texts, alphabet, inverse):
    names = encoding(alphabet)
    return bytes(inverse[names[letter]] for text in texts for letter in text)


def make_native():
    env = dict(os.environ, TMPDIR=str(BULK / "tmp"))
    executable = BULK / "fibre"
    subprocess.run(
        ["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-pedantic",
         str(HERE / "fibre.cpp"), "-o", str(executable)],
        check=True, env=env, cwd=BULK,
    )
    return executable


def fibre(executable, case_id, ciphertext, ring, planted):
    vectors = [LENGTHS, ring["phi"], ring["bank"], list(itertools.chain.from_iterable(zip(ring["x"], ring["y"])))]
    stdin = str(len(LENGTHS)) + "\n" + "\n".join(" ".join(map(str, row)) for row in [*vectors, *ciphertext])
    packet = BULK / f"{case_id}.ring.in"
    raw = BULK / f"{case_id}.catalogue.txt"
    with packet.open("x", encoding="ascii") as handle:
        handle.write(stdin + "\n")
    started = time.monotonic()
    with packet.open("rb") as left, raw.open("xb") as right:
        subprocess.run([executable], stdin=left, stdout=right, cwd=BULK, check=True)
    with raw.open(encoding="ascii") as handle:
        complete, tested, covered, distinct, cpu = handle.readline().split()
        assert handle.readline().rstrip() == planted.hex()
        menu = []
        previous = ""
        for i, line in enumerate(handle):
            site, first, second, vector = line.split()
            assert vector > previous and vector != planted.hex()
            previous = vector
            if i < 24 and complete == "1":
                menu.append(dict(vector=vector, witness=list(map(int, (site, first, second)))))
    return menu, dict(
        complete=complete == "1", evaluated=int(tested), covered=int(covered), distinct=int(distinct),
        cpu_seconds=float(cpu), elapsed_seconds=time.monotonic() - started, missing=24 - len(menu),
    )


def bigram_vectors(texts, alphabet, inverse, rng):
    vectors, attempts = [], []
    for _ in range(24):
        draws = [try_decoy(list(text), rng) for text in texts]
        decoy = ["".join(tokens) for tokens, _ in draws]
        for original, shuffled in zip(texts, decoy):
            control_invariants(original, shuffled)
        vectors.append(encode_source(decoy, alphabet, inverse).hex())
        attempts.append([attempt for _, attempt in draws])
    return vectors, attempts


def shuffle_menu(case_id, menu_id, vectors, language, mapping, names, sites, masked, rng):
    order = list(range(len(vectors)))
    rng.shuffle(order)
    if not order:
        return None, []
    return dict(
        case=case_id, menu=menu_id, language=language, mapping=mapping, hidden_names=names, sites=sites,
        mask_sites=masked,
        vectors=[vectors[i] for i in order],
    ), order


def prepare():
    for frozen in load(BULK / "freeze.json"):
        assert pin(ROOT / frozen["path"]) == frozen
    started = time.monotonic()
    native = make_native()
    helpers = historical()
    side_seed = secrets.token_bytes(32)
    side_commitment = hashlib.sha256(side_seed).hexdigest()
    side_rng = random.Random(int.from_bytes(side_seed, "big"))
    solver_packets = {stage: [] for stage in ("primary", "wrong", "oracle")}
    evaluator = []
    for language, number in BOOK_NUMBERS.items():
        alpha = ALPHABETS[language]
        training, test = read_book(language)
        hidden = hidden_names(training, alpha)
        windows = WindowDraws(test)
        source_rng = random.Random(14400000 + number)
        key_rng = random.Random(14410000 + number)
        control_rng = random.Random(14420000 + number)
        for case in range(1, 5):
            case_id = f"{language}{case}"
            draws = [windows.draw(width, source_rng) for width in LENGTHS]
            texts, offsets = zip(*draws)
            physical_key = helpers["single83"](key_rng, len(alpha))
            ring = helpers["ring_key"](physical_key)
            sites = [site for site, in_bank in enumerate(ring["bank"]) if in_bank]
            masked = [site for site in sites if ring["lambda_"][site] in hidden]
            inverse = {name: site for site, name in enumerate(ring["lambda_"]) if name >= 0}
            truth = encode_source(texts, alpha, inverse)
            plaintext = [[alpha.index(letter) for letter in body] for body in texts]
            ciphertext = helpers["physical"](physical_key, plaintext)
            assert helpers["ring_legal"](ring)
            assert helpers["encrypt_ring"](ring, list(bodies(truth))) == ciphertext
            assert all(a != b for body in ciphertext for a, b in zip(body, body[1:]))
            menu, construction = fibre(native, case_id, ciphertext, ring, truth)
            alternatives = [row["vector"] for row in menu]
            bigram, attempts = bigram_vectors(texts, alpha, inverse, control_rng)
            spec = {"primary": [], "wrong": [], "oracle": []}
            if construction["complete"]:
                spec["primary"].append(("ring", [truth.hex(), *alternatives]))
                spec["oracle"].append(("ring", [truth.hex(), *alternatives]))
                spec["wrong"].extend((f"wrong{i // 8 + 1}", alternatives[i:i + 8]) for i in (0, 8, 16))
            spec["primary"].append(("bigram", [truth.hex(), *bigram]))
            spec["oracle"].append(("bigram", [truth.hex(), *bigram]))
            orders = {}
            for stage, menus in spec.items():
                mapping = ring["lambda_"] if stage == "oracle" else disclose(ring, hidden)
                names = [] if stage == "oracle" else hidden
                orders[stage] = {}
                for label, vectors in menus:
                    packed, order = shuffle_menu(case_id, label, vectors, language, mapping, names, sites, masked, side_rng)
                    if packed:
                        solver_packets[stage].append(packed)
                        orders[stage][label] = order
            evaluator.append(dict(
                case=case_id, language=language, ring=ring, physical_key=physical_key,
                ciphertext=ciphertext, source=texts, offsets=offsets, attempts=attempts, truth=truth.hex(),
                hidden=hidden, menu=menu, construction=construction, orders=orders,
            ))
            print(case_id, construction, flush=True)
    answers = BULK / "evaluator.json"
    dump(answers, dict(side_seed=side_seed.hex(), cases=evaluator))
    for stage, packets in solver_packets.items():
        dump(BULK / f"{stage}.input.json", dict(
            side_commitment=side_commitment, evaluator_sha256=pin(answers)["sha256"], packets=packets,
        ))
    dump(BULK / "prepare.json", dict(
        executable=pin(native), elapsed_seconds=time.monotonic() - started,
        inputs=[pin(BULK / f"{stage}.input.json") for stage in solver_packets],
        evaluator=pin(answers), side_commitment=side_commitment,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("freeze", "prepare"))
    {"freeze": freeze, "prepare": prepare}[parser.parse_args().step]()
