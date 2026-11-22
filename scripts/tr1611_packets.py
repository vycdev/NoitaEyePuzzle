"""Pinned source geometry and paired update laws for TRIPLERETURN83."""
import ast
from collections import Counter
from functools import cache
from itertools import product
import json
from pathlib import Path
import random
import re
import unicodedata

from tr1611_clauses import edge_ids, export, export_packet, oracle, scan, signatures, summarize

N, A = 83, 27
READERS = tuple(N * i // A for i in range(A))
CUTOFF = 32
L = (98, 102, 117, 101, 136, 123, 118, 119, 113)
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
NODES = [(2, [(0, 1, 2), (3, 4, 5, 6, 7, 8)]), (5, [(3,), (4, 6, 7, 8), (5,)]),
         (9, [(4,), (6, 7, 8)]), (20, [(6,), (7,), (8,)]), (24, [(0,), (1,), (2,)])]
GEOMETRY = Path("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
SOURCE_RECEIPT = GEOMETRY.with_name("SOURCES.json")
SHUFFLE_PREFIXES = (34, 36, 42, 35, 48, 43, 41, 41, 40)
PRIOR_CODE = ("scripts/eg1279_priors.py", "scripts/eg1279_common.py", "scripts/eg1279_generator.py")
LANGUAGES = ("en", "fi")
MAX_SHUFFLE_TRIES = 4096


def read(path):
    return json.loads(Path(path).read_text())


def load_defs(path, names, namespace):
    # Run pure predecessor functions while leaving their historical paths alone.
    nodes = [node for node in ast.parse(Path(path).read_text()).body
             if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), path, "exec"), namespace)


