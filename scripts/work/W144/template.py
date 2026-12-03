"""Use late-rune natural opening trees with the historical source generator."""

import argparse
import ast
from collections import defaultdict
import itertools
import math
import random
import re
import secrets
import time

from packets import (
    ALPHABETS, BOOK_NUMBERS, BULK, LENGTHS, ROOT, WindowDraws, disclose, dump, encode_source,
    fibre, hidden_names, historical, load, pin, read_book, shuffle_menu,
)
from verify import materialized_verify


OUT = BULK / "source"


def source_helpers():
    original = ast.parse((ROOT / "scripts/ring_plaintext_identifiability_20261027.py").read_text(encoding="utf-8"))
    prefix, = (ast.literal_eval(node.value) for node in original.body
               if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
               and node.targets[0].id == "PREFIX")
    environment = dict(itertools=itertools, defaultdict=defaultdict, math=math, LENGTHS=LENGTHS, PREFIX=prefix)
    for path, names in (
        ("scripts/anomaly_scan_20261025.py", {"lcp", "source_packet"}),
        ("scripts/near_class_recovery_gate_20261025.py", {"source", "pairs"}),
    ):
        tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
        wanted = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
        assert {node.name for node in wanted} == names
        exec(compile(ast.Module(body=wanted, type_ignores=[]), path, "exec"), environment)
    return environment


def natural_late_tree(runes):
    source = " ".join(runes)
    starts = []
    offset = 0
    for rune in runes:
        starts.extend(offset + match.start() for match in re.finditer(r"(?<!\S)\S", rune)
                      if match.start() + 700 <= len(rune))
        offset += len(rune) + 1
    branches = {}
    for width in (5, 9, 20, 24):
        groups = defaultdict(list)
        for start in starts:
            groups[source[start:start + width]].append(start)
        branches[width] = groups
    triples = {
        width: {prefix: ps for prefix, ps in branches[width].items()
                if len({source[p + width] for p in ps}) >= 3}
        for width in (20, 24)
    }
    candidates = []
    for long_b in triples[20]:
        branch9 = [p for p in branches[9][long_b[:9]] if source[p + 9] != long_b[9]]
        branch5 = [p for p in branches[5][long_b[:5]] if source[p + 5] != long_b[5]]
        matches = [a for a in triples[24] if a[:2] == long_b[:2] and a[2] != long_b[2]]
        if matches and branch9 and len({source[p + 5] for p in branch5}) >= 2:
            candidates.append(dict(b20=long_b, a24=matches, b9=branch9, b5=branch5))
    return source, dict(at20=triples[20], at24=triples[24], candidates=candidates), len(starts)


def preflight():
    stats = {}
    for language in ALPHABETS:
        _, runes = read_book(language)
        _, tree, starts = natural_late_tree(runes)
        stats[language] = dict(
            word_starts=starts, triples20=len(tree["at20"]), triples24=len(tree["at24"]),
            roots=len(tree["candidates"]), paired_roots=sum(len(c["a24"]) for c in tree["candidates"]),
        )
    OUT.mkdir(exist_ok=True)
    dump(OUT / "preflight.json", stats)
    print(stats)


def copied_openings(windows, alphabet, pair_prefixes):
    pair_depth = dict(zip(itertools.combinations(range(len(windows)), 2), pair_prefixes))
    prefixes = [[] for _ in windows]
    live = [list(range(len(windows)))]
    for time_index in range(max(pair_prefixes) + 1):
        next_live = []
        for parent in live:
            children = []
            for body in parent:
                child = next((child for child in children if pair_depth[(child[0], body)] > time_index), None)
                if child is None:
                    children.append([body])
                else:
                    child.append(body)
            used = set()
            for child in children:
                preferred = windows[child[0]][time_index]
                chosen = preferred if preferred not in used else next(letter for letter in alphabet if letter not in used)
                used.add(chosen)
                for body in child:
                    prefixes[body].append(chosen)
                if len(child) > 1:
                    next_live.append(child)
        live = next_live
    assert not live
    return ["".join(prefix) for prefix in prefixes]


def edit_shared(text, alphabet, rng):
    limit = math.exp(-13.2)
    product, events = 1.0, -1
    while product > limit:
        product *= rng.random()
        events += 1
    result = list(text)
    for _ in range(events):
        position = rng.randrange(130)
        alternatives = alphabet.replace(result[position], "")
        result[position] = rng.choice(alternatives)
    return "".join(result)


def natural_pairs(source_gen, encoder):
    language = "EN"
    number = BOOK_NUMBERS[language]
    alpha = ALPHABETS[language]
    _, test = read_book(language)
    text, tree, _ = natural_late_tree(test)
    assert len(tree["candidates"]) == load(OUT / "preflight.json")[language]["roots"]
    source_rng = random.Random(14440000 + number)
    key_rng = random.Random(14450000 + number)
    spec = dict(text=text, alphabet=alpha, tree=tree)
    for index in range(1, 5):
        clone = random.Random()
        clone.setstate(source_rng.getstate())
        natural = source_gen["source_packet"](text, alpha, tree, clone)
        edited = source_gen["source"](spec, source_rng)
        physical_key = encoder["single83"](key_rng, len(alpha))
        shared = dict(
            id=f"natural{index}", language=language, physical_key=physical_key,
            offsets=natural["positions"],
        )
        for variant, rows in (("independent", natural["plaintext"]), ("edited", edited)):
            yield dict(shared, variant=variant, texts=["".join(alpha[i] for i in row) for row in rows])


