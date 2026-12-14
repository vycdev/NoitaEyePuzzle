"""Fixed rounded-PM keys. Run from repository root with python3 -B."""
import ast
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
RESULT = ROOT / "results/work/W672"
GEN = ROOT / "generated/work_W672"
S, M, A, N = 234899046, 2147483647, 16807, 83
I = list(range(N))
NAMES = "east1 west1 east2 west2 east3 west3 east4 west4 east5".split()
C0 = [50, 80, 36, 76, 63, 34, 27, 77, 33]
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
W = (HEAD + "".join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:N]
EN = "THE MORNING SUN SHINES THROUGH THE TREES AND THE RIVER FLOWS TOWARDS THE SEA"
FI = "AAMULLA AURINKO PAISTAA PUIDEN LÄPI JA JOKI VIRTAA KOHTI MERTA"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")


def pure(file, *names):
    """Take only named dependency-free functions. Do not start historical jobs."""
    p = ROOT / "scripts" / (file + ".py")
    nodes = [f for f in ast.parse(p.read_text()).body
             if isinstance(f, ast.FunctionDef) and f.name in names]
    assert len(names) == len(nodes)
    namespace = {}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(p), "exec"), namespace)
    return [namespace[n] for n in names]


trace, encode = pure("tier1_continuous_seed_gak", "trace", "encode")
decode_positions, encrypt_positions = pure("tier1_game_seeded_xgak",
                                           "decode_positions", "encrypt_positions")
oracle_encode, = pure("rng_seeded_decks_20261024", "oracle_encode")


def save(name, value):
    RESULT.mkdir(exist_ok=True, parents=True)
    (RESULT / name).write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n")


def digest(path):
    b = path.read_bytes()
    return dict(file=str(path.relative_to(ROOT)), size=len(b), sha256=hashlib.sha256(b).hexdigest())


def data():
    j = ROOT / "data/derived/messages.json"
    c = ROOT / "data/derived/trigrams.csv"
    msg = json.loads(j.read_bytes())["messages"]
    wires = [msg[name]["values"] for name in NAMES]
    csv_rows = [[] for _ in NAMES]
    for row in csv.DictReader(c.open()):
        body = csv_rows[NAMES.index(row["message"])]
        assert int(row["index"]) == len(body)
        v = int(row["value"])
        assert v == int(row["digits_base5"], 5) and v in I
        body.append(v)
    assert wires == csv_rows and [r[0] for r in wires] == C0
    assert sum(len(r) - 1 for r in wires) == 1027
    return wires


