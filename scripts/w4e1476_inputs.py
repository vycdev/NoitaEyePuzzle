"""Generate framed W4 synthetic packets and native prefix domains."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
from random import Random

from lb1394_common import LENGTHS, PREFIXES, READERS
from sc1409_replay_io import native_input, pin, read, text_hash, verify, write
from w4c1471_grade import w4_physical
from w4c1471_inputs import case_for, encode_case
from w4c1471_sampler import sampler
from w4l1473_moves import RUNGS, TYPE_NAMES, move_type
from w4e1476_watch import Job, WORK

N = 29
NATIVE = {"A": "root_legacy", "B": "root_with_swaps", "C": "root_w4"}


def opened_sources(lane3):
    choice = read("results/freshgate716c_1412_20261118/FRESH_CHOICE.json")
    sources = {}
    for language, work in (("en", "PG:77959"), ("fi", "PG:74503")):
        book, = [b for b in choice["books"] if b["id"] == work and b["language"] == language]
        spec = book["body"]
        path = Path(spec["path"])
        if not path.is_file():
            path = lane3 / path
        sources[language] = dict(source_id=work, **verify(spec | {"path": str(path)}))
    return sources


def generator(catalogue):
    ns = sampler(catalogue)
    with ns["np"].load(catalogue["path"]) as rows:
        sites, images, types = (rows[field] for field in ("sites", "images", "types"))
    assert len(sites) == len(images) == len(types) == 221474
    assert Counter(types.tolist()) == {0: 1, 2: 406, 3: 7308, 22: 71253, 4: 142506}
    ns["ordered_catalogue"] = sites, images, types
    return ns


def key_for(ns, rung, seed):
    """Keep 1414's row draws, readability framing and final shuffle."""
    rng = Random(seed)
    n = N
    rs = ns["readers"](n)
    assert rs == list(READERS)
    sites, images, types = ns["ordered_catalogue"]
    allowed = ({0, 3, 22} if rung == "A" else {0, 2, 3, 22} if rung == "B" else set(types.tolist()))
    rows, attempts = [list(range(n))], [1]
    for x in range(1, len(rs)):
        for attempt in range(1, 100001):
            ix = rng.randrange(len(sites))
            if types[ix] not in allowed:
                continue
            row = ns["fullrow"](sites[ix], images[ix])
            if all((row[r] + 1) % n != rs[x] for r in rs):
                rows.append(row)
                attempts.append(attempt)
                break
        else:
            raise ValueError("Sampler rejected 100,000 consecutive rows")
    q = list(range(n))
    rng.shuffle(q)
    key = dict(q=q, T=rows)
    assert ns["legal"](key, n)
    assert all(move_type(row) in RUNGS[rung] for row in rows)
    if rung == "C":
        # The pinned sampler also checks its full-W4 draw has >=8 odd rows.
        assert ns["wkey"](seed) == (key, attempts)
    return key, attempts


def save_packet(label, case):
    path = WORK / "inputs" / f"{label}.json"
    write(path, encode_case(case))
    return pin(path)


def make_plant(ns, label, rung, language, source, text_seed, key_seed, answer_dir=None):
    body = Path(verify(source)["path"]).read_text()
    text, draws = ns["source"](body, text_seed)
    assert tuple(map(len, text)) == LENGTHS
    key, attempts = key_for(ns, rung, key_seed)
    cipher = ns["encrypt"](text, key, N)
    assert ns["decrypt"](cipher, key, N) == text
    assert all(x != y for row in cipher for x, y in zip(row, row[1:]))
    crib = [body[:count] + [None] * (len(body) - count)
            for body, count in zip(text, PREFIXES, strict=True)]
    assert sum(PREFIXES) == 449
    packet = dict(n=N, a=len(READERS), readers=list(READERS), language=language, ciphertext=cipher, crib=crib)
    case = case_for(packet)
    answer = dict(key, plaintext=text)
    w4_physical(case.packet(), answer, text, case.names, case.moves)
    answer_path = (answer_dir or WORK / "answers") / f"{label}.json"
    write(answer_path, answer)
    counts = Counter(TYPE_NAMES[move_type(row)] for row in key["T"])
    return case, answer, dict(
        rung=rung, language=language, source=source, text_seed=text_seed, key_seed=key_seed,
        attempts=attempts, draw_offsets=draws, types=dict(counts), packet=save_packet(label, case),
        answer=pin(answer_path), text_sha256=text_hash(text), round_trip_messages=9,
    )


def root_path(label):
    return WORK / "inputs" / f"{label}.root.json"


def root_job(label, case, rung, cap=90):
    lengths = [next((i for i, x in enumerate(crib) if x is None), len(crib)) for crib in case.crib]
    prefix = replace(case, crib=[row[:k] for row, k in zip(case.crib, lengths, strict=True)],
                     ciphertext=[row[:k] for row, k in zip(case.ciphertext, lengths, strict=True)])
    packet = WORK / "inputs" / f"{label}.root.txt"
    layout = WORK / "inputs" / f"{label}.readers.txt"
    native_input(prefix, packet, cap - 2)
    layout.write_text(" ".join(map(str, case.readers)) + "\n")
    return Job(f"root_{label}", cap, lambda _: [WORK / NATIVE[rung], packet, root_path(label), "root", layout])


def check_root(label, case, rung, truth=None):
    root = read(root_path(label))
    assert root["status"] in ("ROOT_COMPLETE", "UNSAT")
    if root["status"] == "UNSAT":
        assert truth is None
        return
    info = read(str(root_path(label)) + ".root.json")
    assert info["complete"] and info["consistent"]
    assert info["universal_rows"] == {"A": 78562, "B": 78968, "C": 221474}[rung]
    if truth is None:
        return
    n = case.n
    pulls = [[(site + 1) % n for site in row] for row in truth["T"]]
    states = {(): truth["q"]}
    for crib in case.crib:
        known = next((i for i, x in enumerate(crib) if x is None), len(crib))
        path = ()
        for x in crib[:known - 1]:
            edge = (*path, x)
            states.setdefault(edge, [states[path][site] for site in pulls[x]])
            path = edge
    expected = (g for row in (*pulls, *states.values()) for g in row)
    for mask, glyph in zip(root["root_domains"], expected, strict=True):
        assert mask & (1 << glyph), (label, mask, glyph)
