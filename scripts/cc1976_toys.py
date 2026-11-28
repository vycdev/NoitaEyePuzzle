"""Compare partial opening constraints with an independent chronological oracle."""

from functools import cache
from itertools import combinations
import json
from math import factorial
import subprocess

from cc1976_run import (
    BINARY, ORDINARY, OUT, SOURCE, WORK, awake, begin, check_witness, checkpoint, command,
    compile_native, environment, frozen_prior, load_case, make_crib, pin, prepare, read, write,
)
from ra1941_practice import CASES
from sf1965_toys import independent, signature, toy


def fixed_space_oracle(case, space):
    """Enumerate legal bank and reset completions by chronological replay."""
    n, a = case["n"], case["a"]
    pull = case["separator_row"]
    reset = tuple(range(n))
    origins = {g: p for p, g in enumerate(case["q"]) if g >= 0}
    banks = [frozenset(b) for b in combinations(reset, a) if space in b and independent(b, n)]
    bank_membership = [sum(1 << j for j, bank in enumerate(banks) if p in bank) for p in reset]
    stream = [(t == 0, g, clue)
              for line, crib in zip(case["ciphertext"], case["crib"], strict=True)
              for t, (g, clue) in enumerate(zip(line, crib, strict=True))]
    observed = sorted({g for _, g, _ in stream})
    representatives, texts = set(), {}
    named_keys = 0

    @cache
    def advance(deck, separator):
        ordinary = deck[1:] + deck[:1]
        return tuple(ordinary[p] for p in pull) if separator else ordinary

    def walk(i, deck, reads, labels, compatible, occupied):
        nonlocal named_keys
        if i == len(stream):
            free_names = a - len(labels)
            unnamed = {}
            orbit = tuple(labels[p] if p in labels else a + unnamed.setdefault(p, len(unnamed))
                          for p in reads)
            texts[orbit] = factorial(free_names) // factorial(free_names - len(unnamed))
            while compatible:
                low = compatible & -compatible
                bank = banks[low.bit_length() - 1]
                compatible ^= low
                key = space, tuple(sorted(bank)), tuple(origins[g] for g in observed)
                assert key not in representatives
                representatives.add(key)
                named_keys += factorial(free_names) * factorial(n - len(origins))
            return
        starts, glyph, clue = stream[i]
        if starts:
            deck = reset
        already = glyph in origins
        candidates = (origins[glyph],) if already else set(reset) - occupied
        for origin in candidates:
            site = deck.index(origin)
            remaining = compatible & bank_membership[site]
            if not remaining or (clue == ORDINARY and site == space):
                continue
            next_labels = labels
            if clue is not None and clue != ORDINARY:
                if site in labels:
                    if labels[site] != clue:
                        continue
                elif clue in labels.values():
                    continue
                else:
                    next_labels = labels | {site: clue}
            origins[glyph] = origin
            walk(i + 1, advance(deck, site == space), reads + (site,), next_labels,
                 remaining, occupied | {origin})
        if not already:
            origins.pop(glyph, None)

    walk(0, reset, (), {space: a - 1}, (1 << len(banks)) - 1, set(origins.values()))
    return representatives, named_keys, texts


def exhaustive(case):
    keys, key_count, texts = set(), 0, {}
    for space in range(case["n"]):
        acquired, count, orbits = fixed_space_oracle(case, space)
        assert keys.isdisjoint(acquired)
        keys.update(acquired)
        key_count += count
        for orbit, mass in orbits.items():
            assert texts.get(orbit, mass) == mass
            texts[orbit] = mass
    return keys, key_count, texts


def count_texts(case, keys):
    fixed = {x for row in case["crib"] for x in row if x is not None and x >= 0} | {case["a"] - 1}
    free = case["a"] - len(fixed)
    texts = {}
    for key in keys:
        new_names = {}
        orbit = tuple(x if x in fixed else case["a"] + new_names.setdefault(x, len(new_names))
                      for row in key["plaintext"] for x in row)
        mass = factorial(free) // factorial(free - len(new_names))
        assert mass == int(key["text_orbit_mass"])
        assert texts.setdefault(orbit, mass) == mass
    return texts


def run_native(binary, paths, end):
    assert awake() < end
    with paths["errors"].open("w") as errors:
        subprocess.run(command(binary, paths, 120, end), check=True,
                       stderr=errors, timeout=min(150, end - awake() + 2))
    status = read(paths["receipt"])
    assert status["exhausted"]
    return status


def compare_full(original, k, label, end):
    legacy = prepare("validation/legacy", label, original)
    modern = prepare("validation/current", label, original)
    prior = run_native(WORK / "sf1965-v1", legacy, end)
    current = run_native(BINARY, modern, end)
    for field in ("status", "nodes", "mechanical_keys", "labelled_keys"):
        assert prior[field] == current[field], (label, field, prior[field], current[field])
    assert pin(legacy["keys"])["sha256"] == pin(modern["keys"])["sha256"]
    paths = set()
    with modern["keys"].open() as stream:
        for line in stream:
            check_witness(original, json.loads(line), paths)
    return dict(k=k, nodes=current["nodes"], status=current["status"],
                mechanical_keys=current["mechanical_keys"], key_pin=pin(modern["keys"]))


