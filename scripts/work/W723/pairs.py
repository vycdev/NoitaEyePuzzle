"""Isolate W683's module named physical from W695's."""
import csv
import io
import itertools
import json
import subprocess
import sys
from pathlib import Path

from boundary import GEN
sys.path.insert(0,str(Path('scripts/work/W683').resolve()))
import bags


def possible(lines,a,b):
    # Cycle: all prefix balances stay in {0,1} or {-1,0}.
    # Fresh: odd prefixes may have either sign but every even prefix balances.
    cyc=fresh=True
    for line in lines:
        lo=hi=x=0
        for v in line:
            if v==a:
                x+=1
                hi=max(x,hi)
            elif v==b:
                x-=1
                lo=min(x,lo)
            if hi>1 or lo < -1:
                return False,False
        cyc &= hi-lo<=1
    return cyc,fresh


def check(items):
    # The 3 argument suppresses W683's optional second cut. Inputs already
    # begin at the first pool visit for either frame.
    data=''.join(' '.join([key,'3']+[v.hex() for v in lines])+'\n'
                 for key,(lines,_,_) in items.items())
    out=subprocess.check_output([GEN/'bags'],input=data,text=True)
    reader=csv.DictReader(io.StringIO(out))
    ans={}
    for key,(lines,n,pools) in items.items():
        assert len(lines)==9 and all(0<=v<n for line in lines for v in line)
        tests={}
        for a,b in itertools.combinations(range(n),2):
            pair=possible(lines,a,b)
            assert pair==tuple(bags.ok(lines,a,b,r) for r in ('cycle','fresh'))
            tests[a,b]=pair
        stats={}
        for rule in ('cycle','partial','fresh'):
            r=next(reader)
            assert (r['setting'],r['rule'])==(key,rule)
            if rule=='partial':
                continue
            index=int(rule=='fresh')
            # Pad to the 82-vertex W683 graph exactly as bags.cpp does.
            padded=[j for j,v in enumerate(r['certificate_in_rank_order']) if v=='1']
            assert len(padded)==int(r['lower'])
            inside=[j for j in padded if j<n]
            for a,b in itertools.combinations(padded,2):
                assert not bags.ok(lines,a,b,rule)
            for a,b in itertools.combinations(inside,2):
                assert not tests[a,b][index]
            def compatible(a,b):
                return tests[a,b][index] if b<n else bags.ok(lines,a,b,rule)
            assert int(r['compatible'])==sum(compatible(a,b) for a,b in itertools.combinations(range(82),2))
            if pools and rule==pools[0]:
                groups=pools[1]
                assert sorted(sum(groups,[]))==list(range(n))
                assert all(tests[a,b][index] for g in groups for a,b in itertools.combinations(sorted(g),2))
                assert len(inside)<=len(groups)
            stats[rule]=dict(clique=inside,lower=len(inside),
                             compatible=sum(p[index] for p in tests.values()),
                             excludes=[a for a in (27,30,37) if a<len(inside)])
        ans[key]=stats
    assert next(reader,None) is None
    return ans


if __name__=='__main__':
    items={k:([bytes.fromhex(v) for v in lines],n,pools)
           for k,(lines,n,pools) in json.load(sys.stdin).items()}
    print(json.dumps(check(items)))
