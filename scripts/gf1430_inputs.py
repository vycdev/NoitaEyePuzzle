"""Exact allowlist and practice-packet regeneration for GAPFILL."""
import html
from itertools import permutations
from pathlib import Path
import re
from urllib.request import Request, urlopen

from cr1413_common import physical, recipe, trajectory_graph
from cr1413_prepare import source_corpus
from lb1394_common import ROOT, load, pin, verify_pin, write

WORK = ROOT / "generated/gf1430"
OUT = ROOT / "results/gapfill_1430_20261118"
LANE2 = Path("/Users/vycdev/code/NoitaEyePuzzle-lane2")
PORT = LANE2 / "generated/bp1400"
CASES = ("EN_a", "EN_c", "en1", "fi0")
NULL = "gate_null"
PREFIX = (37, 38, 44, 38, 51, 46, 44, 45, 42)


def blocked_runs(crib):
    """Return maximal hidden runs whose immediate neighbours are both known."""
    spans = []
    for b, row in enumerate(crib):
        start = 0
        while start < len(row):
            if row[start] >= 0:
                start += 1
                continue
            end = start + 1
            while end < len(row) and row[end] < 0:
                end += 1
            spans.append(dict(body=b, start=start, end=end,
                              bounded=start > 0 and end < len(row)))
            start = end
    return spans


def port_packet(tag):
    path = PORT / "inputs" / f"{tag}_original.txt"
    tokens = iter(path.read_text().split())

    def ints(count):
        return [int(next(tokens)) for _ in range(count)]

    n, a, support = ints(3)
    assert (n, a, support) == (29, 27, 4)
    next(tokens)
    ints(3)
    assert ints(n * (a + 1)) == [-1] * (n * (a + 1))
    _, edges, observations = ints(3)
    ints(3 * (edges + observations))
    blocked, = ints(1)
    assert blocked == 0
    messages, = ints(1)
    ct, crib = [], []
    for _ in range(messages):
        length, = ints(1)
        ct.append(ints(length))
        crib.append(ints(length))
    return dict(ciphertext=ct, crib=crib, language="en"), pin(path)


def public_body(tag, book):
    body = WORK / "sources" / f"{tag}.txt"
    if not body.exists():
        choices = [book["url"]]
        if tag == "en1":
            choices.append("https://gutenberg.pglaf.org/7/4/7/9/74793/74793-0.txt")
        failures = []
        for url in choices:
            try:
                req = Request(url, headers={"User-Agent": "Mozilla/5.0 (public prose puzzle research)"})
                with urlopen(req, timeout=25) as response:
                    raw = response.read()
                source = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
                if tag == "en1":
                    lo = re.search(r"\*\*\* START OF .*?\*\*\*", source)
                    hi = re.search(r"\*\*\* END OF .*?\*\*\*", source)
                    extracted = source[lo.end():hi.start()]
                    if url != book["url"]:
                        extracted += "\n\n"
                else:
                    paragraphs = [html.unescape(re.sub("<[^>]+>", "", value)).strip()
                                  for value in re.findall(r"<p\b[^>]*>(.*?)</p>", source, re.S)]
                    extracted = "\n\n".join(p for p in paragraphs if len(p) > 160 and len(p.split()) > 25) + "\n"
                body.write_text(extracted, encoding="utf-8")
                verify_pin(book["body"], body)
                (WORK / "sources" / f"{tag}.download").write_bytes(raw)
                break
            except (OSError, AttributeError, ValueError) as error:
                body.unlink(missing_ok=True)
                failures.append(f"{url}: {error}")
        else:
            raise RuntimeError("; ".join(failures))
    verify_pin(book["body"], body)
    return body


def copyrung(tag):
    protocol = load(ROOT / "results/copyrung_1413_20261118/PROTOCOL.json")
    intake = load(ROOT / "results/copyrung_1413_20261118/INPUTS.json")["cases"][tag]
    original = intake["arms"]["3_8_base"]["packet"]
    packet, answer = (WORK / "inputs" / f"{tag}{suffix}.json" for suffix in ("", ".answer"))
    source = None
    if (ROOT / original["path"]).exists() and (ROOT / intake["answer"]["path"]).exists():
        write(packet, load(ROOT / verify_pin(original)["path"]))
        write(answer, load(ROOT / verify_pin(intake["answer"])["path"]))
    else:
        book = protocol["books"][("en0", "en1", "fi0", "fi1").index(tag)]
        body = public_body(tag, book)
        source = pin(body)
        env = recipe()
        seeds = protocol["seed_plan"][tag]
        text, provenance = env["source"](source_corpus({"body": source}), seeds["text"], "P")
        key = env["uniform_key"](seeds["key"], 29, 27)
        witness = dict(q=key["q"], T=key["T"], plaintext=text)
        ciphertext = physical(text, witness)
        crib = [[x if t < limit else -1 for t, x in enumerate(row)]
                for row, limit in zip(text, protocol["prefixes"]["3_8"], strict=True)]
        write(packet, dict(ciphertext=ciphertext, crib=crib, language=book["language"]))
        write(answer, dict(witness, source=book["id"], provenance=provenance,
                           row_rejections=key["rejection_attempts"]))
    verify_pin(original, packet)
    verify_pin(intake["answer"], answer)
    return load(packet), load(answer), dict(pinned_packet=original, pinned_answer=intake["answer"],
                                           regenerated_public_body=source)


