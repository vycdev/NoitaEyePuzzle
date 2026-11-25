"""Inputs, catalogues and independent certificates for L1249 practice decks."""
from functools import cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from struct import Struct

from fm1577_common import decrypt, encrypt, legal
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, write
import ls1748_data as practice

WORK = ROOT / "generated/zeroread_1750"
OUT = ROOT / "results/zeroread_1750_20261125"
LENGTHS = practice.LENGTHS
TOTAL = practice.TOTAL


def setup():
    environment(WORK / "cache")
    for name in ("pilot", "climb", "controls", "bakeoff", "sealed"):
        (WORK / name).mkdir(exist_ok=True)


def seed(label):
    return int.from_bytes(sha256(f"ZEROREAD1750/{label}".encode()).digest()[:8], "big")


def packet(n, ciphertext):
    return dict(n=n, sites=practice.readers(n), ciphertext=ciphertext)


def native_input(data, path):
    assert set(data) == {"n", "sites", "ciphertext"}
    n, sites, lines = (data[field] for field in ("n", "sites", "ciphertext"))
    with path.open("w") as stream:
        print(n, len(sites), len(lines), file=stream)
        print(*sites, file=stream)
        for line in lines:
            print(len(line), *line, file=stream)


@cache
def catalogues(n, sites):
    """Match native row order. Every entry is a pull permutation before the advance."""
    rows = []
    for x, reader in enumerate(sites):
        allowed = []
        prev = (reader - 1) % n

        def add(pairs):
            target = next((dst for dst, src in pairs if src == prev), prev)
            if target in sites:
                return
            row = list(range(n))
            for dst, src in pairs:
                row[dst] = src
            allowed.append(tuple(row))

        add(())
        if x:
            for i, j, k in combinations(range(n), 3):
                add(((i, j), (j, k), (k, i)))
                add(((i, k), (j, i), (k, j)))
                for l in range(k + 1, n):
                    add(((i, j), (j, i), (k, l), (l, k)))
                    add(((i, k), (j, l), (k, i), (l, j)))
                    add(((i, l), (j, k), (k, j), (l, i)))
        rows.append(tuple(allowed))
    return tuple(rows)


def key_format(data):
    return Struct(f"<{data['n']}B{len(data['sites'])}I")


def keys(data, path):
    fmt = key_format(data)
    n = data["n"]
    with path.open("rb") as stream:
        while record := stream.read(fmt.size):
            values = fmt.unpack(record)
            yield values[:n], values[n:]


def witness(data, names, indices):
    n, sites = data["n"], tuple(data["sites"])
    rows = [list(bank[index]) for bank, index in zip(catalogues(n, sites), indices, strict=True)]
    return certify(data, list(names), rows)


def certify(data, names, rows, expected=None):
    n, sites, cipher = (data[k] for k in ("n", "sites", "ciphertext"))
    assert sorted(names) == list(range(n))
    assert len(rows) == len(sites)
    assert all(legal(row, x, sites, "L1249", n) for x, row in enumerate(rows))
    decoded = decrypt(cipher, names, rows, sites)
    assert decoded is not None and (expected is None or decoded == expected)
    assert encrypt(decoded, names, rows, sites) == cipher
    # Third directional check, independently undoing the moves from each final deck.
    for letters, glyphs in zip(decoded, cipher, strict=True):
        deck = names[:]
        for x in letters:
            deck = [deck[(i + 1) % n] for i in rows[x]]
        for x, glyph in zip(reversed(letters), reversed(glyphs), strict=True):
            prior = [None] * n
            for dst, i in enumerate(rows[x]):
                prior[(i + 1) % n] = deck[dst]
            assert prior[sites[x]] == glyph
            deck = prior
        assert deck == names
    return dict(q=names, T=rows, plaintext=decoded)


def flattened(bodies):
    return bytes(x for body in bodies for x in body)


def generate(n, language, label, folder, shuffle=True, seed_override=None):
    draw_seed = seed(label) if seed_override is None else seed_override
    full, truth, provenance = practice.plant(n, language, label, draw_seed)
    data = packet(n, full["ciphertext"])
    assert tuple(map(len, data["ciphertext"])) == LENGTHS
    assert certify(data, truth["q"], truth["T"], truth["plaintext"]) == truth
    packet_path = folder / f"{label}.packet.json"
    answer_path = folder / f"{label}.key.json"
    write(packet_path, data)
    write(answer_path, truth)
    result = dict(label=label, packet=pin(packet_path), answer=pin(answer_path), provenance=provenance)
    if shuffle:
        control, changes = practice.matched(practice.masked(full, 0), seed(f"{draw_seed}/shuffle"))
        path = folder / f"{label}.shuffle.json"
        write(path, packet(n, control["ciphertext"]))
        result["shuffle"] = pin(path)
        result["shuffle_changes"] = changes
    return result


def path(spec):
    return ROOT / spec["path"]


def elapsed():
    return awake() - read(OUT / "START.json")["start_awake"]


def remaining():
    return read(OUT / "START.json")["hard_awake_seconds"] - elapsed()


def record(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(elapsed(), 3),
               remaining_awake_seconds=round(remaining(), 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def stage_start(n, reserve=270):
    available = remaining()
    if available <= reserve:
        raise TimeoutError(f"stage {n} cannot start before closeout reserve")
    end = awake() + available - reserve
    path = OUT / f"STAGE{n}_START.json"
    if not path.exists():
        record(f"STAGE{n}_START", status="RUNNING", deadline_awake=end)
    return end