def stress_triples(source_gen, encoder):
    for language, number in BOOK_NUMBERS.items():
        _, test = read_book(language)
        alpha = ALPHABETS[language]
        sampler = WindowDraws(test)
        draws_rng = random.Random(14470000 + number)
        key_rng = random.Random(14480000 + number)
        edit_rng = random.Random(14490000 + number)
        for index in range(1, 5):
            windows, offsets = zip(*(sampler.draw(width, draws_rng) for width in LENGTHS))
            template, tail_offset = sampler.draw(160, draws_rng)
            heads = copied_openings(windows, alpha, source_gen["PREFIX"])
            physical_key = encoder["single83"](key_rng, len(alpha))
            shared = dict(
                id=f"stress{language}{index}", language=language, physical_key=physical_key,
                offsets=[*offsets, tail_offset],
            )
            edited = [edit_shared(template, alpha, edit_rng) for _ in heads]
            yield dict(shared, variant="independent", texts=[h + w[len(h):] for h, w in zip(heads, windows)])
            yield dict(shared, variant="shared", texts=[(h + template)[:n] for h, n in zip(heads, LENGTHS)])
            yield dict(shared, variant="edited", texts=[(h + t)[:n] for h, t, n in zip(heads, edited, LENGTHS)])


def prepare():
    started = time.monotonic()
    source_gen = source_helpers()
    helpers = historical()
    side_seed = secrets.token_bytes(32)
    side_rng = random.Random(int.from_bytes(side_seed, "big"))
    manifest = {}
    for language, alphabet in ALPHABETS.items():
        train, _ = read_book(language)
        manifest[language] = hidden_names(train, alphabet)
    menus = {"primary": [], "oracle": []}
    evaluator = []
    charged = 0.0
    for recipe in itertools.chain(natural_pairs(source_gen, helpers), stress_triples(source_gen, helpers)):
        case = f'{recipe["id"]}-{recipe["variant"]}'
        language = recipe["language"]
        if charged >= 420.0:
            evaluator.append(dict(
                case=case, language=language, construction={"omitted_budget": True},
                source_recipe=recipe["id"], variant=recipe["variant"],
            ))
            continue
        alpha = ALPHABETS[language]
        texts = recipe["texts"]
        plaintext = [[alpha.index(letter) for letter in text] for text in texts]
        assert tuple(map(len, plaintext)) == LENGTHS
        assert source_gen["pairs"](plaintext) == source_gen["PREFIX"]
        key = recipe["physical_key"]
        ring = helpers["ring_key"](key)
        ciphertext = helpers["physical"](key, plaintext)
        assert source_gen["pairs"](ciphertext) == source_gen["PREFIX"]
        assert all(a != b for row in ciphertext for a, b in zip(row, row[1:]))
        inverse = {name: site for site, name in enumerate(ring["lambda_"]) if name >= 0}
        truth = encode_source(texts, alpha, inverse)
        alternatives, construction = fibre(BULK / "fibre", case, ciphertext, ring, truth)
        charged += construction["cpu_seconds"]
        names = manifest[language]
        sites = sorted(inverse.values())
        masked = [site for site in sites if ring["lambda_"][site] in names]
        answer = dict(
            case=case, language=language, physical_key=key, ring=ring, ciphertext=ciphertext,
            truth=truth.hex(), source=texts, offsets=recipe["offsets"], hidden=names,
            menu=alternatives, construction=construction, orders=dict(primary={}, oracle={}),
        )
        answer["construction"]["source_recipe"] = recipe["id"]
        answer["construction"]["variant"] = recipe["variant"]
        materialized_verify(answer, helpers)
        if construction["complete"]:
            vectors = [truth.hex(), *(item["vector"] for item in alternatives)]
            for stage, mapping, withheld in (
                ("primary", disclose(ring, names), names), ("oracle", ring["lambda_"], []),
            ):
                packed, order = shuffle_menu(case, "ring", vectors, language, mapping, withheld, sites, masked, side_rng)
                menus[stage].append(packed)
                answer["orders"][stage]["ring"] = order
        evaluator.append(answer)
        print(case, construction, flush=True)
    path = OUT / "evaluator.json"
    dump(path, dict(cases=evaluator, side_seed=side_seed.hex()))
    for stage, packets in menus.items():
        dump(OUT / f"{stage}.input.json", dict(evaluator_sha256=pin(path)["sha256"], packets=packets))
    dump(OUT / "prepare.json", dict(elapsed_seconds=time.monotonic() - started, native_cpu_seconds=charged))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("preflight", "prepare"))
    {"preflight": preflight, "prepare": prepare}[parser.parse_args().step]()
