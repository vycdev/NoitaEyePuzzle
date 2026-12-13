"""Recount via a separately tabulated key, plus provenance diagnostics."""
import csv
from collections import Counter,deque
from pillar import *

L=[5,10,10,9,10,15,7,11,11,10,9,9,16,16,15]
S=[39,108,108,89,104,177,59,144,114,110,94,120,184,184,181]


@lru_cache(None)
def rebuild(n,a):
    mode,d,s=a
    words=deque(range(15))
    words.rotate(-s)
    if d<0:
        words.reverse()
        words.rotate(1)
    weights=L if mode=='len' else S
    cols=[deque() for _ in words]
    wire=iter(range(n))
    for k in sorted(set(weights)):
        for j,i in enumerate(words):
            if weights[i]==k:
                for _ in range(j,n,15):
                    cols[j].append((next(wire),L[i]))
                cols[j].rotate(k)
    cells=[cols[t%15].popleft() for t in range(n)]
    assert sorted(t for t,k in cells)==list(range(n))
    return cells


def other(w,a):
    return bytes((w[t]-k)%83 for t,k in rebuild(len(w),a))


def fresh(wires,tag,i):
    g=random.Random(int(hashlib.sha256(('W620|%s|%d'%(tag,i)).encode()).hexdigest(),16))
    j=23 if tag=='prefix' else 0
    packet=[]
    for w in wires:
        while True:
            idx=list(range(j,len(w)))
            g.shuffle(idx)
            q=w[:j]+bytes(w[t] for t in idx)
            if q[0]!=66 and all(a!=b for a,b in zip(q,q[1:])):
                packet.append(q)
                break
    return packet


def recount(wires):
    return [max((len(m.group()) for w in wires for m in RUN.finditer(render(other(w,a)))),default=0)
            for a in MENU]


def best_text(wires,a):
    return max(((m.group(),j,m.start()) for j,w in enumerate(wires)
                for m in RUN.finditer(render(other(w,a)))),key=lambda x:len(x[0]))


def labels():
    with open('data/derived/trigrams.csv') as f:
        rows=list(csv.reader(f))[1:]
    chart=sorted({int(r[-1]) for r in rows if int(r[1])})
    names=list(dict.fromkeys(r[0] for r in rows))
    return [bytes(chart.index(int(r[-1])) for r in rows if r[0]==name and int(r[1])>1)
            for name in names]


def words6(p):
    for i in range(len(p)-5):
        yield p[i:i+6]


FOLD=bytes(A.index(c.upper()) for c in A)+bytes(173)


def hits(pack,table,exclude=0):
    return sum(bool(table.get(g,0)&~exclude) for p in pack for g in words6(p.translate(FOLD)))


def sensitivity(wires):
    out={}
    for lang,book in audit_books().items():
        table={}
        for i,b in book.items():
            for gram in words6(b):
                table[gram]=table.get(gram,0)|(1<<i)
        actual=[hits([other(w,a) for w in wires],table) for a in MENU]
        out[lang]=dict(actual=actual,plants=[])
        for mode in ('len','sum'):
            for i,b in book.items():
                g=rng(lang+'-'+mode,i)
                key=mode,1,0
                packet=[]
                for n in SIZES:
                    for _ in range(100000):
                        start=g.randrange(len(b)-n+1)
                        p=b[start:start+n]
                        w=encode(p,key)
                        if legal(list(w)):
                            assert other(w,key)==p
                            packet.append(w)
                            break
                    else:
                        raise ValueError((lang,mode,i,n))
                scores=recount(packet)
                assert max(scores)==scores[MENU.index(key)]==135
                vals=[hits([other(w,a) for w in packet],table,1<<i) for a in MENU]
                truth=vals.pop(MENU.index(key))
                out[lang]['plants'].append([mode,i,scores.count(135),truth,max(vals)])
        print(lang,max(actual),Counter(x[2] for x in out[lang]['plants']),
              sum(x[3]>x[4] for x in out[lang]['plants']))
    return out


def main():
    before=time.monotonic()
    t=json.loads((OUT/'trial.json').read_text())
    w=labels()
    assert w==list(map(bytes,load()[2]))
    values=recount(w)
    assert values==[r['max'] for r in t['actual']]
    assert len({r['digest'] for r in t['actual']})==60
    spans=[]
    for a,r in zip(MENU,t['actual']):
        assert hashlib.sha256(b''.join(other(x,a) for x in w)).hexdigest()==r['digest']
        spans.append(best_text(w,a))
    full=[]
    for i,r in enumerate(t['N']):
        q=fresh(w,'N',i)
        assert q==shuffle(w,'N',i)
        v=recount(q)
        assert max(v)==r['max'] and MENU[v.index(max(v))]==tuple(r['arm'])
        full.append(v)
    # Recompute the entire primary score array too, rather than only the maxima.
    for i,v in enumerate(full):
        assert v==[r['max'] for r in scan(shuffle(w,'N',i))]
    data=[]
    for i in range(999):
        q=fresh(w,'prefix',i)
        v=recount(q)
        data.append([max(v),i,v.index(max(v))])
    peak,i,j=max(data,key=lambda x:x[0])
    q=fresh(w,'prefix',i)
    print(peak,i,MENU[j],best_text(q,MENU[j]),sum(x[0]>=max(values) for x in data))
    print(show(q,MENU[j]))
    k={}  # original sensitivity() capped, see plants.py
    result=dict(spans=spans,primary=full,prefix=data,prefix_peak=best_text(q,MENU[j]),
                language=k,seconds=time.monotonic()-before)
    (OUT/'checks.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