@cache
def recipe():
    from collections import defaultdict
    import types
    geometry = read(GEOMETRY)
    assert tuple(geometry["lengths"]) == L
    assert len(geometry["S3"]["windows"]) == 18 and len(geometry["S3"]["edit_cells"]) == 2
    env = dict(random=random, N=N, A=A, L=L, READERS=READERS, NODES=NODES, collections=types.SimpleNamespace(
        defaultdict=defaultdict), banks=lambda n, a: [n * i // a for i in range(a)],
        geometry=lambda: geometry)
    load_defs(PRIOR_CODE[0], {"wide_local", "wide_legal", "wide_key", "pulls", "key", "opening", "lcp"}, env)
    env["PAIRS"] = [(i, j, env["opening"](i, j)) for i in range(len(L)) for j in range(i+1, len(L))]
    load_defs(PRIOR_CODE[1], {"Union", "partition"}, env)
    load_defs(PRIOR_CODE[2], {"tree_source", "source"}, env)
    return env


def books():
    bodies = {language: [] for language in LANGUAGES}
    for book in read(SOURCE_RECEIPT)["books"]:
        s = unicodedata.normalize("NFKD", Path(book["body"]["path"]).read_text().lower())
        s = "".join(c for c in s if not unicodedata.combining(c))
        text = re.sub("[^a-z]+", " ", s).strip()
        bodies[book["language"]].append((book["id"], [26 if c == " " else ord(c)-97 for c in text]))
    assert all(len(bodies[language]) == 2 for language in LANGUAGES)
    return bodies


def inverse(p):
    out = [0] * len(p)
    for i, x in enumerate(p):
        out[x] = i
    return out


def encrypt(text, reset, pulls, readers):
    ciphertext = []
    for row in text:
        deck, out = reset[:], []
        for letter in row:
            out.append(deck[readers[letter]])
            deck = [deck[src] for src in pulls[letter]]
        ciphertext.append(out)
    return ciphertext


def physical_and_decode(ciphertext, text, reset, pulls, readers, result):
    """Independent old-site -> new-site replay and exact incidence grading."""
    n = len(reset)
    pushes = [inverse(u) for u in pulls]
    reader_index = {r: a for a, r in enumerate(readers)}
    edge_for = {(p, g): e for e, (p, g) in enumerate(
        zip(result["parents"], result["labels"], strict=True)) if e}
    touches = {}
    states = {}
    for body, row in enumerate(ciphertext):
        locations, node = inverse(reset), 0
        for t, glyph in enumerate(row):
            here = tuple(locations)
            assert states.setdefault(node, here) == here, ("shared prefix state mismatch", body, t)
            letter = reader_index[locations[glyph]]
            assert letter == text[body][t], ("ciphertext-driven decode mismatch", body, t)
            assert locations.index(readers[text[body][t]]) == glyph
            new = [pushes[letter][s] for s in locations]
            moved = {g for g, s in enumerate(locations) if new[g] != (s - 1) % n}
            assert len(moved) == sum(src != (site + 1) % n
                                     for site, src in enumerate(pulls[letter]))
            node = edge_for[node, glyph]
            assert touches.setdefault(node, moved) == moved, ("shared edge support mismatch", body, t)
            locations = new
        assert node == result["terminals"][body]
    clauses = result["pairs"] + result["triples"]
    for glyph, nodes, mask, _ in clauses:
        assert all(states[node][glyph] in readers for node in nodes)
        assert any(glyph in touches[e] for e in edge_ids(mask)), ("TRUE KEY VIOLATION", glyph, nodes)
    return len(clauses), touches


def cross_check(cipher, n, readers, cutoff, result, covariance=False):
    original = signatures(result)
    assert original == oracle(cipher, n, readers, cutoff)
    if covariance:
        renamed = [[(n - 1 - g) for g in row] for row in cipher]
        ry = scan(renamed, n, readers, cutoff)
        assert original == {
            (n-1-g, tuple(sorted(tuple(n-1-x for x in sight) for sight in sightings)),
             frozenset(tuple(n-1-x for x in edge) for edge in edges), covered)
            for g, sightings, edges, covered in signatures(ry)}
        shifted = tuple((r + n//2) % n for r in readers)
        assert original == signatures(scan(cipher, n, shifted, cutoff))


def stage_toys():
    # Exhaust every two-row pull key, reset naming and binary five-letter word
    # at n=3, once as a line and once coupled to a word sharing its first letter.
    counts = Counter()
    from itertools import permutations
    n, readers = 3, (0, 1)
    permutations3 = list(map(list, permutations(range(n))))
    for pulls in product(permutations3, repeat=len(readers)):
        for reset in permutations3:
            counts["complete_keys"] += 1
            for row in product(range(len(readers)), repeat=5):
                for text in ([row], [row, (row[0], 1-row[1], row[2], row[3], row[4])]):
                    cipher = encrypt(text, reset, pulls, readers)
                    result = scan(cipher, n, readers, 5)
                    cross_check(cipher, n, readers, 5, result)
                    checked, _ = physical_and_decode(cipher, text, reset, pulls, readers, result)
                    counts["within_packets" if len(text) == 1 else "fork_packets"] += 1
                    counts["key_clause_checks"] += checked
                    counts["subsumed_toys"] += summarize(result)["subsumed"]

    # n=6 has R={0,2}, so depths 0/2/4 give domains {0,2},{2,4},{4,0}.
    # Find deterministic legal witnesses for a line and a genuine fork.
    n, readers = 6, (0, 2)
    words = [w for w in product(range(2), repeat=5) if w[0] == 0]
    reset, pure = list(range(n)), [(j+1) % n for j in range(n)]
    witnesses = {}
    for second in permutations(range(n)):
        pulls = [pure, list(second)]
        if any(pulls[a][r] == readers[a] for a in range(2) for r in readers):
            continue
        for i, row in enumerate(words):
            for other in (None, *words[i+1:]):
                label = "within" if other is None else "fork"
                if label in witnesses:
                    continue
                text = [row] if other is None else [row, other]
                cipher = encrypt(text, reset, pulls, readers)
                result = scan(cipher, n, readers, 8)
                for clause in result["triples"]:
                    glyph, nodes, mask, subsumed = clause
                    depths = [result["depths"][v] for v in nodes]
                    if subsumed or sorted(depths) != [0, 2, 4] or glyph != 0:
                        continue
                    exp = export(result, clause)
                    if other is not None:
                        refs = [(p["body"], p["depth"]) for p in exp["observations"]]
                        b, t = next(p for p in refs if p[1] == 2)
                        c, u = next(p for p in refs if p[1] == 4)
                        if b == c or cipher[b][:t] == cipher[c][:t] or mask.bit_count() >= t+u:
                            continue
                    cross_check(cipher, n, readers, 8, result, covariance=True)
                    checked, touches = physical_and_decode(cipher, text, reset, pulls, readers, result)
                    witness = dict(readers=readers, reset=reset, pulls=pulls, plaintext=text,
                                   ciphertext=cipher, observation_domains=[
                                       sorted((r + t) % n for r in readers) for t in depths],
                                   clause=exp, touched_edges=[e for e in edge_ids(mask) if glyph in touches[e]],
                                   key_clause_checks=checked,
                                   trie=export_packet(result)["edges"])
                    shifted_readers = tuple((r+2) % n for r in readers)
                    shifted_reset = [reset[(j-2) % n] for j in range(n)]
                    shifted_pulls = [[(u[(j-2) % n]+2) % n for j in range(n)] for u in pulls]
                    assert encrypt(text, shifted_reset, shifted_pulls, shifted_readers) == cipher
                    renamed_reset = [n-1-g for g in reset]
                    assert encrypt(text, renamed_reset, pulls, readers) == [[n-1-g for g in c] for c in cipher]
                    witnesses[label] = witness
                    break
            if len(witnesses) == 2:
                break
        if len(witnesses) == 2:
            break

    assert set(witnesses) == {"within", "fork"}
    pure_cipher = encrypt([[0]*7, [0, 1, 0, 1, 0, 1, 0]], reset, [pure]*2, readers)
    pure_result = scan(pure_cipher, n, readers, 8)
    cross_check(pure_cipher, n, readers, 8, pure_result, covariance=True)
    assert summarize(pure_result)["strict_triples"] == summarize(pure_result)["pairs"] == 0
    return dict(counts=counts, witnesses=witnesses, pure_toy=summarize(pure_result))


def check_geometry(cipher):
    assert tuple(map(len, cipher)) == L
    assert all(recipe()["lcp"](cipher[i], cipher[j]) == d for i, j, d in recipe()["PAIRS"])
    assert all(x != y for row in cipher for x, y in zip(row, row[1:]))


def trial_material(corpus, language, i, pilot):
    base = (1611000000 if pilot else 1611100000) + 1000 * LANGUAGES.index(language) + i
    book, body = corpus[language][i % 2]
    text, source = recipe()["source"](body, base, "T")
    reset = list(range(N))
    random.Random(base+10000).shuffle(reset)
    return text, reset, base, book, source


def moves(arm, base):
    if arm == "PURE":
        return [[(j+1) % N for j in range(N)]] * A, []
    seed = base + (20000 if arm == "W4" else 30000)
    if arm == "W4":
        key = recipe()["wide_key"](seed, 4, N, A)
        pulls = list(map(list, recipe()["pulls"](key["T"], N)))
        assert [sum(s != (j+1) % N for j, s in enumerate(u)) for u in pulls] == [0]+[4]*(A-1)
        attempts = key["rejection_attempts"]
    else:
        assert arm == "C0nd"
        _, pulls, meta = recipe()["key"](arm, seed)
        attempts = meta["row_attempts"]
    assert all(sorted(u) == list(range(N)) for u in pulls)
    assert all(u[r] != READERS[a] for a, u in enumerate(pulls) for r in READERS)
    return pulls, attempts


def shuffle(cipher, base):
    rng = random.Random(base+40000)
    rows, attempts = [], []
    for row, prefix in zip(cipher, SHUFFLE_PREFIXES, strict=True):
        suffix = row[prefix:]
        for attempt in range(1, MAX_SHUFFLE_TRIES+1):
            rng.shuffle(suffix)
            candidate = row[:prefix]+suffix
            if candidate != row and all(a != b for a, b in zip(candidate[prefix-1:], suffix)):
                assert Counter(candidate) == Counter(row)
                rows.append(candidate)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError("Frozen opening-preserving shuffle cap")
    check_geometry(rows)
    return rows, attempts
