"""Polynomial, table and joint length-history tests with a separate native replay."""
from collections import Counter
import itertools as it
import random
import subprocess
import time
import model as m
import span

LAWS = ("all", "length", "both", "quad", "cube", "poly", "table")


def features(past, law):
    if law in ("both", "all", "length"):
        return span.features(past, law)
    h = past[-1][0] if past else 0
    if law == "table":
        return tuple(int(h == j) for j in range(82))
    # There are at most nine distinct arguments in either field.
    # Interpolation at these needs degree at most eight.
    d = {"poly":8, "cube":3, "quad":2}[law]
    return tuple(pow(h, j, 82) for j in range(d+1))


def native(jobs, limit):
    def packet(name, law, rows):
        series = " ".join(" ".join(map(str, [len(row), *row])) for row in rows)
        return f"{name} {law} {len(rows)} {series}\n"
    text = "".join(packet(*q) for q in jobs)
    raw = subprocess.check_output([m.BULK/"poly", str(limit)], text=True, input=text)
    results = {}
    for line in raw.splitlines():
        name, law, ok, choices, nodes, depth, cpu = line.split()
        results[law, name] = dict(ok=int(ok), branches=int(choices), nodes=int(nodes),
                                  depth=int(depth), cpu=float(cpu))
    return results


def tiny():
    # Functions of all six possible inputs on Z/6. Compare explicit evaluation
    # with interpolation and the equality constraints in the two fields.
    table = set()
    for two in it.product(range(2),repeat=2):
        for three in it.product(range(3),repeat=3):
            table.add(tuple((3*two[x%2]+4*three[x%3]) % 6 for x in range(6)))
    full = {tuple((a+b*x+c*x*x) % 6 for x in range(6))
            for a,b,c in it.product(range(6), repeat=3)}
    assert full == table
    for degree, size in [(1, 36), (2, 108), (3, 108), (4, 108)]:
        matrix = [tuple(pow(x, j, 6) for j in range(degree+1)) for x in range(6)]
        for reduce in (span.crt, span.ring):
            steps = list(reduce(matrix, 6))
            got = {tuple(sum(x*y for x,y in zip(row, digits)) % 6
                         for row in zip(*(v for g,v in steps)))
                   for digits in it.product(*(range(6//g) for g,v in steps))}
            assert len(got) == size and got <= table
    return len(table)


def controls():
    t0 = time.process_time()
    count = tiny()
    rng = random.Random(8284)
    jobs = []
    want = {}
    for law in LAWS:
        for j in [*range(6),16]:
            state = rng.getstate()
            # Forward construction directly on the two fields for arbitrary
            # polynomial degree and with independent lookup for the table.
            steps = [[rng.randrange(82) for _ in range(82)] for _ in range(4)]
            values = rng.sample(range(1,82), 14)
            rows = []
            projections = [[] for _ in steps]
            for i in range(9):
                sums, lengths, z = [0], [0], []
                for w,key in enumerate(steps):
                    h = sums[-1] % 82
                    v = [rng.choice(values) for _ in range(rng.randrange(2,10))]
                    if j == 16:
                        v = [values[(w+i)%len(values)]]*32
                    if law == "poly":
                        b = 41*key[h%2]+42*key[2+h%41]
                    elif law == "table":
                        b = key[h]
                    elif law in ("quad", "cube"):
                        b = sum(k*h**p for p,k in enumerate(key[:3+(law=="cube")]))
                    elif law == "length":
                        b = key[0]+h*key[1]+lengths[-1]*key[2]
                    else:
                        b = key[0]+sum(k*x for k,x in zip(key[1:], sums))
                        if law == "both":
                            b += sum(k*x for k,x in zip(key[10:], lengths))
                    past=tuple(zip((s%82 for s in sums[1:]),lengths[1:]))
                    projections[w].append((features(past,law),b%82))
                    z.extend((x+b) % 82 for x in v+[0])
                    sums.append(sum(v))
                    lengths.append(len(v))
                rows.append(bytes(z))
            for data in projections:
                matrix, output = zip(*data)
                for basis in (span.crt,span.ring):
                    target = list(output)
                    for i,(g,col) in enumerate(basis(matrix,82)):
                        assert target[i]%g == 0
                        k = target[i]//g
                        target = [(x-k*y)%82 for x,y in zip(target,col)]
                    assert not any(target)
            jobs.append((str(j),law,rows))
            want[law,str(j)] = 1
            if j == 16:
                rng.setstate(state)
        for j in range(6,16):
            rows = [bytes(rng.choices(range(82), k=rng.randint(9,24))) for _ in range(9)]
            if j%2:
                rows = [row[:3]+b"*"+row[3:] for row in rows]
            jobs.append((str(j),law,rows))
    ref = native(jobs, 50)
    stats = Counter()
    unknown = []
    for name,law,rows in jobs:
        x = ref.get((law,name),{}).get("ok",-2)
        if x<0:
            unknown.append([law,name,"native",x])
            continue
        if (law,name) in want:
            assert x == want[law,name]
            stats["planted"] += 1
        else:
            stats["other_"+str(x)] += 1
        p = span.search(rows, law, "P", 0, t0+100, func=features)
        if p["ok"] is None:
            unknown.append([law,name,"python",p["branches"]])
            continue
        assert p["ok"] == bool(x), (name,law,p,x)
        stats[law+"_checked"] += 1
    return dict(counts=stats, unknown=unknown, tiny=count, python=time.process_time()-t0,
                native=max(q["cpu"] for q in ref.values()))


def main():
    c = controls()
    print(c, flush=True)
    t = time.process_time()
    packets = m.inputs()[1]
    jobs = [(name, law, rows) for law in LAWS for name, (_,rows) in packets.items()]
    other = native(jobs, 145)
    result = {}
    for law in LAWS:
        a = {}
        for name, (_,rows) in packets.items():
            b = other.get((law,name))
            if b is None:
                continue
            if time.process_time()-t >= 145:
                a[name] = dict(native=b, checked=False)
                continue
            p = span.search(rows, law, "P", 0, t+145, func=features)
            complete = p["ok"] is not None and b["ok"] in (0,1)
            if complete:
                assert p["ok"] == bool(b["ok"]), (law, name, p, b)
            a[name] = dict(native=b, python=p, checked=complete)
        result[law] = a
        print(law, Counter((v["native"]["ok"],v["checked"]) for v in a.values()),
              time.process_time()-t, max((v["native"]["cpu"] for v in a.values()),default=0),
              flush=True)
        m.save("poly.json",dict(controls=c, laws=result, cpu=time.process_time()-t))


if __name__ == "__main__":
    main()
