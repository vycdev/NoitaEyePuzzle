"""All local changes to the word-parity phase at printed punctuation."""
from collections import Counter
import json
from itertools import groupby
import re
import subprocess
import time
from core import run
from log import OUT, SHORT, FULL, RIGHT, data, replay, rng
from skip import projection


def variants(left):
    text=(left.strip()+' '+RIGHT).upper()
    boundaries=[j for j,c in enumerate(text[:-1]) if c in "?,\'"]
    original=replay(text)
    assert len(original) in (127,160)
    noun=[len(re.sub('[^A-Z]','',text[:m.start()])) for m in re.finditer('LANGUAGE',text)]
    assert len(noun)==2
    for mask in range(1<<len(boundaries)):
        phase=0
        result=[]
        for j,c in enumerate(text):
            if c==' ':
                phase^=1
            if j in boundaries and mask>>boundaries.index(j)&1:
                phase^=1
            if c.isalpha():
                flag=int(bool(result) and result[-1]==(c,phase,0))
                result.append((c,phase,flag))
        # Replay toggles by flipping the indicated suffixes of the
        # punctuation-based base schedule, counting only preceding letters.
        check=original.copy()
        for bit,j in enumerate(boundaries):
            if mask>>bit&1:
                p=sum(c.isalpha() for c in text[:j])
                check[p:]=[(x,1-b,f) for x,b,f in check[p:]]
        check=[(x,b,k%2) for (x,b),run in groupby((x,b) for x,b,_ in check)
               for k,_ in enumerate(run)]
        assert check==result
        assert sum(z[2] for z in result) in (3,4)
        yield mask,int(result[noun[0]][1]==result[noun[1]][1]),result


def tests(rows):
    jobs=[]
    for i,(_,_,seq) in enumerate(rows):
        r=rng('punct',i)
        n=len(set(seq))
        t=projection(seq,n)
        labels=r.sample([x for x in range(83) if x!=66],n)
        v=[labels[x] for x in t]
        assert all(x!=y for x,y in zip([66]+v,v))
        # Include every repeated class but leave singletons free.
        k=sum(c>1 for c in Counter(seq).values())
        jobs.append((projection(seq,k),v))
    for replaying in (False,True):
        assert all(a[0]==1 for a in run(jobs,replaying))


if __name__=='__main__':
    start=time.monotonic()
    v=sum([w[1:] for w in data()],[])
    out={}
    budget=900
    for name,left in [('short',SHORT),('full',FULL)]:
        rows=list(variants(left))
        assert len({tuple(seq) for _,_,seq in rows})==len(rows)
        tests(rows)
        out[name]=[]
        for mask,same,seq in rows:
            results=[]
            for h in (8,12,sum(c>1 for c in Counter(seq).values())):
                t=projection(seq,h)
                a,=run([(t,v)])
                results.append([h,*a[:3]])
                if a[0]!=1:
                    break
            if budget>0:
                tic=time.monotonic()
                try:
                    b,=run([(t,v)],True,timeout=budget)
                    assert -1 in [a[0],b[0]] or a[0]==b[0]
                    check=b[:3]
                except subprocess.TimeoutExpired:
                    check=None
                budget-=time.monotonic()-tic
            else:
                check=None
            out[name].append([mask,same,results,check])
            out['seconds']=time.monotonic()-start
            if mask%16==0:
                print(name,mask,results,check,flush=True)
                (OUT/'punct.json').write_text(json.dumps(out)+'\n')
        (OUT/'punct.json').write_text(json.dumps(out)+'\n')
        print(Counter((s,r[-1][0],r[-1][1]) for m,s,r,c in out[name]),flush=True)
