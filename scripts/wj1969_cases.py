"""Make copied practice decks with separated evaluator and solver packets."""
from hashlib import sha256

from cd1917_intake import encode
from cm1959_run import wrong_prefix
from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from fm1577_common import decrypt
from ft1578_runtime import ROOT, verify, write
from jl1966_cases import hide
from nj1775_run import parse_body
from ra1941_model import A, N
from ss1942_inputs import derive, frozen_key
from wj1969_windows import agrees, equalities, project

CALIBRATION = {f"detect-{i + 1}": (edition, 19690100 + i)
               for i, edition in enumerate(("EN1", "FI1", "EN2", "FI2") * 2)}


def copied_draw(frame, corpus, master):
    """Step 1942's practice source projection and Separator16 key prior."""
    opening = list(map(tuple, frame["opening_pairs"]))
    recipe = practice_recipe(opening, frame["opening_tree"])
    recipe["A"] = A
    plain, offsets = recipe["tree_source"](corpus, derive(master, "source"), "P")
    plain = project(plain, frame["planted_windows"])
    key = frozen_key("Separator16", derive(master, "plant/bank"), derive(master, "plant/move"))
    answer = dict(q=key["reset"], sites=key["sites"], separator_row=key["rows"][-1],
                  plaintext=plain)
    return answer, offsets


def book_tokens(book, source):
    from ls1748_data import encode as normalize

    path = ROOT / book["path"]
    verify(book)
    body = parse_body(path.read_text(encoding="utf-8-sig"))[1]
    assert sha256(body.encode()).hexdigest() == source["normalized_sha256"]
    corpus = list(normalize(body, A))
    return corpus[len(corpus) // 4:3 * len(corpus) // 4]


def physical(answer, frame):
    q, sites, move, plain = (answer[k] for k in ("q", "sites", "separator_row", "plaintext"))
    rows = [list(range(N))] * (A - 1) + [move]
    cipher = encode(sites, q, rows, plain)
    assert list(map(len, cipher)) == frame["lengths"]
    assert prefix_lengths(cipher) == prefix_lengths(plain) == list(map(tuple, frame["opening_pairs"]))
    assert decrypt(cipher, q, rows, sites) == plain
    assert agrees(plain, equalities(frame["planted_windows"]))
    return cipher


def packet(cipher, plain, k, windows=None, donor=None):
    if donor is None:
        prefixes = [line[:k] for line in plain]
    else:
        prefixes = [wrong_prefix(line, other, k, A - 1)
                    for line, other in zip(plain, donor, strict=True)]
    base = dict(n=N, width=16, reader_count=A, ciphertext=cipher)
    result = hide(base | {"prefixes": prefixes})
    if donor is not None:
        good = hide(base | {"prefixes": [line[:k] for line in plain]})
        if result["pattern"] == good["pattern"]:
            cells = [(i, t) for i, line in enumerate(prefixes) for t, a in enumerate(line) if a < A - 1]
            if len(cells) >= 2:
                (i, s), (j, t) = cells[:2]
                first = prefixes[i][s]
                prefixes[j][t] = first if prefixes[j][t] != first else (first + 1) % (A - 1)
                result = hide(base | {"prefixes": prefixes})
                assert result["pattern"] != good["pattern"]
    if windows is not None:
        result["windows"] = windows
    return result


def emit(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    write(path, contents)
    return path


def wrong_windows(cipher, windows):
    shifted, repaired = [], []
    for i, s, j, t, width in windows:
        shift = 1 if t + width < len(cipher[j]) else -1
        assert t + shift >= 0
        shifted.append((i, s, j, t + shift, width))
        target = next((j + off) % len(cipher) for off in range(1, len(cipher))
                      if (j + off) % len(cipher) != i and t + width <= len(cipher[(j + off) % len(cipher)]))
        repaired.append((i, s, target, t, width) if i < target else (target, t, i, s, width))
    return shifted, repaired


def shuffled(cipher, opening, k, seed):
    from random import Random

    rng = Random(seed)
    for _ in range(64):
        shuffled_rows = []
        for i, line in enumerate(cipher):
            cut = max(k, *(length for a, b, length in opening if i in (a, b)))
            suffix = line[cut:]
            rng.shuffle(suffix)
            shuffled_rows.append(line[:cut] + suffix)
        if prefix_lengths(shuffled_rows) == opening and all(
                a != b for a, b in zip(cipher, shuffled_rows, strict=True)):
            return shuffled_rows
    raise ValueError("64 matched shuffles failed to preserve the opening tree")
