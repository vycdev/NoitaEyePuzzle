"""Reproduce the legal-inventory controls without using legal.py."""
from hashlib import sha256
from random import Random
from time import perf_counter
import re
import json
from trial import OUT, MENU, SIZES, book, ABC, route
from replay import permute, SHIFTS


def make(lang,a):
    rng = Random(int.from_bytes(sha256(f'W519|Legal-{lang}-{a}|0'.encode()).digest(),'big'))
    text = book(lang)
    chosen = [rng.choice(range(len(text)+1-n)) for n in SIZES]
    rows = []
    for n,start in zip(SIZES,chosen):
        row = [(text[start+i]+SHIFTS[i%30])%83 for i in route(n,a)]
        rows.append(row)
    before = [r[:] for r in rows]
    ranks = set(range(83))
    for row in rows:
        for i in range(len(row)):
            prev = row[i-1] if i else 66
            if row[i]==prev:
                possible = ranks.difference([prev]+row[i+1:i+2])
                unused = possible.difference(*rows)
                row[i] = rng.choice(sorted(unused or possible))
    for missing in sorted(ranks.difference(*rows)):
        inventory = b''.join(map(bytes,rows))
        eligible = {x for x in ranks if inventory.count(x)>1}
        options = [(i,j) for i,r in enumerate(rows) for j,x in enumerate(r)
                   if x in eligible and (j or missing!=66)]
        i,j = rng.choice(options)
        rows[i][j] = missing
    changes = sum(u!=v for r,s in zip(before,rows) for u,v in zip(r,s))
    return rows,chosen,changes


def main():
    start = perf_counter()
    # Flags 1 for uppercase/space, 2 lowercase, 0 everything else.
    table = [bytes(1 if c.isupper() or c==' ' else 2 if c.islower() else 0
                   for c in (ABC[(v-t)%83] for v in range(83))) for t in SHIFTS]
    visits = []
    for a in MENU:
        paths = []
        for n in SIZES:
            p = route(n,a)
            paths.append([(p.index(i),table[i%30]) for i in range(n)])
        visits.append(paths)
    regex = [re.compile(b'\x01+'),re.compile(b'[\x01\x02]+')]
    def scores(packet):
        result = [[],[]]
        for paths in visits:
            flags = b'\x00'.join(bytes(lookup[row[j]] for j,lookup in path) for row,path in zip(packet,paths))
            for k,rx in enumerate(regex):
                result[k].append(max(map(len,rx.findall(flags)),default=0))
        return result
    out = {}
    for lang in ['EN','FI']:
        for a in MENU:
            arm = lang+'-'+a
            rows,chosen,count = make(lang,a)
            obs = scores(rows)
            trials = [list(map(max,scores(permute(rows,f'W519|LegalN-{arm}|{i}',0,66)))) for i in range(199)]
            hits = [sum(t[k]>=max(obs[k]) for t in trials) for k in range(2)]
            maxima = list(map(max,zip(*trials)))
            win = [[b for b,v in zip(MENU,s) if v==max(s)] for s in obs]
            passed = [w==[a] and (h+1)/200<=.05 for w,h in zip(win,hits)]
            out[arm] = dict(starts=chosen,changes=count,scores=obs,maxnull=maxima,hits=hits,passed=passed)
            print(arm,win,hits,flush=True)
    ref = json.loads((OUT/'legal.json').read_text())
    for arm,values in out.items():
        for key,value in values.items():
            assert ref[arm][key]==value,(arm,key)
    receipt = dict(cases=len(out),fields=sum(map(len,out.values())),seconds=perf_counter()-start)
    print(receipt)
    (OUT/'legal_audit.json').write_text(json.dumps(receipt)+'\n')


if __name__=='__main__':
    main()
