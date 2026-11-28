"""Compare cc1992-v1 with independent toy enumeration and archived key sets."""

from argparse import ArgumentParser
from contextlib import contextmanager
import gzip
from hashlib import sha256
import json

from cc1976_run import make_crib, pattern
from cc1976_toys import count_texts, exhaustive, wrong_toy_schedule
from sf1965_toys import signature, toy
from ss1992_run import (
    BINARY, CAP, OLD, OUT, ROOT, WORK, archived, begin, check_witness, checkpoint,
    environment, execute, pin, prepare, read, verify, write,
)


def toy_oracle(attempt, end):
    cases = []
    plan = [(i, "plant") for i in range(24)]
    plan.extend((i, f"SS1992-oracle-{attempt}") for i in range(12 + (12 if attempt > 1 else 0)))
    write(OUT / "TOY_PLAN.json", dict(attempt=attempt, roster=[
        dict(trial=i, role=role, seed=int.from_bytes(
            sha256(f"BANKCRIB1958/{i}/{role}".encode()).digest()[:8], "big"))
        for i, role in plan]))
    for i, role in plan:
        seed, original, words, q, sites = toy(i, role)
        modes = ("space", "half") if role == "plant" else ("space",)
        tests = [(k, mode, original | {"crib": make_crib(words, k, original["a"], mode, i)})
                 for k in (0, 2, 5) for mode in modes]
        if role == "plant":
            k = min(map(len, words))
            wrong, _ = wrong_toy_schedule(
                original | {"crib": make_crib(words, k, original["a"], "space", i)}, k)
            tests.append((k, "wrong", wrong))
        for k, mode, case in tests:
            tag = f"{role}-{i:02d}-{mode}{k}"
            paths = prepare("toy-oracle", tag, case)
            expected, labelled, texts = exhaustive(case)
            status = execute(paths, 120, end)
            keys = [json.loads(line) for line in paths["keys"].read_text().splitlines()]
            trajectories = set()
            for key in keys:
                check_witness(case, key, trajectories)
            observed = {signature(case, key["q"], key["sites"]) for key in keys}
            assert status["exhausted"] and len(keys) == len(observed) and observed == expected, tag
            assert int(status["labelled_keys"]) == labelled and count_texts(case, keys) == texts, tag
            assert (signature(case, q, sites) in observed) == (mode != "wrong"), tag
            cases.append(dict(trial=i, role=role, seed=seed, k=k, mode=mode, keys=len(keys),
                              labelled_keys=labelled, replay_classes=len(texts), pair=status["opening_pairs"],
                              wire=pin(paths["wire"]), witnesses=pin(paths["keys"])))
        print(f"Toy {role} {i:02d} matched", flush=True)
    return cases


@contextmanager
def witness_stream(receipt):
    pins = receipt["pins"]
    if "compressed_keys" in pins:
        path = ROOT / verify(pins["compressed_keys"])["path"]
        with gzip.open(path, "rb") as stream:
            yield stream
    else:
        with (ROOT / verify(pins["keys"])["path"]).open("rb") as stream:
            yield stream


def witness_classes(case, stream, independent):
    glyphs = sorted({g for row in case["ciphertext"] for g in row})
    digest = sha256()
    signatures, patterns, trajectories = set(), set(), set()
    for line in stream:
        digest.update(line)
        key = json.loads(line)
        if independent:
            check_witness(case, key, trajectories)
        origin = [0] * case["n"]
        for p, glyph in enumerate(key["q"]):
            origin[glyph] = p
        sig = (key["sites"][-1], bytes(sorted(key["sites"])), bytes(origin[g] for g in glyphs))
        assert sig not in signatures
        signatures.add(sig)
        patterns.add(pattern(case, key))
    return signatures, patterns, digest.hexdigest()


def archive_oracle(group, tag, end):
    receipt, archived_paths = archived(group, tag)
    case = read(archived_paths["input"])
    paths = prepare("dev-oracle", f"{group}-{tag}", case, archived_paths)
    status = execute(paths, CAP, end, pairs=True)
    with paths["keys"].open("rb") as stream:
        observed, patterns, digest = witness_classes(case, stream, independent=True)
    with witness_stream(receipt) as stream:
        expected, old_patterns, old_digest = witness_classes(case, stream, independent=False)
    assert old_digest == receipt["pins"]["keys"]["sha256"]
    assert status["exhausted"] and expected == observed and old_patterns == patterns, (group, tag)
    assert len(observed) == status["mechanical_keys"] == receipt["solver"]["mechanical_keys"]
    assert len(patterns) == receipt["replay_classes_observed"]
    # Large raw streams are redundant once their exact sets and digests match.
    witness_pin = pin(paths["keys"])
    if paths["keys"].stat().st_size > 4 * 1024**2:
        paths["keys"].unlink()
    result = dict(solver=status, legal_key_representatives=len(observed), replay_classes=len(patterns),
                  archived_witness_sha256=old_digest, witness_sha256=digest, witness_pin=witness_pin,
                  paths={role: pin(paths[role]) for role in ("input", "wire", "pairs", "receipt")})
    print(f"Archive {group} {tag} matched: {len(observed)} keys, {len(patterns)} replay class(es)", flush=True)
    return result


def run(attempt):
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1_ORACLE")
    if attempt != 1:
        assert not (OUT / "ORACLE.json").exists()
    toys = toy_oracle(attempt, end)
    checkpoint("TOY_ORACLE", status="PASS", checks=len(toys), binary=pin(BINARY), cases=toys)
    panels = [(k, tag) for k in ("K24", "K18") for tag in ("EN1", "FI1")]
    archives = {}
    # A single solver child, so independent checking never competes with more
    # than one worker. The K24/K18 checks precede the first timed pilot.
    for group, tag in panels:
        archives[f"{group}-{tag}"] = archive_oracle(group, tag, end)
    checkpoint("ORACLE", status="PASS", binary=pin(BINARY), toy_checks=len(toys), archives=archives)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("attempt", type=int)
    args = parser.parse_args()
    environment(WORK / "tmp")
    run(args.attempt)
