"""Standalone physical verification of the short W804 proofs.
No imports of the model, shift, search, or earlier jobs' code."""
from csv import DictReader
from collections import defaultdict,Counter
from itertools import product
from pathlib import Path
from random import Random
from time import process_time
import json

root=Path(__file__).resolve().parents[3]
out=root/'results/work/W804'
panels='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
P=2147483647


def source():
    msg=[[] for p in panels]
    with (root/'data/derived/trigrams.csv').open() as f:
        for record in DictReader(f):
            v=msg[panels.index(record['message'])]
            assert len(v)==int(record['index'])
            v.append(int(record['digits_base5'],5))
    return msg


def alternate(name,msg):
    if name=='eyes':
        return msg,None
    body=name.startswith('R')
    p=list(range(83 if body else 74))
    Random('804/%s/%s'%('body' if body else 'head',name[1:])).shuffle(p)
    if body:
        return [[v[0]]+[p[a] for a in v[1:]] for v in msg],None
    return msg,p+list(range(74,83))


def shuffle(n,steps,offset):
    # Jump directly to the draw number. Fill from the right by
    # swap-and-pop instead of exchanging in a complete list.
    choices=list(range(n))
    fixed=[]
    for i in range(steps):
        s=(234899046*pow(16807,offset+i+1,P))%P
        low,rem=divmod((n-i-1)*s,P)
        index=low+int(rem>P//2)
        fixed.append(choices[index])
        last=choices.pop()
        if index<len(choices):
            choices[index]=last
    return choices+list(reversed(fixed))


def material():
    for step in (9,82,83):
        B=shuffle(83,min(step,82),0)
        rows=[shuffle(82,81,step+81*r) for r in range(31)]
        inv=[sorted(range(82),key=row.__getitem__) for row in rows]
        yield B,rows,inv


def check(msg,p,events,rotate,materials):
    groups=defaultdict(list)
    for i,j in events:
        groups[i,msg[j][i-1]].append(msg[j][i])
    first=Counter()
    witnesses=Counter()
    cid=-1
    for (B,rows,inv),inverse,n,spread,f in product(materials,(False,True),(27,30),(False,True),(1,3)):
        cid+=1
        deck=[B[k] for k in p] if p else B
        paths=inv if inverse else rows
        cols=range(n) if not spread else [82*j//n for j in range(n)]
        sets={tuple(sorted((b+v)%82 for v in cols)) for b in range(82 if rotate else 1)}
        for C in sets:
            fails=[]
            for (i,g),glyphs in sorted(groups.items()):
                physical=deck[:]
                physical.remove(g)
                missing=[]
                for row in paths[:n+int(i==f)]:
                    emitted={physical[row[x]] for x in C}
                    missing.append(set(glyphs)-emitted)
                if all(missing):
                    fails.append((i,g,missing))
            assert fails,(cid,C)
            first[fails[0][0]]+=1
            if len(fails)==1:
                i,g,missing=fails[0]
                for bad in missing:
                    if len(bad)==1:
                        witnesses[i,g,next(iter(bad))]+=1
    assert cid==47 and sum(first.values())==(3444 if rotate else 48)
    # Each selected transition is indispensable for this certificate:
    # some setting fails in just that group, with a row missing only it.
    assert len(witnesses)==len(events)
    return dict(first=first,essential=len(witnesses))


def record_replay(name,report,timings):
    """Check a shipped receipt without replacing its original timing."""
    dest=out/(name+'.json')
    text=json.dumps(report,sort_keys=True)
    if dest.exists():
        original=json.loads(dest.read_text())
        replay=json.loads(text)
        for key in timings:
            original.pop(key)
            replay.pop(key)
        assert original==replay
    else:
        dest.write_text(text+'\n')


if __name__=='__main__':
    report=json.loads((out/'compact.json').read_text())
    t=process_time()
    materials=list(material())
    original=source()
    proof={}
    for name in sorted(report['packets']):
        if name=='eyes':
            proof['nulls']=process_time()-t
            t=process_time()
        msg,p=alternate(name,original)
        settings=report['packets'][name]
        proof[name]={}
        for key in ('observations','rotation'):
            events=settings[key]
            if events:
                proof[name][key]=check(msg,p,events,key=='rotation',materials)
                if name=='eyes':
                    print(key,proof[name][key])
                    for i,j in events:
                        print(i,panels[j],original[j][i-1:i+1])
    proof['cpu']=process_time()-t
    print(proof['nulls'],proof['cpu'])
    record_replay('verify',proof,['cpu','nulls'])
