"""Repertoire certificates under separate chart relaxations."""
import itertools
import subprocess
import time
from collections import Counter
from native import compile_helper
import audit
import trial
from support import CLS, P, signed_index

WEIGHTS = [(x,y) for x in range(9) for y in range(9) if x+y]


def degrees(edges,n):
    outgoing,incoming = Counter(a for a,b in edges),Counter(b for a,b in edges)
    return [(outgoing[i],incoming[i]) for i in range(n)]


def certificate(obs,capacity,n):
    a,b = degrees(obs,n),degrees(capacity,n)
    outputs = [0,0,0]
    for x,y in WEIGHTS:
        need,have = [sorted(i*x+j*y for i,j in seq) for seq in (a,b)]
        loss = sum(max(0,u-v) for u,v in zip(need,have))
        bound = (loss+x+y-1)//(x+y)
        if not x*y:
            outputs[0] = max(outputs[0],have.count(0)-need.count(0))
            outputs[1] = max(outputs[1],bound)
        outputs[2] = max(outputs[2],bound)
    return outputs


def tiny():
    edges = list(itertools.permutations(range(3),2))
    choices = [{edge for i,edge in enumerate(edges) if mask>>i&1} for mask in range(64)]
    for obs,legal in itertools.product(choices,repeat=2):
        cost = min(sum((p[a],p[b]) not in legal for a,b in obs)
                   for p in itertools.permutations(range(3)))
        u,v,w = certificate(obs,legal,3)
        assert 0<=u<=v<=w<=cost
    return 64**2


def printed(maps,obs,tail):
    for label,table in maps.items():
        edges = {tuple(src) for src,dst in table.items() if len(src)==2 and src[0]!=src[1]
                 and max(CLS[x] for x in dst)==0}
        inv = {tuple(dst):src for src,dst in table.items()}
        for plant in trial.verse():
            cipher = [inv[tuple(plant[j:min(j+2,129)])] for j in range(0,129,2)]
            # Keep all occupied unequal pairs and give them a supplied chart.
            sample = {((11*a+7)%83,(11*b+7)%83) for a,b in cipher[:-1] if a!=b}
            assert sample and certificate(sample,edges,83)==[0,0,0]
            assert len({x for t in cipher for x in table[t]})<=30
        masses = Counter()
        for block,n in obs.items():
            for x in table[bytes(block)]:
                masses[x]+=n
        for a,n in tail.items():
            masses[table[bytes([a])][0]]+=n
        assert sum(masses.values())==1018
        vals = [len(masses)]+[sum(n for _,n in masses.most_common()[len(p):]) for p in P]
        yield label,vals,[certificate(obs,{tuple(t) for t,dst in table.items() if len(t)==2 and t[0]!=t[1]
                                            and all(trial.ABC[x] in p for x in dst)},83) for p in P]


def main():
    start=time.perf_counter()
    result = dict(tiny=tiny())
    target = compile_helper('charts')
    raw,_,chart = trial.eye()
    packet = [trial.admit(r,chart) for r in raw]
    obs = Counter((a,b) for r in packet for a,b in zip(r[::2],r[1::2]))
    tail = Counter(r[-1] for r in packet if len(r)%2)
    assert sum(obs.values())==507 and len(obs)==432 and sum(tail.values())==4
    vals = list(CLS)+[obs[a,b] for a in range(83) for b in range(83)]+[tail[a] for a in range(83)]
    maps,_=audit.transforms()
    expected=list(printed(maps,obs,tail))
    output = subprocess.check_output([str(target)],input=' '.join(map(str,vals)),text=True)
    rows = [list(map(int,row.split())) for row in output.splitlines()]
    assert len(rows)==20000 and all(len(row)==35 for row in rows)
    result['printed']={}
    for label,frequencies,counts in expected:
        j = int(label[-1]=='R')
        row=rows[10000*(label[0]=='C')+signed_index(label[0],-int(label[1:-1]))]
        assert row[4*j:4*j+4]==frequencies
        assert [row[i+3*j:i+3*j+3] for i in (8,17,26)]==counts
        result['printed'][label]=[frequencies,counts]
    result['all']={}
    names=[o+str(q) for o in ('N','R') for q in ('occupied',30,52,67)]
    names += [str(q)+o+test for q in (30,52,67) for o in ('N','R','either')
              for test in ('support','degree','joint')]
    for family,batch in [('D',rows[:10000]),('C',rows[10000:])]:
        result['all'][family]={}
        for name,col in zip(names,zip(*batch)):
            result['all'][family][name]=dict(sorted(Counter(col).items()))
            if name.endswith(('degree','support')):
                continue
            print(family,name,min(col),max(col),col.count(0))
    result['seconds']=time.perf_counter()-start
    trial.save(trial.OUT/'charts.json',result)
    print(result['seconds'])


if __name__=='__main__':
    main()
