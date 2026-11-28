"""Draw uniform guarded puzzle supports and prepare matched synthetic controls."""

from hashlib import sha256
import importlib.util
from random import Random

from cs1984_cubes import pattern_key
from el1774_model import universal_no_double
from ft1578_runtime import ROOT, read, verify
from nj1775_model import bank
from ra1941_model import A, IDENTITY, N, derangement, wide
from sb1982_pilot import plant
from sb1982_run import make_packet
from su1981_run import move_support

LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
PR_PATHS = [LANE3 / path for path in (
    "scripts/pr1963_checker.py", "scripts/pr1963_practice.py", "scripts/pr1963_run.py",
    "results/protectedreads_1963_20261128/STAGE3.json")]


def allowed_sites(n, readers):
    readers = set(readers)
    successors = {(p + 1) % n for p in readers}
    assert not readers & successors
    return sorted(set(range(n)) - readers - successors)


def protected_check(cipher, sites, pull):
    # Read the 1963 checker directly, using only our synthetic puzzle bodies.
    spec = importlib.util.spec_from_file_location("pr1963_checker", PR_PATHS[0])
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    components = []
    for depth, children in checker.reference(cipher)[0]:
        members = sorted(body for group in children for body in group)
        if all(len(cipher[body]) >= depth + 3 for body in members):
            components.append(dict(depth=depth, members=members))
    assert not checker.intersections(cipher, components)
    assert set(move_support(pull)) <= set(allowed_sites(len(pull), sites))
    protected = set(sites) | {(r + 1) % len(pull) for r in sites}
    assert all(pull[p] == p for p in protected)
    return len(components)


def encode_guarded(words, seeds, w4=False):
    from fm1577_common import decrypt, encrypt
    from ra1941_practice import adjacent_count, prefix_lengths

    sites = list(bank("no-adjacent", seeds["bank"]))
    rng = Random(seeds["move"])
    reset = rng.sample(range(N), N)
    available = allowed_sites(N, sites)
    assert len(available) == 29
    if w4:
        rows = [IDENTITY] * (A - 1)
        for x in range(1, A - 1):
            for _ in range(1000):
                row = wide(rng, 4)
                if universal_no_double(row, x, sites):
                    rows[x] = row
                    break
            else:
                raise RuntimeError("W4 ordinary row draw exhausted")
        pull = derangement(rng, rng.sample(available, 4))
        rows.append(pull)
    else:
        pull = derangement(rng, rng.sample(available, 16))
        rows = [IDENTITY] * (A - 1) + [pull]
    assert all(universal_no_double(row, x, sites) for x, row in enumerate(rows))
    cipher = encrypt(words, reset, rows, sites)
    assert decrypt(cipher, reset, rows, sites) == words
    assert prefix_lengths(cipher) == prefix_lengths(words)
    assert all(adjacent_count(row) == 0 for row in cipher)
    if w4:
        assert set(move_support(pull)) <= set(available)
        checked_forks = None  # The protected-depth theorem assumes ordinary advance.
    else:
        checked_forks = protected_check(cipher, sites, pull)
    answer = dict(q=reset, separator_row=pull, sites=sites, plaintext=words)
    return cipher, answer, checked_forks


def edit_wrong(original, words, deck, k):
    from cc1976_followup import schedule_tree, wrong_all_bodies

    space = original["a"] - 1
    _, edits = wrong_all_bodies(schedule_tree(original, k),
                               [tuple(x == space for x in row) for row in words],
                               f"gs1989/{deck}")
    assert edits["bodies_edited_in_crib"]
    altered = [row.copy() for row in words]
    for row, (source, dest) in zip(altered, edits["moves"], strict=True):
        row[source], row[dest] = row[dest], row[source]
    return altered


def prepare_case(deck, kind, k, mode, seeds):
    from ra1941_practice import prefix_lengths, shuffle_match

    original, prior = plant(deck, "L1249" if kind == "L1249" else "plant")
    words = prior["plaintext"]
    info = {"origin": "Step 1950 synthetic practice text", "language": deck[:2]}
    if kind in ("L1249", "unguarded"):
        cipher = original["ciphertext"]
        if kind == "unguarded":
            assert set(move_support(prior["separator_row"])) - set(allowed_sites(N, prior["sites"]))
    else:
        arm = "shuffle" if kind == "shuffle" else "W4" if kind == "W4" else deck
        cipher, answer, checked = encode_guarded(words, seeds[arm], w4=kind == "W4")
        info["guard_checker_forks"] = checked
        if kind == "shuffle":
            fixed = [(body, t) for body, row in enumerate(cipher) for t in range(min(k, len(row)))]
            cipher, info["shuffle_attempts"] = shuffle_match(
                cipher, fixed, prefix_lengths(cipher), seeds["shuffle"]["shuffle"])
        elif kind == "wrong":
            words = edit_wrong(original | {"ciphertext": cipher}, words, deck, k)
    packet, truth = make_packet(cipher, words, N, A, 16, k, mode)
    if kind == "plant":
        return packet, truth, normalized_support(answer, k, mode), info
    return packet, None, None, info


def normalized_support(answer, k, mode):
    if mode == "pattern":
        return move_support(pattern_key(answer, k, A - 1)["separator_row"])
    return sorted((p - answer["sites"][-1]) % N for p in move_support(answer["separator_row"]))


def fresh_source(plan, tag):
    from ra1941_practice import parse_body, practice_recipe, tokens

    frame = read(ROOT / verify(plan["framing"])["path"])["framing"]
    recipe = practice_recipe([tuple(row) for row in frame["opening_pairs"]], frame["opening_tree"])
    recipe["A"] = A
    book = ROOT / verify(plan["books"][tag])["path"]
    body = parse_body(book.read_text(encoding="utf-8-sig"))[1]
    assert sha256(body.encode()).hexdigest() == plan["normalized"][tag]
    return recipe["tree_source"](tokens(body[len(body)//4:3*len(body)//4]), plan["seeds"][tag]["source"], "P")
