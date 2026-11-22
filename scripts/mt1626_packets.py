"""Matched synthetic decks and the one permitted public framing for step 1626."""

from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import random
import re
import unicodedata

from mt1626_match import Physical, raw_prefixes, sightings, solve, tiny_graphs, trie, verify

N, A, DEPTH = 83, 27, 32
READERS = tuple(N * a // A for a in range(A))
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
OPENINGS = (
    (2, ((0, 1, 2), (3, 4, 5, 6, 7, 8))),
    (5, ((3,), (4, 6, 7, 8), (5,))),
    (9, ((4,), (6, 7, 8))),
    (20, ((6,), (7,), (8,))),
    (24, ((0,), (1,), (2,))),
)
SHUFFLE_PREFIXES = (34, 36, 42, 35, 48, 43, 41, 41, 40)
MAX_TRIES = 4096
SEEDS = {"PILOT": 1626000000, "CONFIRM": 1626100000}
PAIRS = {"PILOT": 4, "CONFIRM": 12}
WINS = {"PILOT": 3, "CONFIRM": 10}
LANGUAGES = ("en", "fi")
ARMS = ("W4", "FREE", "PURE", "SHUFFLE")
PUBLIC = Path("data/derived/messages.json")
PREDECESSOR = Path("results/compacttouch83_1616_20261122/PROTOCOL.json")
FRAMING = dict(n=N, readers=list(READERS), cutoff=DEPTH, order=list(NAMES), lengths=list(LENGTHS))
SOURCES = {
    "en": (
        ("generated/eg1279/books/en0.txt", "PG:74791", 310816,
         "3e2463487d3b046df1c08d0d2b018b69c0dc0e8e414919ffba260582e4e98ddd"),
        ("generated/eg1279/books/en1.txt", "PG:74793", 169218,
         "bfa1f83eff47af2947538b66e60c92540fa952f40b24799091f5838ae05a83aa"),
    ),
    "fi": (
        ("generated/eg1279/books/fi0.txt", "WS:fi:Italialaisen_tytär", 33765,
         "0bbc488de5eaad1ad16122da33a1a63bd5eba38e77afa04137f0d015fea424a9"),
        ("generated/eg1279/books/fi1.txt", "WS:fi:Japanilainen_kummitusjuttu", 36712,
         "a86d96f59ad6b7c20d893e31162eef4a5fc5a7caa6789d292dce9ce2ac2fc4d2"),
    ),
}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def digest(value):
    return sha256(canonical(value)).hexdigest()


def common_prefix(first, second):
    return next((i for i, (a, b) in enumerate(zip(first, second)) if a != b),
                min(len(first), len(second)))


def opening_pair(i, j):
    return next(depth for depth, children in OPENINGS
                if any(i in group for group in children) and any(j in group for group in children)
                and not any(i in group and j in group for group in children))


def check_frame(cipher):
    assert isinstance(cipher, list) and tuple(map(len, cipher)) == LENGTHS
    for row in cipher:
        assert isinstance(row, list) and all(type(g) is int and 0 <= g < N for g in row)
        assert all(a != b for a, b in zip(row, row[1:]))
    for i in range(len(cipher)):
        for j in range(i + 1, len(cipher)):
            assert common_prefix(cipher[i], cipher[j]) == opening_pair(i, j)


def read_prose():
    corpora = {}
    for language, books in SOURCES.items():
        corpora[language] = []
        for filename, label, size, expected in books:
            assert Path(filename).resolve().is_relative_to(Path.cwd())
            raw = Path(filename).read_bytes()
            assert len(raw) == size and sha256(raw).hexdigest() == expected, filename
            text = unicodedata.normalize("NFKD", raw.decode("utf-8").lower())
            text = re.sub("[^a-z]+", " ", "".join(c for c in text if not unicodedata.combining(c))).strip()
            corpora[language].append((label, [26 if c == " " else ord(c) - 97 for c in text]))
    return corpora


def material(prose, seed):
    """Step 1616's T opening tree at q=3/4, without its S3 copy projection."""
    rng = random.Random(seed)
    longest = max(LENGTHS)
    offsets = [rng.randrange(len(prose) - longest) for _ in LENGTHS]
    words = [prose[start:start + longest] for start in offsets]
    for depth, children in OPENINGS:
        parent = words[children[0][0]]
        used = set()
        for index, child in enumerate(children):
            row = parent[:]
            if index:
                for t in range(depth, longest):
                    if rng.randrange(8) < 6:
                        value = rng.randrange(A - 1)
                        row[t] = value + (value >= row[t])
            if row[depth] in used:
                row[depth] = rng.choice([a for a in range(A) if a not in used])
            used.add(row[depth])
            for b in child:
                words[b] = row
    text = [row[:length] for row, length in zip(words, LENGTHS, strict=True)]
    assert all(common_prefix(text[i], text[j]) == opening_pair(i, j)
               for i in range(len(text)) for j in range(i + 1, len(text)))
    reset = list(range(N))
    random.Random(seed + 10000).shuffle(reset)
    return text, reset, offsets


def pure_row(n):
    return tuple((j + 1) % n for j in range(n))


def legal_row(row, reader, readers):
    return all(row[r] != reader for r in readers)


DERANGEMENTS = tuple(p for p in permutations(range(4)) if all(i != v for i, v in enumerate(p)))


def moves(arm, seed):
    if arm == "PURE":
        return [pure_row(N)] * A, []
    assert arm in ("W4", "FREE")
    rng = random.Random(seed + (20000 if arm == "W4" else 30000))
    pulls, draws = [], []
    for a, r in enumerate(READERS):
        if arm == "W4" and a == 0:
            pulls.append(pure_row(N))
            continue
        for attempt in range(1, MAX_TRIES + 1):
            if arm == "W4":
                # Uniform four-site support and one of its nine derangements.
                row = list(pure_row(N))
                sites = sorted(rng.sample(range(N), 4))
                for i, j in enumerate(rng.choice(DERANGEMENTS)):
                    row[sites[i]] = (sites[j] + 1) % N
            else:
                row = list(range(N))
                rng.shuffle(row)
            if legal_row(row, r, READERS):
                pulls.append(row)
                draws.append(attempt)
                break
        else:
            raise RuntimeError(f"Move rejection limit for {arm}, reader {a}")
    if arm == "W4":
        assert [sum(x != y for x, y in zip(row, pure_row(N))) for row in pulls] == [0] + [4] * (A - 1)
    return pulls, draws


def encrypt(text, reset, pulls, readers):
    cipher = []
    for word in text:
        deck = list(reset)
        emitted = []
        for a in word:
            emitted.append(deck[readers[a]])
            deck = [deck[s] for s in pulls[a]]
        cipher.append(emitted)
    return cipher


def replay(cipher, text, reset, pulls, readers):
    """Ciphertext-driven physical replay using inverse pulls and all emitted sites."""
    n = len(reset)
    assert sorted(reset) == list(range(n)) and len(readers) == len(set(readers)) == len(pulls)
    assert all(sorted(row) == list(range(n)) and legal_row(row, r, readers)
               for row, r in zip(pulls, readers, strict=True))
    ids, _ = raw_prefixes(cipher)
    location = tuple(reset.index(g) for g in range(n))
    pushes = [tuple(row.index(s) for s in range(n)) for row in pulls]
    sites, touches = {}, {}
    for word, row in zip(text, cipher, strict=True):
        state, prefix = location, ()
        for a, glyph in zip(word, row, strict=True):
            assert sites.setdefault(prefix, state) == state
            assert readers.index(state[glyph]) == a
            after = tuple(pushes[a][s] for s in state)
            assert sorted(after) == list(range(n))
            prefix += (glyph,)
            mask = frozenset(g for g, (u, v) in enumerate(zip(state, after)) if v != (u - 1) % n)
            assert len(mask) == sum(s != (j + 1) % n for j, s in enumerate(pulls[a]))
            edge = ids[prefix]
            assert touches.setdefault(edge, mask) == mask
            state = after
        assert sites.setdefault(prefix, state) == state
    return Physical(sites, touches)


def shuffle(parent, seed):
    rng = random.Random(seed + 40000)
    shuffled, tries = [], []
    for row, prefix in zip(parent, SHUFFLE_PREFIXES, strict=True):
        for attempt in range(1, MAX_TRIES + 1):
            suffix = row[prefix:]
            rng.shuffle(suffix)
            candidate = row[:prefix] + suffix
            if candidate != row and all(a != b for a, b in zip(candidate[prefix - 1:], suffix)):
                assert Counter(candidate) == Counter(row)
                shuffled.append(candidate)
                tries.append(attempt)
                break
        else:
            raise RuntimeError("Opening-preserving suffix shuffle rejection limit")
    check_frame(shuffled)
    return shuffled, tries


def evaluate(cipher, n, readers, depth, physical=None):
    proofs, winner = solve(cipher, n, readers, depth)
    result = verify(cipher, n, readers, depth, proofs, winner, physical)
    result["cipher_sha256"] = digest(cipher)
    result["all_matching_certificates_sha256"] = digest(proofs)
    return result


def panel(stage, check):
    corpora = read_prose()
    rows, distributions, wins = [], {}, {}
    for language_id, language in enumerate(LANGUAGES):
        distributions[language] = {arm: [] for arm in ARMS}
        wins[language] = 0
        for index in range(PAIRS[stage]):
            check()
            seed = SEEDS[stage] + 1000 * language_id + index
            book, prose = corpora[language][index % 2]
            text, reset, offsets = material(prose, seed)
            row = dict(language=language, index=index, seed=seed, book=book, prose_offsets=offsets,
                       text_sha256=digest(text), reset_sha256=digest(reset), arms={})
            for arm in ARMS:
                check()
                if arm == "SHUFFLE":
                    cipher, tries = shuffle(w4, seed)
                    physical = None
                else:
                    pulls, tries = moves(arm, seed)
                    cipher = encrypt(text, reset, pulls, READERS)
                    check_frame(cipher)
                    physical = replay(cipher, text, reset, pulls, READERS)
                    if arm == "W4":
                        w4 = cipher
                result = evaluate(cipher, N, READERS, DEPTH, physical)
                winning = result.pop("winning_certificate")
                if arm == "PURE":
                    assert result["score"] == result["empty_domains"] == 0
                    assert not any(physical.touches.values())
                if physical is not None:
                    assert result["true_cuts_checked"] == result["positive_ancestors"]
                    assert result["true_empty_checked"] == result["empty_domains"]
                row["arms"][arm] = dict(**result, winner=winning["ancestor"],
                                        winner_empty_count=len(winning["empty"]),
                                        winner_cut_sizes=[len(winning["subset"]), len(winning["neighbors"])],
                                        winning_sha256=digest(winning), move_or_shuffle_draws=tries,
                                        physical_replay_characters=sum(LENGTHS) if physical else 0)
                distributions[language][arm].append(result["score"])
            wins[language] += row["arms"]["FREE"]["score"] > row["arms"]["W4"]["score"]
            rows.append(row)
    return dict(stage=stage, rows=rows, scores=distributions, strict_wins=wins,
                packet_count=len(rows) * len(ARMS), controls_complete=True,
                gate=all(count >= WINS[stage] for count in wins.values()))


def precheck(check):
    from copy import deepcopy

    graph_count = tiny_graphs(check)
    n, readers = 4, (0, 2)
    legal = [[p for p in permutations(range(n)) if legal_row(p, reader, readers)] for reader in readers]
    physical_count, cut_count, empty_count, pure_count, path_count = 0, 0, 0, 0, 0
    witness = None
    for pulls in product(*legal):
        for reset in (list(range(n)), list(reversed(range(n)))):
            for word in product(range(len(readers)), repeat=4):
                check()
                text = [word, (word[0], 1 - word[1], *word[2:])]
                cipher = encrypt(text, reset, pulls, readers)
                assert all(x != y for row in cipher for x, y in zip(row, row[1:]))
                physical = replay(cipher, text, reset, pulls, readers)
                result = evaluate(cipher, n, readers, DEPTH, physical)
                physical_count += 1
                cut_count += result["true_cuts_checked"]
                empty_count += result["true_empty_checked"]
                path_count += result["true_paths_checked"]
                if all(row == pure_row(n) for row in pulls):
                    assert result["score"] == result["empty_domains"] == 0
                    pure_count += 1
                if witness is None and result["score"] > 0 and not result["winning_certificate"]["empty"]:
                    witness = dict(n=n, readers=readers, reset=reset, pulls=pulls, text=text, cipher=cipher,
                                   stats=result, true_touch_mask=sorted([e, sorted(s)] for e, s in physical.touches.items()))
    assert witness and pure_count and cut_count and empty_count
    cipher = witness["cipher"]
    physical = replay(cipher, witness["text"], witness["reset"], witness["pulls"], readers)
    proofs, winner = solve(cipher, n, readers, DEPTH)
    corruptions = []
    for attribute, value in (("deficit", proofs[winner]["deficit"] + 1), ("neighbors", []),
                             ("empty", [n]), ("pairs", [[0, n]])):
        changed = deepcopy(proofs)
        changed[winner][attribute] = value
        corruptions.append((attribute, changed, winner, physical))
    wrong = Physical(physical.sites, {e: set() for e in physical.touches})
    corruptions += [("winner", proofs, len(proofs) - 1, physical), ("touch mask", proofs, winner, wrong)]
    for label, data, best, truth in corruptions:
        try:
            verify(cipher, n, readers, DEPTH, data, best, truth)
        except (AssertionError, ValueError, TypeError):
            pass
        else:
            raise AssertionError(f"Accepted tampered {label}")

    # Duplicated bodies and distinct outgoing glyphs share a before-emission state.
    # The two sightings at depth 32 count. Those at depth 33 do not.
    word = [0] * 34
    text = [word, word, [0, 1] + [0] * 32]
    reset = list(range(N))
    pulls = [pure_row(N)] * A
    cipher = encrypt(text, reset, pulls, READERS)
    physical = replay(cipher, text, reset, pulls, READERS)
    tree = trie(cipher)
    raw = sightings(tree, 0, DEPTH)
    boundary_counts = Counter(len(path) for observations in raw.values() for _, path in observations)
    assert boundary_counts == {0: 1, **{d: 2 for d in range(1, 33)}}
    assert len(tree.children[1]) == 2
    boundary = evaluate(cipher, N, READERS, DEPTH, physical)
    assert boundary["score"] == boundary["empty_domains"] == 0
    return dict(tiny_graphs=graph_count, tiny_physical_packets=physical_count, tiny_true_cuts=cut_count,
                tiny_empty_cuts=empty_count, tiny_paths=path_count, tiny_pure_packets=pure_count,
                tamper_rejections=[c[0] for c in corruptions], depth_boundary_counts=boundary_counts,
                boundary_pure_score=boundary["score"], witness=witness)


def public_packet(check, pilot, confirm):
    check()
    # The caller creates an exclusive attempt marker before this single open.
    messages = json.loads(PUBLIC.read_bytes())["messages"]
    cipher = [messages[name]["values"][1:] for name in NAMES]
    check_frame(cipher)
    result = evaluate(cipher, N, READERS, DEPTH)
    score = result["score"]
    ranges = {}
    for language in LANGUAGES:
        ranges[language] = {}
        for arm in ARMS:
            samples = pilot["scores"][language][arm] + confirm["scores"][language][arm]
            ranges[language][arm] = [min(samples), max(samples), len(samples)]
    handoff = score > 0 and all(
        arms["W4"][0] <= score <= arms["W4"][1] and
        score < min(arms["FREE"][0], arms["SHUFFLE"][0]) for arms in ranges.values()
    )
    return dict(**result, handoff=handoff, ranges=ranges, framing=FRAMING, ciphertext=cipher)
