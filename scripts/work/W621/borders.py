"""Word boundary test with bitset filters over all starts."""
import link as c
from collections import Counter
import itertools as it
import time,subprocess,json
from pathlib import Path
gen=Path('generated/work_W621')


def direct(words,rows):
    data=[' '.join(words),str(len(rows))]+[' '.join(map(str,[len(row)]+list(row))) for row in rows]
    raw=subprocess.check_output([gen/'borders'],input='\n'.join(data).encode())
    hits={tuple(map(int,line.split())) for line in raw.splitlines()}
    assert len(hits)==raw.count(b'\n')
    return hits


def bitsets(words,rows):
    s=''.join(words)
    length=len(s)+len(words)-1
    ends=set(it.accumulate(map(len,words)))
    # eq[d][h] marks starts where retained slot h has the same observed
    # value as current slot d, regardless of earlier ignored sites.
    eq=[[0]*d for d in range(length)]
    valid=[0]*length
    where=[]
    for p,x in enumerate(rows):
        for j in range(len(x)):
            bit=1<<len(where);where.append((p,j))
            for d,y in enumerate(x[j:j+length]):
                valid[d]|=bit
                for h in range(d):
                    if x[j+h]==y:eq[d][h]|=bit
    positions={}
    found=set()
    def visit(i,d,live,last,flag,mask,pad):
        if i==len(s):
            while live:
                b=live&-live
                p,j=where[b.bit_length()-1]
                found.add((p,j,mask,pad));live^=b
            return
        for k in ([d,d+1] if i in ends else [d]):
            bits=valid[k]&live
            if not bits:continue
            unused=bits
            for h in positions.values():
                unused&=~eq[k][h]
                if not unused:break
            for w in (1,2):
                if i+w>len(s):break
                key=s[i:i+w]
                f=1-flag if key==last else 0
                v=key,f
                old=positions.get(v)
                match=unused if old is None else bits&eq[k][old]
                if match:
                    positions[v]=k
                    visit(i+w,k+1,match,key,f,mask|((w-1)<<i),pad|((k-d)<<i))
                    if old is None:del positions[v]
                    else:positions[v]=old
    visit(0,0,(1<<len(where))-1,None,0,0,0)
    return found


def sizes(words):
    s=''.join(words)
    ends=set(it.accumulate(map(len,words)))
    d=[Counter() for _ in range(len(s)+1)];d[0][0]=1
    for i in range(len(s)):
        for w in (1,2):
            if i+w>len(s):continue
            for n,m in d[i].items():
                d[i+w][n+1]+=m
                if i in ends:d[i+w][n+2]+=m
    return d[-1]


def decode(words,lock,row,hit):
    p,j,mask,skips=hit
    start=sum(map(len,words[:lock]))
    end=start+len(words[lock])
    s=''.join(words)
    i=0;last=None;t=[];y=[];outside=[]
    while i<len(s):
        w=1+(mask>>i&1)
        j+=skips>>i&1
        z=s[i:i+w]
        flag=1-flag if z==last else 0
        t.append((z,flag));y.append(row[j])
        outside.append(i>=end or i+w<=start)
        last=z;i+=w;j+=1
    return t,y,outside


def profile(v,rows):
    start=time.monotonic()
    hits=direct(v,rows)
    print('direct',len(hits),time.monotonic()-start,flush=True)
    other=bitsets(v,rows)
    assert hits==other
    cut=sum(1<<(i-1) for i in it.accumulate(map(len,v[:-1])))
    hist=Counter((bool(m&cut),bool(g)) for _,_,m,g in hits)
    print(hist,time.monotonic()-start,flush=True)
    return hits,cut


if __name__=='__main__':
    rows=c.base.eyes()
    for words in c.source():profile(words,rows)
