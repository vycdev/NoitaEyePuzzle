"""Run from repo root with python3 -B scripts/work/W465/screen.py."""
import csv
import json
import random
from itertools import product
from pathlib import Path

OUT = Path("results/work/W465")
DATA = Path("data/derived")
Q = ("YOU HAVE ANGERED THE GODS", "KNOWLEDGE THROUGH PAIN", "WISDOM THROUGH SACRIFICE")
PAIRS = (("E1", "E2"), ("E4", "E5"))
MENU = list(product(range(3), range(2), range(2), range(2)))


def source(q, spaces, pair):
    s = q if spaces else q.replace(" ", "")
    return list(zip("^" + s, s)) if pair else list(s)


def load():
    messages = json.loads((DATA / "messages.json").read_text())["messages"]
    eyes = {}
    with (DATA / "trigrams.csv").open() as f:
        csv_rows = list(csv.DictReader(f))
    for name in sum(PAIRS, ()):
        key = "east" + name[1]
        m = messages[key]
        rows = [r for r in csv_rows if r["message"] == key]
        assert [int(r["index"]) for r in rows] == list(range(len(m["values"])))
        assert [int(r["value"]) for r in rows] == m["values"]
        eyes[name] = m["values"][1:]
        assert eyes[name][0] == 66
    return eyes


def check(types, labels, prior=None):
    f = {} if prior is None else prior.copy()
    rev = {v: k for k, v in f.items()}
    at = {}
    assert len(labels) >= len(types)
    for i, t in enumerate(types):
        v = labels[i]
        if t in f and f[t] != v:
            return None, ("split", at.get(t, "train"), i, f[t], v)
        if v in rev and rev[v] != t:
            return None, ("merge", at.get(rev[v], "train"), i, v)
        f[t] = v
        rev[v] = t
        at.setdefault(t, i)
    return f, None


def evaluate(eyes, setting, quotes=Q):
    q, spaces, start, pair = setting
    types = source(quotes[q], spaces, pair)
    row = dict(q=q+1, spaces=spaces, start=start, digraph=pair,
               n=len(types), distinct=len(set(types)))
    total = 0
    for a, b in PAIRS:
        f, row[a] = check(types, eyes[a][start:])
        _, row[b] = check(types, eyes[b][start:])
        row[b+"_hits"] = row[b+"_first_miss"] = None
        if f is not None:
            hits = [f[t] == v for t, v in zip(types, eyes[b][start:])]
            row[b+"_hits"] = sum(hits)
            _, err = check(types, eyes[b][start:], f)
            assert all(hits) == (err is None)
            if err:
                row[b+"_first_miss"] = hits.index(False)
            else:
                total += len(types)
    row["score"] = total if total == 2*len(types) and total >= 6 else 0
    return row


def plants():
    rng = random.Random(46501)
    for setting in MENU:
        q, spaces, start, pair = setting
        s, other = [source(Q[i], spaces, pair) for i in (q, (q+1)%3)]
        data = [{}, {}, {}]
        for a, b in PAIRS:
            pool = [i for i in range(83) if i != 66]
            rng.shuffle(pool)
            f = {} if start else {s[0]: 66}
            for t in s + other:
                if t not in f:
                    f[t] = pool.pop()
            lead = [66]*start
            x = list(map(f.get, s))
            y = list(map(f.get, other))
            for d, z in zip(data, (x, [pool.pop()] + x, y)):
                d[a] = lead + x
                d[b] = lead + z + pool[:max(0, len(x)-len(z))]
        good, gap, swap = [evaluate(d, setting) for d in data]
        assert good["score"] == 2*len(s)
        for bad in gap, swap:
            assert bad["score"] == 0
            assert all(bad[b+"_first_miss"] == 0 for a,b in PAIRS)


def menus():
    rng = random.Random(465)
    for _ in range(999):
        qs = []
        for quote in Q:
            chars = list(quote)
            rng.shuffle(chars)
            qs.append("".join(chars))
        yield qs


if __name__ == "__main__":
    plants()
    eyes = load()
    rows = [evaluate(eyes, s) for s in MENU]
    obs = max(r["score"] for r in rows)
    null = [max(evaluate(eyes, s, qs)["score"] for s in MENU) for qs in menus()]
    summary = dict(legal=24, gap_rejected=24, exchange_rejected=24,
                   observed=obs, positive_nulls=sum(x > 0 for x in null),
                   p=(1+sum(x >= obs for x in null))/1000)
    print(summary)
    for row in rows:
        print(*row.values())
    (OUT / "screen.json").write_text(json.dumps(dict(summary=summary, rows=rows,
                                                      null=null), indent=1)+"\n")
