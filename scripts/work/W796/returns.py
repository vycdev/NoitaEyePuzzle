"""Balanced through one-sided sign laws and signed matched shuffles."""
import itertools
from collections import Counter
import json
import subprocess
import sys
import time
import core as c

COLS = [(q,j,f,d) for q in (50,100) for j in range(4) for f in (1,3)
        for d in range(4 if j<3 else 42)]


def bytes83(v):
    return bytes(list(v)+[83]*(83-len(v)))


def input_row(phase,lang,i):
    rand = c.rng('returns',phase,lang,i)
    tx,_,_ = c.W.plaintext(rand,lang,'N')
    A = len(c.W.TEXT[lang][1])
    retries = 0
    while True:
        S = rand.sample(c.I,83)
        bank = c.m.Banks(S,A)
        if bank.total:
            break
        retries+=1
    verify = i%100==0
    fields = [bytes([A,verify]),b''.join(map(bytes,tx)),bytes(S),bytes(rand.sample(c.I,83))]
    for q in (50,100):
        for j,M in enumerate(c.MOVES+[S]):
            b = c.m.banks(tuple(M),A) if j!=3 else bank
            R,pairs,_ = c.key(rand,M,b,q)
            fields.append(bytes83(R))
            for u in (0,1):
                fields.append(bytes83([83 if p is None else p[u] for p in pairs]))
    return b''.join(fields),retries,verify


def generate():
    tic = time.monotonic()
    p = subprocess.Popen([str(c.TMP/'returns')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    p.stdin.write(b''.join(map(bytes,c.BASE+c.MOVES)))
    retry = checks = 0
    summaries = []
    for lang in ['EN','FI']:
        refs = [Counter() for _ in COLS]
        val = [Counter() for _ in COLS]
        for phase,n,counts in [('ref',4999,refs),('check',500,val)]:
            for i in range(n):
                b,r,check = input_row(phase,lang,i)
                retry += r
                checks += check
                p.stdin.write(b)
                p.stdin.flush()
                vals = list(map(int,p.stdout.readline().split()))
                assert len(vals)==len(COLS)
                for counter,x in zip(counts,vals):
                    counter[x]+=1
                if (i+1)%500==0:
                    print(lang,phase,i+1,round(time.monotonic()-tic,2),flush=True)
        for col,ref,valid in zip(COLS,refs,val):
            summaries.append([lang,*col,sorted(ref.items()),sorted(valid.items())])
    p.stdin.close()
    assert p.wait()==0
    c.m.dump('returns.json',dict(laws=summaries,retries=retry,checked=checks))
    print(len(summaries),checks,retry,time.monotonic()-tic)


def measure(rows):
    by_lag = [sum(row[i]==row[i+lag] for row in rows for i in range(25,len(row)-13))
              for lag in range(2,14)]
    gap = sum(by_lag[::2])-sum(by_lag[1::2])
    pairs = [j-i for row in rows for j in range(27,len(row))
             for i in range(max(j-13,25),min(len(row)-13,j-1)) if row[i]==row[j]]
    assert [pairs.count(k) for k in range(2,14)]==by_lag
    return gap,by_lag


def quantile(counts,k):
    total = 0
    for v,n in counts:
        total+=n
        if total>=k:
            return v
    raise ValueError(k)


def evaluate():
    x = json.loads((c.OUT/'returns.json').read_text())
    laws = x['laws']
    assert len(laws)==432
    gaps = [measure(rows) for _,rows,_ in c.batch()]
    assert len(gaps)==16 and len(set(v for v,_ in gaps))==1
    stat,hist = measure(c.m.scalar.load_trigrams())
    assert all(v==stat and h==hist for v,h in gaps)
    print('statistic',stat,hist)
    rows = []
    constant = Counter()
    for lang,q,j,f,d,ref,own in laws:
        assert sum(n for v,n in ref)==4999 and sum(n for v,n in own)==500
        p = 1+sum(n for v,n in ref if v<=stat)
        cut = quantile(ref,50)
        rejected = sum(n for v,n in own if v<cut)
        if j==3 and d==0:
            constant.update(dict(own))
        rows.append([lang,q,j,f,d,p,cut,rejected,quantile(ref,2500)])
    assert sum(constant.values())==4000
    grouped = []
    for b in [-1]+list(range(42)):
        group = [r for r in rows if (r[2]<3 if b<0 else r[2]==3 and r[4]==b)]
        worst = max(r[5] for r in group)
        threshold = min(r[6] for r in group)
        own = sum(r[7] for r in group)
        controls = sum(n for x,n in constant.items() if x<threshold)
        grouped.append([b,len(group),worst,threshold,own,controls,min(r[8] for r in group),max(r[8] for r in group)])
    c.m.table('return_laws.tsv','lang q stop frame d rank cut rejected median'.split(),rows)
    c.m.dump('return_summary.json',dict(stat=stat,hist=hist,groups=grouped))
    print('overall own',sum(r[7] for r in rows),grouped)


if __name__=='__main__':
    {'generate':generate,'evaluate':evaluate}[sys.argv[1]]()