class PM:
    def __init__(self, state=S):
        self.state = state

    def draw(self, i=82):
        self.state = A * self.state % M
        return (i * self.state + M // 2) // M

    def shuffle(self, src=I):
        d = list(src)
        for i in range(len(d) - 1, 0, -1):
            j = self.draw(i)
            d[i], d[j] = d[j], d[i]
        return d


def inv(d):
    p = [None] * len(d)
    for i, a in enumerate(d):
        p[a] = i
    assert None not in p
    return p


def frequency(source, letters):
    c = Counter((ROOT / "data/reference_texts" / ("kalevala_" + source + ".txt")).read_text().upper())
    return "".join(sorted(letters, key=lambda a: -c[a])) + "".join(a for a in W if a not in letters)


def bank(op, rng):
    if op == "gak":
        return [0] + rng.shuffle(I[1:])
    if op == "pos":
        return [[r] + rng.shuffle(I[:r] + I[r+1:]) for r in I]
    assert op == "site"
    qs = [I]
    for r in rng.shuffle(I[1:]):
        q = rng.shuffle()
        j = q.index(r)
        q[0], q[j] = q[j], q[0]
        qs.append(q)
    return qs


def deck_decode(op, line, d, b):
    if op == "gak":
        z, states = trace(line, d, b)
        assert encode(z, d, b) == (line, states)
        return z
    if op == "pos":
        z, last = decode_positions(line, d, b)
        assert encrypt_positions(z, d, b) == (line, last)
        return z
    if op == "site":
        rows = [None] * N
        for q in b:
            rows[q[0]] = q
        ranks, last = decode_positions(line, d, rows)
        names = inv([q[0] for q in b])
        z = [names[r] for r in ranks]
        assert oracle_encode(dict(deck=d, fam=0, qs=b), z) == line
        return z
    raise ValueError(op)


MACHINES = ("gak", "pos", "site")
SEEDS = ("plus", "minus", "idx0", "idx1")
FRAME = ("k-", "k+", "u-", "u+", "p-", "p+", "swap", "shuffle") + MACHINES


def settings():
    for op in ("P", "D"):
        for alpha in ("w", "en", "fi"):
            yield op, 1, alpha
    for start in (1, 16):
        for op in FRAME:
            yield op, start, "w"
    for op in SEEDS:
        yield op, 1, "w"


def decrypt(op, lines):
    rng = PM()
    d = rng.shuffle()
    assert d[74:] == C0
    p = inv(d)
    if op in MACHINES:
        b = bank(op, rng)
        return [[(n - 1) % N for n in deck_decode(op, line, d, b)] for line in lines]
    t = 0
    result = []
    for m, line in enumerate(lines):
        if op in SEEDS:
            s = S + (C0[m], -C0[m], m, m+1)[SEEDS.index(op)]
            p = inv(PM(s).shuffle())
        out = []
        for j, c in enumerate(line):
            if op in SEEDS or op == "P":
                v = p[c]
            elif op == "D":
                v = d[c]
            elif op == "swap":
                a, b = t % N, rng.draw()
                d[a], d[b] = d[b], d[a]
                v = d.index(c)
            elif op == "shuffle":
                d = rng.shuffle(d)
                v = d.index(c)
            else:
                u = d[j % 74] if op[0] == "k" else rng.draw()
                v = ((p[c] if op[0] == "p" else c) + (u if op[1] == "+" else -u)) % N
            out.append(v)
            t += 1
        result.append(out)
    return result


def display(z, alphabet=W):
    return "".join(alphabet[x] for x in z)


def ranks(text, alphabet=W):
    return [alphabet.index(a) for a in text]


def metrics(texts):
    runs = []
    for row in texts:
        n = 0
        for letter in row:
            n = n+1 if letter in HEAD else 0
            runs.append(n)
    return dict(characters=sum(map(len, texts)), fi30=sum(c in HEAD for t in texts for c in t),
                longest_fi30=max(runs), min_distinct=min(len(set(t)) for t in texts),
                max_distinct=max(len(set(t)) for t in texts))


def previews(d, p, draws, wires):
    return dict(D=d, P=p, K=d[:74], c0=d[74:], state82=S*pow(A, 82, M) % M,
                first_draws=draws[:15], raw_headers=[row[1:16] for row in wires],
                headers_66_5=dict(D=[d[66], d[5]], P=[p[66], p[5]],
                                  minus=[(66-draws[0])%83, (5-draws[1])%83],
                                  plus=[(66+draws[0])%83, (5+draws[1])%83]))


def main():
    from replay import encrypt, shuffle, draws
    then = perf_counter()
    alphas = dict(w=W, en=frequency("english_pg5186", HEAD[:26] + " "),
                  fi=frequency("finnish_pg7000", HEAD))
    plan = list(settings())
    assert len(set(plan)) == 32
    rng = PM()
    d = rng.shuffle()
    assert d == shuffle(draws(S), I) and d[74:] == C0
    assert rng.state == pow(A, 82, M) * S % M
    u = [rng.draw() for _ in range(1027)]
    r = draws(S, 82)
    assert u == [r(83) for _ in u]
    # All panels exercised with unequal lengths, including wraps.
    for op, start, a in plan:
        alpha = alphas[a]
        assert sorted(alpha) == sorted(W) and len(set(alpha)) == N
        plain = [ranks(x, alpha) for x in [alpha, EN, FI, alpha[::-1], EN+FI, FI+EN, EN, FI, alpha]]
        synth = encrypt(op, plain)
        assert decrypt(op, synth) == plain
        synth[1][10] = (synth[1][10] + 1) % N
        assert decrypt(op, synth)[1][10] != plain[1][10]
    print("All controls passed", flush=True)
    wires = data()
    info = previews(d, inv(d), u, wires)
    info["alphabets"] = alphas
    info["controls"] = dict(positive=len(plan)*9, corruption=len(plan))
    info["settings"] = []
    GEN.mkdir(parents=True, exist_ok=True)
    file = GEN / "main.txt"
    seen = set()
    with file.open("w") as f:
        for i, (op, start, a) in enumerate(plan):
            name = "%02d %s %d %s" % (i+1, op, start, a)
            lines = [row[start:] for row in wires]
            alpha = alphas[a]
            texts = [display(row, alpha) for row in decrypt(op, lines)]
            recovered = encrypt(op, [ranks(t, alpha) for t in texts])
            assert [[d[74+m]] + wires[m][1:start] + row for m, row in enumerate(recovered)] == wires
            bodies = [t[16-start:] for t in texts]
            seen.add(tuple(bodies))
            print(name, file=f)
            for panel, t, body in zip(PANELS, texts, bodies):
                print(panel, t[:16-start] + "|" + body, file=f)
            info["settings"].append(dict(name=name, **metrics(bodies), exact=9,
                                         headers=[x[:16-start] for x in texts]))
    info["distinct_packets"] = len(seen)
    info["files"] = [digest(file)] + [digest(ROOT / "data/derived" / p)
                                     for p in ("messages.json", "trigrams.csv")]
    info["seconds"] = round(perf_counter()-then, 5)
    save("main.json", info)
    print(info["seconds"], info["distinct_packets"], info["state82"], info["headers_66_5"])
    print("D", d, "draws", u[:15], alphas)
    print("longest", max((s["longest_fi30"], s["name"]) for s in info["settings"]))


if __name__ == "__main__":
    main()
