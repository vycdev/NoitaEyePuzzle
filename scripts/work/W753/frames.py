"""W753. Inputs, forward framing check, matched masks and named literal rules."""
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
for sibling in ("W709", "W721", "W735"):
    sys.path.insert(0, str(HERE.parent / sibling))
import w709lib as K
import w721lib as T
import w735lib as M

OUT = Path("results/work/W753")
BULK = Path("generated/work_W753")
BOOKS = [Path("data/reference_texts") / name for name in
         ("kalevala_english_pg5186.txt", "kalevala_finnish_pg7000.txt")]
FILES = [Path("data/derived/messages.json"), Path("data/derived/trigrams.csv"),
         Path("results/work/W671/deck.json"), *BOOKS]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(name, obj):
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")


def guard(start):
    if time.process_time() - start >= 1500:
        raise TimeoutError("traversal capped, remaining cells UNKNOWN")


def decks():
    # Compare every draw with the published construction using absolute draw numbers.
    ref = json.loads(FILES[2].read_bytes())
    p = 2147483647
    states = [234899046 * pow(16807, k, p) % p for k in range(1, 84)]
    js = [(2 * i * s + p) // (2 * p) for i, s in zip(range(82, 0, -1), states)]
    assert states[:-1] == ref["raw_draws"] and js == ref["j"]
    assert [states[i] for i in (8, 81, 82)] == [stop for _, stop in M.STOPS]
    banks = T.decks()
    assert banks["D"] == ref["deck"] and all(b[74:] == ref["c0_by_id"] for b in banks.values())
    return banks


def eyes():
    wires = T.load_messages(str(FILES[0]))
    assert T.load_trigrams(str(FILES[1])) == wires
    assert K.dpath("messages.json").resolve() == FILES[0].resolve()
    assert K.dpath("trigrams.csv").resolve() == FILES[1].resolve()
    assert K.load_wires() == wires
    assert all(w[1:3] == [66, 5] for w in wires)
    for i, length in ((0, 24), (6, 20)):
        triple = wires[i:i+3]
        assert len({tuple(w[1:1+length]) for w in triple}) == 1
        assert len({w[1+length] for w in triple}) > 1
    return wires


def frames(n):
    banks = decks()
    for stop_name, stop in M.STOPS:
        q = M.shuffles(stop, n)
        assert (q == M.shuffles_independent(stop, n)).all()
        qi = M.inv_rows(q)
        maps = {"W": (q, qi), "I": (qi, q)}
        bank = banks["D9" if stop_name == "s9" else "D"]
        for rule in T.YRULES:
            for typ, (f, inv) in maps.items():
                yield ("/".join((stop_name, rule[1], typ)), bank, rule, f.tolist(), inv.tolist())


def forward(bank, rule, head, y):
    """Emit the wire from y. Keep the M tail as a ring with a movable origin."""
    kind, frame = rule
    out = list(head)
    prev = bank[0] if len(head) == 1 else 5
    if kind == "SD":
        pos = {v: i for i, v in enumerate(bank)}
        for index in y:
            prev = bank[index + (index >= pos[prev])]
            out.append(prev)
    else:
        tail = bank[1:]
        if prev != bank[0]:
            tail[tail.index(prev)] = bank[0]
        origin = 0
        for index in y:
            site = (origin + index) % 82
            prev, tail[site] = tail[site], prev
            out.append(prev)
            if frame.endswith("U1"):
                origin = (site + 1) % 82
    return out


def unmask(frame, wires):
    name, bank, rule, f, inv = frame
    start = T.start_of(*rule)
    ys, faults = T.y_streams(bank, wires, rule)
    assert not any(t is not None for t in faults), (name, faults)
    packets = []
    for wire, y in zip(wires, ys):
        z = bytes(inv[t][v] for t, v in enumerate(y))
        assert forward(bank, rule, wire[:start], [f[t][v] for t, v in enumerate(z)]) == wire
        packets.append(z)
    return tuple(packets)


def plant(frame, texts, codes, shifts):
    _, bank, rule, f, _ = frame
    start = T.start_of(*rule)
    wires, zs = [], []
    for i, text in enumerate(texts):
        head = [bank[74+i], 66, 5][:start]
        z = bytes((codes[ch] + shifts[text[:t].count(" ") % len(shifts)]) % 82
                  for t, ch in enumerate(text))
        y = [f[t][v] for t, v in enumerate(z)]
        if rule[0] == "SD":
            wire = T.enc_sd(bank, y, start, head)
        else:
            wire = T.enc_machine(bank, y, rule[1], head)
        wires.append(wire)
        zs.append(z)
    assert tuple(zs) == unmask(frame, wires)
    return tuple(zs)


def literal_menu():
    for lang, alphabet in K.ALPHA.items():
        for key in K.KEYWORDS:
            order = "".join(dict.fromkeys(ch for ch in key + alphabet if ch in alphabet))
            for mode in ("index", "spread"):
                codes = {ch: j if mode == "index" else 82*j//len(order)
                         for j, ch in enumerate(order)}
                yield lang, key, mode, codes, tuple(ord(ch) % 82 for ch in key)


def decode(row, codes, shifts):
    reverse = {v: ch for ch, v in codes.items()}
    text, w = [], 0
    for z in row:
        x = reverse.get((z - shifts[w % len(shifts)]) % 82)
        if x is None:
            break
        text.append(x)
        w += x == " "
    return "".join(text)


def replay(row, lang, key, mode):
    # Forward enumeration in ordinary letter order, computing keyed numbers anew.
    alphabet = K.ALPHA[lang]
    first = []
    for ch in key:
        if ch in alphabet and ch not in first:
            first.append(ch)
    nums = [first.index(ch) if ch in first else len(first) +
            sum(x not in first for x in alphabet[:i]) for i, ch in enumerate(alphabet)]
    if mode != "index":
        nums = [divmod(82 * v, len(alphabet))[0] for v in nums]
    text, zs = "", []
    for z in row:
        shift = ord(key[text.count(" ") % len(key)])
        columns = [(v + shift) % 82 for v in nums]
        if z not in columns:
            break
        ch = alphabet[columns.index(z)]
        zs.append(columns[alphabet.index(ch)])
        text += ch
    assert bytes(zs) == row[:len(text)]
    return text, zs
