"""Independent forward-image enumeration for W676. No decoder or RNG imports."""
import csv
from pathlib import Path
import json
from time import perf_counter
from hashlib import sha256

BASE = Path(__file__).resolve().parents[3]
RESULTS = BASE/'results/work/W676'
ORDER = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
S = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ'
T = S+'ÅÄÖ'
U = T+'abcdefghijklmnopqrstuvwxyzåäö0123456789.,!?-'
V = U+"'\""+':()/+*'
BOOKS = [T,T,S,S,'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ',U,V,T,T+'0123456789.',V]


def csv_rows():
    by = {k:[] for k in ORDER}
    with (BASE/'data/derived/trigrams.csv').open() as f:
        for row in csv.DictReader(f):
            v = int(row['digits_base5'], 5)
            path = by[row['message']]
            assert int(row['value']) == v and int(row['index']) == len(path)
            path.append(v)
    obj = json.loads((BASE/'data/derived/messages.json').read_text())['messages']
    for name in ORDER:
        assert obj[name]['values'] == by[name]
    return list(by.values())


def advance(seed):
    a,b = divmod(seed,127773)
    z = b*16807-a*2836
    return z if z > 0 else z+2147483647


def random_index(z, n):
    return int((z*4.656612875e-10)*n)


def exchanged(inv, a, b):
    return [b if p == a else a if p == b else p for p in inv]


def slots(lua=False):
    pos = list(range(83))
    state = 234899046
    for end in reversed(range(1,83)):
        state = advance(state)
        j = random_index(state,end+1) if lua else round(end*(state/2147483647))
        pos = exchanged(pos,end,j)
    assert state == 278659395
    return pos,state


class Images:
    def __init__(self,k,m):
        self.k = k
        self.book = BOOKS[ord(k)-65]
        self.inv,self.z = slots(k=='A')
        loc = self.inv
        start = [loc.index(m+74)]
        self.last = 5
        self.cursor = 0
        self.faces = [54+i for i in range(27)]
        if k == 'A':
            start += [loc.index(0),loc.index(1)]
        elif k == 'B':
            self.z = advance(self.z)
            u = random_index(self.z,74)
            self.z = advance(self.z)
            v = random_index(self.z,73)
            start += [loc.index(u), loc.index(v+int(v>=u))]
        elif k in 'CD':
            for n in [0,14]:
                start.append(self.options()[n])
                self.commit(n)
        elif k == 'E':
            start.append(66)
            self.last = 66
            start.append(self.options()[13])
        else:
            start += [66,5]
            if k == 'F':
                self.queue(5)
            if k == 'J':
                self.inv = exchanged(loc, loc[5], 82)
        self.last = start[2]
        self.frame = start

    def queue(self,y):
        self.inv = [82 if x == y else p-(p>self.inv[y]) for x,p in enumerate(self.inv)]

    def options(self):
        k, pos, s = self.k, self.inv, self.last
        if k in 'ABEGI':
            order = sorted(range(83), key=lambda y: (pos[y]-pos[s]-1) % 83)[:-1]
            if k in 'BG':
                n = random_index(advance(self.z),82)
                order = order[n:]+order[:n]
            if k == 'I' and random_index(advance(self.z),2):
                order = order[41:]
            return order[:len(self.book)]
        if k in 'CD':
            return [pos.index(i) for i in self.faces]
        if k == 'H':
            return [(s+1+min((pos[c]-self.cursor-1)%83 for c in range(i,83,30)))%83
                    for i in range(30)]
        return sorted(range(83),key=pos.__getitem__)[:len(self.book)]

    def commit(self,n):
        k = self.k
        y = self.options()[n]
        if k in 'BCDGIJ':
            self.z = advance(self.z)
        if k == 'C':
            self.faces[n] = (self.faces[n]+(54 if random_index(self.z,2) else 27))%81
        if k == 'D':
            spare = sorted(set(range(83)).difference(self.faces))
            self.inv = exchanged(self.inv,self.inv[y],spare[random_index(self.z,56)])
        if k == 'F':
            self.queue(y)
        if k == 'H':
            self.cursor = (self.cursor+y-self.last) % 83
        if k == 'J':
            k0 = random_index(self.z,82)
            self.inv = [82 if p == n else ((n if p==82 else p)-k0)%82 for p in self.inv]
        self.last = y


def crosscheck():
    # Primary imported only for comparing transitions on artificial strings.
    from programs import Program
    checks = legal = 0
    for k in 'ABCDEFGHIJ':
        for m in range(9):
            b, a = Images(k,m), Program(k,m)
            assert b.frame == a.header and b.book == a.alphabet
            for t in range(130):
                options = b.options()
                assert len(set(options)) == len(b.book)
                for x in range(len(b.book)):
                    clone = object.__new__(Program)
                    clone.__dict__ = a.__dict__.copy()
                    clone.d = a.d.copy()
                    if k in 'CD':
                        clone.faces = a.faces.copy()
                    state = a.rng.state
                    assert options[x] == clone.emit(x)
                    a.rng.state = state
                    legal += 1
                checks += 1
                n = (m+17*t+t//23) % len(b.book)
                b.commit(n)
                assert a.emit(n) == b.last
    return dict(states=checks, legal=legal, illegal=checks*83-legal)


def independent():
    rows = csv_rows()
    report = {}
    for k in 'ABCDEFGHIJ':
        init = [Images(k,m) for m in range(9)]
        hit = all(b.frame == row[:3] for b,row in zip(init,rows))
        records = []
        if hit:
            for b,row in zip(init,rows):
                text = ''
                for c in row[3:]:
                    options = b.options()
                    assert len(set(options)) == len(options)
                    if c not in options:
                        break
                    i = options.index(c)
                    text += b.book[i]
                    b.commit(i)
                    assert b.last == c
                length = len(text)+3
                bad = None if length == len(row) else [length, row[length]]
                records.append((text,bad))
        report[k] = ([b.frame for b in init], records)
    return report


if __name__ == '__main__':
    t = perf_counter()
    found = independent()
    audit = crosscheck()
    a = json.loads((RESULTS/'literal.json').read_text())['runs']
    summary = {}
    for k,(frames,rows) in found.items():
        assert frames == a[k]['frame']
        prior = a[k]['rows']
        assert len(rows) == len(prior)
        for m,(s,f) in enumerate(rows):
            old = prior[ORDER[m][0].upper()+ORDER[m][-1]]
            assert old['text'] == s and old['bad'] == f and old['replay'] == len(s)+3
        summary[k] = dict(complete=sum(f is None for s,f in rows),
                          decoded=sum(len(s) for s,f in rows),
                          lengths=[len(s) for s,f in rows])
    audit.update(csv_sha256=sha256((BASE/'data/derived/trigrams.csv').read_bytes()).hexdigest(),
                 agreement=summary, seconds=perf_counter()-t)
    print(audit)
    (RESULTS/'replay.json').write_text(json.dumps(audit,indent=2)+'\n')
