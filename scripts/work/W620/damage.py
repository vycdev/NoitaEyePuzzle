"""Descriptive behavior of the printed-order requirement, on synthetic K sources only."""
from check import *
from collections import defaultdict

MARKS=[j for j in range(83) if not TABLE[j]]
FRACTIONS=[.02,.05,.1,.2,.4]


def repair(p,key,palette):
    z=bytearray(p)
    last=66
    for pos,k in plan(len(p),key):
        if (z[pos]+k)%83==last:
            choices=palette if TABLE[z[pos]] else MARKS
            z[pos]=choices[(choices.index(z[pos])+1)%len(choices)]
        last=(z[pos]+k)%83
    assert z.translate(TABLE)==p.translate(TABLE)
    w=encode(z,key)
    assert legal(list(w))
    return w


def variants(lang,mode,i,b):
    g=rng('damage-'+lang+'-'+mode,i)
    sources=[]
    for n in SIZES:
        j=g.randrange(len(b)-n+1)
        sources.append(b[j:j+n])
    noisy=[[(g.random(),g.choice(MARKS)) for _ in row] for row in sources]
    for f in FRACTIONS:
        yield [repair(bytes(x if u>=f else y for x,(u,y) in zip(row,marks)),
                      (mode,1,0),range(26 if lang=='EN' else 29))
               for row,marks in zip(sources,noisy)]


def evaluate(packet,key,table,i):
    l=[]
    k=[]
    dig=hashlib.sha256()
    for a in MENU:
        ps=[decode(w,a) for w in packet]
        l.append(max(map(score,ps)))
        k.append(hits(ps,table,1<<i))
        dig.update(bytes([l[-1]]))
        dig.update(k[-1].to_bytes(2,'little'))
    idx=MENU.index(key)
    return [int(max(l[0],l[30])>max(l[1:30]+l[31:])),
            int(l[idx]==max(l) and l.count(max(l))==1),
            int(k[idx]==max(k) and k.count(max(k))==1),
            max(l),l.count(max(l)),k[idx],max(k[:idx]+k[idx+1:]),dig.hexdigest()]


def main():
    before=time.monotonic()
    report={}
    for lang,book in audit_books().items():
        table={}
        for i,b in book.items():
            for gram in words6(b):
                table[gram]=table.get(gram,0)|(1<<i)
        for mode in ('len','sum'):
            rows=[]
            for i,b in book.items():
                rows.append([evaluate(pkt,(mode,1,0),table,i) for pkt in variants(lang,mode,i,b)])
            report[lang+mode]=rows
            print(lang,mode,[[sum(c) for c in list(zip(*r))[:3]] for r in zip(*rows)],time.monotonic()-before)
    report['seconds']=time.monotonic()-before
    (OUT/'damage.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