def native_toy(case, label, end):
    paths = prepare("validation/partial", label, case)
    status = run_native(BINARY, paths, end)
    keys = [json.loads(line) for line in paths["keys"].read_text().splitlines()]
    trajectories = set()
    for key in keys:
        check_witness(case, key, trajectories)
    signatures = {signature(case, key["q"], key["sites"]) for key in keys}
    assert len(keys) == len(signatures) == status["mechanical_keys"]
    return status, signatures, keys, paths


def wrong_toy_schedule(case, k):
    """Move one space one step in a single already-forked body if available."""
    cipher, crib = case["ciphertext"], case["crib"]
    space = case["a"] - 1
    options = []
    for m, row in enumerate(crib):
        for t, x in enumerate(row[:k]):
            if x != space:
                continue
            for dest in (t - 1, t + 1):
                if not 0 <= dest < k or row[dest] != ORDINARY:
                    continue
                postfork = all(other[:min(t, dest) + 1] != cipher[m][:min(t, dest) + 1]
                               for i, other in enumerate(cipher) if i != m)
                options.append((not postfork, m, t, dest))
    if not options:
        raise ValueError("Toy has no adjacent space move")
    shared, m, t, dest = min(options)
    changed = [row.copy() for row in crib]
    changed[m][t], changed[m][dest] = changed[m][dest], changed[m][t]
    return case | {"crib": changed}, dict(body=m, original=t, moved_to=dest, shared=shared)


def run():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1", 50 * 60)
    compile_native(SOURCE, BINARY)
    data = dict(status="IN_PROGRESS", source=pin(SOURCE), binary=pin(BINARY),
                full_parity={}, toys=[], wrong=[], renamings=[], full_keys={})
    intake = read(OUT / "STAGE0.json")
    data["full_parity"]["EN1"] = compare_full(read(intake["files"]["input"]["path"]), 12, "EN1", end)
    assert data["full_parity"]["EN1"]["key_pin"]["sha256"] == intake["files"]["keys"]["sha256"]

    for trial in range(24):
        assert awake() < end
        seed, original, words, q, sites = toy(trial, "plant")
        a = original["a"]
        if trial < 4:
            k = (0, 2, 5, 5)[trial]
            full = original | {"crib": make_crib(words, k, a, "full", trial)}
            data["full_parity"][str(trial)] = compare_full(full, k, str(trial), end)
        for k in (0, 2, 5):
            for mode in ("space", "half"):
                label = f"{trial:02}-{mode}{k}"
                case = original | {"crib": make_crib(words, k, a, mode, trial)}
                expected, key_count, texts = exhaustive(case)
                status, observed, keys, paths = native_toy(case, label, end)
                assert observed == expected and signature(case, q, sites) in observed, label
                assert key_count == int(status["labelled_keys"]), label
                assert texts == count_texts(case, keys), label
                check_witness(case, dict(q=q, sites=sites, separator_row=case["separator_row"],
                                         plaintext=words), set())
                data["toys"].append(dict(trial=trial, seed=seed, mode=mode, k=k,
                                         mechanical_keys=len(expected), labelled_keys=key_count,
                                         replay_classes=len(texts), texts=sum(texts.values()),
                                         nodes=status["nodes"], wire=pin(paths["wire"]),
                                         keys=pin(paths["keys"])))
                if k == 5 and mode == ("half" if trial % 2 else "space") and trial < 8:
                    mapping = [(x + 1) % (a - 1) for x in range(a - 1)] + [a - 1]
                    renamed = case | {"crib": [[mapping[x] if x is not None and x >= 0 else x
                                                for x in row] for row in case["crib"]]}
                    other, renamed_sig, other_keys, unused = native_toy(renamed, f"{label}-renamed", end)
                    assert observed == renamed_sig
                    assert other["status"] == status["status"]
                    assert other["labelled_keys"] == status["labelled_keys"]
                    assert len(count_texts(renamed, other_keys)) == len(texts)
                    data["renamings"].append(dict(trial=trial, mode=mode, mapping=mapping,
                                                  keys=len(renamed_sig), replay_classes=len(texts)))
        k = min(map(len, words))
        wrong, edit = wrong_toy_schedule(original | {"crib": make_crib(words, k, a, "space", trial)}, k)
        expected, key_count, texts = exhaustive(wrong)
        status, observed, keys, paths = native_toy(wrong, f"{trial:02}-wrong", end)
        assert observed == expected and int(status["labelled_keys"]) == key_count
        assert count_texts(wrong, keys) == texts
        assert signature(original, q, sites) not in observed
        data["wrong"].append(dict(trial=trial, k=k, edit=edit, mechanical_keys=len(expected),
                                  labelled_keys=key_count, replay_classes=len(texts),
                                  nodes=status["nodes"], wire=pin(paths["wire"]), keys=pin(paths["keys"])))
        write(OUT / "STAGE1.json", data)
        print(f"Toy {trial + 1}/24", flush=True)
    for label in CASES:
        case, answer = load_case(frozen_prior(), label, "plant")
        case.update({field: answer[field] for field in ("sites", "q")})
        case["crib"] = make_crib(answer["plaintext"], 24, case["a"], "half", label)
        status, _, keys, paths = native_toy(case, f"{label}-full-key", end)
        assert len(keys) == 1 and keys[0]["plaintext"] == answer["plaintext"]
        data["full_keys"][label] = dict(messages=len(case["ciphertext"]),
                                       characters=sum(map(len, case["ciphertext"])),
                                       nodes=status["nodes"], keys=pin(paths["keys"]))
    data["status"] = "PASS"
    checkpoint("STAGE1", **data)


if __name__ == "__main__":
    environment(WORK / "tmp")
    run()
