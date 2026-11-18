"""Convert only the revealed Noita practice packets named for this run."""
import hashlib
import itertools
import random
from collections import Counter
from pathlib import Path

from cs1423_runtime import OUT, ROOT, WORK, load, pin, verify_pin, write

OLD = ROOT / "results/tctime43_1315_20261111"
CONTROL = "1389_fi1"
ENGLISH = ("1315001", "1315002", "1315003")
FINNISH = "1315004"
NULL = "null_1423099"
PREFIX43 = (73, 76, 87, 75, 102, 92, 88, 89, 84)
PREFIX29 = (43, 45, 51, 44, 59, 54, 52, 52, 49)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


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


def framing(p, prefixes):
    n, a = p["n"], p["a"]
    assert a == 27 and p["readers"] == [n*x//a for x in range(a)]
    assert tuple(map(len, p["ciphertext"])) == tuple(map(len, p["crib"])) == LENGTHS
    for ct, body, size in zip(p["ciphertext"], p["crib"], prefixes, strict=True):
        assert all(0 <= x < n for x in ct)
        assert all(x is not None and 0 <= x < 27 for x in body[:size])
        assert all(x is None for x in body[size:])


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


def convert():
    manifest = {spec["path"]: spec for spec in load(OLD / "BULK_MANIFEST.json")["files"]}
    result = {}
    for case, label in zip((*ENGLISH, FINNISH), ("en_seed1", "en_seed2", "en_seed3", "fi_control"),
                           strict=True):
        lang = "fi" if case == FINNISH else "en"
        input_path = f"generated/tt1315/inputs/p43_{lang}_75.json"
        answer = f"generated/tt1315/answers/p43_{lang}_75.json"
        inp_spec = verify_pin(manifest[input_path])
        ans_spec = verify_pin(manifest[answer])
        seal_path = OLD / f"SEAL_{label}_1.json"
        historical_run = verify_pin(load(seal_path)["output"])
        historical_data = load(ROOT / historical_run["path"])
        assert historical_run == manifest[historical_run["path"]] and historical_data["seed"] == int(case)
        p = load(ROOT / input_path)
        assert p["language"] == lang and p["n"] == 43
        framing(p, PREFIX43)
        old = load(ROOT / answer)
        assert old["law"] == "L1249"
        truth = dict(old["key"], plaintext=old["plaintext"])
        text_sha = sha_payload(verify(truth, p))
        second = None
        if case == FINNISH:
            assert verify(dict(historical_data["key"], plaintext=historical_data["plaintext"]), p) == verify(truth, p)
        else:
            second_seal = OLD / f"SEAL_{label}_2.json"
            second_run = verify_pin(load(second_seal)["output"])
            assert second_run == manifest[second_run["path"]]
            assert load(ROOT / second_run["path"])["seed"] == int(case) + 100000
            second = dict(seal=pin(second_seal), run=second_run)
        write(case_path(case), p)
        write(answer_path(case), truth)
        result[case] = dict(seal=pin(seal_path), old_run=historical_run, source_input=inp_spec,
                            source_answer=ans_spec, second_segment=second, historical_search_seed=int(case),
                            historical_plant_seed=old["seed"], packet=pin(case_path(case)),
                            answer=pin(answer_path(case)), tracker=pin(write_tracker(case, truth)),
                            text_sha256=text_sha, messages=9, characters=1027,
                            ciphertext_sha256=sha_payload(bytes(itertools.chain.from_iterable(p["ciphertext"]))))

    archive = load(ROOT / "results/longbudget_1394_20261117/STAGE1.json")
    selected = next(row for row in archive["cases"] if row["case"] == CONTROL)
    original_in = verify_pin(selected["historical_input"])
    original_ans = verify_pin(selected["historical_answer"])
    p, settings = parse(Path(original_in["path"]))
    assert p["n"] == 29 and p["language"] == "fi" and graph(p) == settings["prefix_graph"]
    framing(p, PREFIX29)
    truth = load(Path(original_ans["path"]))
    text = verify(truth, p)
    write(case_path(CONTROL), p)
    write(answer_path(CONTROL), truth)
    result[CONTROL] = dict(source_input=original_in, source_answer=original_ans,
                           original_search_seed=settings["seed"], packet=pin(case_path(CONTROL)),
                           answer=pin(answer_path(CONTROL)), tracker=pin(write_tracker(CONTROL, truth)),
                           text_sha256=sha_payload(text), messages=9, characters=1027)
    return result


def wrong_row(packet, witness):
    """Find a different legal row whose known observations contradict every deck name."""
    n = packet["n"]
    rows = witness["T"]
    counts = Counter(x for crib in packet["crib"] for x in crib if x is not None)
    letter = next(x for x in sorted(counts, key=lambda x: (-counts[x], x)) if x)

    def conflict(moves):
        q = {}
        used = {}
        for ct, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
            position = list(range(n))
            for card, x in zip(ct, crib, strict=True):
                if x is None:
                    break
                pos = position[packet["readers"][x]]
                if (pos in q and q[pos] != card) or (card in used and used[card] != pos):
                    return True
                q[pos] = card
                used[card] = pos
                position = [position[(r+1) % n] for r in moves[x]]
        return False

    for u, v, w in itertools.combinations(range(n), 3):
        row = list(range(n))
        row[u], row[v], row[w] = v, w, u
        if row != rows[letter] and legal_row(row, letter, packet["readers"], n):
            candidate = rows[:]
            candidate[letter] = row
            if conflict(candidate):
                return letter, candidate
    raise ValueError("Could not construct a negative row control")


def build_null():
    p = load(case_path(ENGLISH[0]))
    suffix = list(itertools.chain.from_iterable(
        ct[size:] for ct, size in zip(p["ciphertext"], PREFIX43, strict=True)))
    rng = random.Random(1423099)
    for attempt in range(1, 100001):
        shuffled = suffix[:]
        rng.shuffle(shuffled)
        rows = []
        offset = 0
        for original, size in zip(p["ciphertext"], PREFIX43, strict=True):
            length = len(original) - size
            rows.append(original[:size] + shuffled[offset:offset+length])
            offset += length
        if all(all(x != y for x, y in zip(row, row[1:])) for row in rows):
            break
    else:
        raise RuntimeError("Could not construct the predeclared no-repeat null")
    assert Counter(suffix) == Counter(shuffled) and offset == 261
    assert all(row[size:] != original[size:] for row, original, size in
               zip(rows, p["ciphertext"], PREFIX43, strict=True))
    write(case_path(NULL), dict(p, ciphertext=rows))
    return dict(packet=pin(case_path(NULL)), seed=1423099, pool_size=261,
                accepted_draw=attempt, boundaries_preserved=True, adjacent_repeats=0)