def intake():
    provenance = {}
    for tag in (*CASES, NULL):
        if tag in ("en1", "fi0"):
            packet, raw, sources = copyrung(tag)
            ground = {key: raw[key] for key in ("q", "T", "plaintext")}
        else:
            packet, source = port_packet(tag)
            sources = dict(packet_source=source)
            ground = None
            if tag == "EN_a":
                path = LANE2 / "generated/br1376/outputs/ROUND_EN_a.json"
                raw = load(path)["certified_best"]
                ground = {key: raw[key] for key in ("q", "T", "plaintext")}
                sources["full_key_control"] = pin(path)
            elif tag == "EN_c":
                history = load(ROOT / "results/bank2_1358_20261117/FRESH_HANDOFF.json")
                spec, = (row["answer_seal"] for row in history["cases"] if row["tag"] == tag)
                path = LANE2 / spec["path"]
                sources["full_key_control"] = verify_pin(spec, path)
                raw = load(path)
                ground = dict(raw["key"], plaintext=raw["plaintext"])
        for known, length in zip(packet["crib"], PREFIX, strict=True):
            assert all(x >= 0 for x in known[:length]) and all(x < 0 for x in known[length:])
        if ground is not None:
            assert physical(ground["plaintext"], ground) == packet["ciphertext"], tag
            assert all(x < 0 or x == y for row, text in zip(packet["crib"], ground["plaintext"], strict=True)
                       for x, y in zip(row, text, strict=True))
            write(WORK / "inputs" / f"{tag}.witness.json", ground)
        path = WORK / "inputs" / f"{tag}.json"
        write(path, packet)
        provenance[tag] = dict(**sources, local=pin(path), language=packet["language"])
    return provenance


def packet_native(tag, packet, seconds, *, key=None, n=29, a=27, keep=False):
    known, cipher = packet["crib"], packet["ciphertext"]
    readers = [n * x // a for x in range(a)]
    reps, edges, obs = trajectory_graph(cipher, known, readers)
    unknown = [-1] * n
    q = unknown if key is None else key["q"]
    moves = [unknown] * a if key is None else key["T"]
    lines = [[n, a, 4, seconds, 0, 1430, 0], q, *moves, [len(reps), len(edges), len(obs)],
             *edges, *obs, [0], [len(known)]]
    for ct, cr in zip(cipher, known, strict=True):
        lines.append([len(ct), *ct, *cr])
    lang = packet["language"]
    lines.extend([[PORT / f"lm_{lang}.bin", int(keep), "-"], [PORT / f"S_{lang}.bin", 0],
                  ["-", 0, "frequent"]])
    path = WORK / "inputs" / f"{tag}.native"
    path.write_text("".join(" ".join(map(str, row)) + "\n" for row in lines))
    return path


def flat_key(key, n):
    return tuple((v + 1) % n for row in key["T"] for v in row) + tuple(key["q"])


def all_toy_rows():
    n = 7
    for row in permutations(range(n)):
        left = set(range(n))
        sizes = []
        while left:
            cursor = min(left)
            count = 0
            while cursor in left:
                left.remove(cursor)
                cursor = row[cursor]
                count += 1
            if count > 1:
                sizes.append(count)
        if sorted(sizes) not in ([], [3], [2, 2]):
            continue
        if all((row[r] + 1) % n != 3 for r in (0, 3)):
            yield row


def toy():
    n, a = 7, 2
    text = [[0, 1, 0, 1, 1, 0, 0, 1], [1, 1, 0, 0, 1]]
    known = [[0, -1, -1, 1, -1, 0, -1, 1], [1, -1, 0, -1, 1]]
    rows = list(all_toy_rows())
    q = [6, 4, 0, 2, 1, 5, 3]
    identity = list(range(n))
    move = next(row for row in rows if row != tuple(identity))
    key = dict(q=q, T=[identity, move])
    cipher = physical(text, key, n=n, a=a)
    packet = dict(crib=known, ciphertext=cipher, language="en")
    readers = (0, 3)
    decks = [p for p in permutations(range(n)) if p[0] == cipher[0][0] and p[3] == cipher[1][0]]
    solutions = set()
    for move in rows:
        pulls = (tuple((v + 1) % n for v in identity), tuple((v + 1) % n for v in move))
        for deck in decks:
            for ct, crib in zip(cipher, known, strict=True):
                pos = deck
                for card, known_letter in zip(ct, crib, strict=True):
                    if card == pos[readers[0]]:
                        letter = 0
                    elif card == pos[readers[1]]:
                        letter = 1
                    else:
                        break
                    if known_letter >= 0 and letter != known_letter:
                        break
                    pos = tuple(pos[i] for i in pulls[letter])
                else:
                    continue
                break
            else:
                solutions.add(flat_key(dict(q=deck, T=[identity, move]), n))
    assert flat_key(key, n) in solutions
    return packet, key, solutions, len(rows) * len(decks)
