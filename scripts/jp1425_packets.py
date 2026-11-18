"""Practice packet framing and independent replay inherited from step 1423."""
import hashlib
import itertools
from pathlib import Path

from jp1425_runtime import WORK


def graph(p):
    ids = {(): 0}
    edges, observations = [], []
    for ct, known in zip(p["ciphertext"], p["crib"], strict=True):
        prefix = ()
        for i, x in enumerate(known):
            if x is None:
                break
            observations.append((ids[prefix], p["readers"][x], ct[i]))
            if i+1 == len(known) or known[i+1] is None:
                break
            extended = (*prefix, x)
            if extended not in ids:
                ids[extended] = len(ids)
                edges.append((ids[prefix], ids[extended], x))
            prefix = extended
    return len(ids), edges, observations


def parse(path):
    tokens = iter(path.read_text().split())

    def ints(count):
        return [int(next(tokens)) for _ in range(count)]

    n, a, support = ints(3)
    seconds = float(next(tokens))
    limit, seed, restarts = ints(3)
    names = ints(n)
    moves = [ints(n) for _ in range(a)]
    states, edges, observations = ints(3)
    prefix_graph = (states, [tuple(ints(3)) for _ in range(edges)],
                    [tuple(ints(3)) for _ in range(observations)])
    block, = ints(1)
    assert block == 0
    messages, = ints(1)
    ct, crib = [], []
    for _ in range(messages):
        size, = ints(1)
        ct.append(ints(size))
        crib.append([None if x == -1 else x for x in ints(size)])
    lm, keep, bank, score, beam, tracker, expansions, order = tokens
    assert support == 4 and restarts == 0 and keep == "0" and bank == "-"
    language = Path(lm).stem.removeprefix("lm_")
    assert Path(score).name == f"S_{language}.bin"
    p = dict(n=n, a=a, language=language, readers=[n*x//a for x in range(a)],
             ciphertext=ct, crib=crib)
    return p, dict(q=names, T=moves, seconds=seconds, limit=limit, seed=seed,
                   beam=int(beam), tracker=tracker, expansions=int(expansions), order=order,
                   prefix_graph=prefix_graph)


def render(tag, p, *, seconds, seed, q=None, moves=None, tracker="-",
           beam=20000, order="frequent", prefix_graph=None):
    n, a, lang = p["n"], p["a"], p["language"]
    missing = [-1] * n
    names = missing if q is None else q
    rows = [list(range(n)), *([missing] * (a-1))] if moves is None else moves
    states, edges, observations = graph(p) if prefix_graph is None else prefix_graph
    lines = [f"{n} {a} 4 {seconds} 0 {seed} 0", names, *rows,
             (states, len(edges), len(observations)), *edges, *observations,
             "0", str(len(p["ciphertext"]))]
    lines.extend([len(ct), *ct, *(-1 if x is None else x for x in crib)]
                 for ct, crib in zip(p["ciphertext"], p["crib"], strict=True))
    lines += [str(WORK / "assets" / f"lm_{lang}.bin"), "0", "-",
              str(WORK / "assets" / f"S_{lang}.bin"), str(beam), f"{tracker} 0 {order}"]
    path = WORK / "inputs" / f"{tag}.txt"
    path.write_text("\n".join(line if isinstance(line, str) else " ".join(map(str, line))
                              for line in lines) + "\n")
    restored, settings = parse(path)
    assert restored == p and settings["prefix_graph"] == (states, edges, observations)
    return path


def legal_row(row, letter, readers, n):
    if sorted(row) != list(range(n)) or (letter == 0 and row != list(range(n))):
        return False
    remain = set(range(n))
    cycles = 0
    while remain:
        site = next(iter(remain))
        cycles += 1
        while site in remain:
            remain.remove(site)
            site = row[site]
    return n-cycles in (0, 2) and all((row[r]+1) % n != readers[letter] for r in readers)


def verify(witness, packet):
    """Independently replay the puzzle via both card positions and deck values."""
    text, q, moves = (witness[x] for x in ("plaintext", "q", "T"))
    n, a, readers = (packet[x] for x in ("n", "a", "readers"))
    sites = list(range(n))
    assert sorted(q) == sites and len(moves) == a
    pushes = []
    for x, row in enumerate(moves):
        assert legal_row(row, x, readers, n), x
        push = [-1] * n
        for site, old in enumerate(row):
            push[(old+1) % n] = site
        pushes.append(push)
    for plain, ct, crib in zip(text, packet["ciphertext"], packet["crib"], strict=True):
        deck = q[:]
        position = [q.index(card) for card in sites]
        for x, card, known in zip(plain, ct, crib, strict=True):
            assert 0 <= x < a and (known is None or x == known)
            assert deck[readers[x]] == card and position[card] == readers[x]
            deck = [deck[(old+1) % n] for old in moves[x]]
            position = [pushes[x][prior] for prior in position]
    return bytes(itertools.chain.from_iterable(text))


def sha_payload(text):
    return hashlib.sha256(text).hexdigest()


def case_path(case):
    return WORK / "inputs" / f"{case}.json"


def answer_path(case):
    return WORK / "answers" / f"{case}.json"


def write_tracker(case, witness):
    path = WORK / "answers" / f"{case}.truth"
    values = itertools.chain(witness["q"], *witness["T"])
    path.write_text(" ".join(map(str, values)) + "\n")
    return path
