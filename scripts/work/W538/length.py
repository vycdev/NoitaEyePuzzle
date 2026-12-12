"""Variable output and all boundary/punctuation masks."""
from collections import Counter, defaultdict
from itertools import product,combinations
import json,time
from screen import PH,OUT,data,NAMES,prepare,rng,tags,canon

def repeats(p):
    best=0
    pairs=[]
    for i,j in combinations(range(len(p)),2):
        k=0
        while k<j-i and j+k<len(p) and p[i+k]==p[j+k]:k+=1
        if k>best:best=k;pairs=[]
        if k==best:pairs.append([i+1,j+1])
    for n in (best,best+1):
        lookup=defaultdict(list)
        for i in range(len(p)-n+1):lookup[tuple(p[i:i+n])].append(i+1)
        hits=sorted([i,j] for l in lookup.values() for i,j in combinations(l,2) if j>=i+n)
        assert hits==(pairs if n==best else [])
    return dict(longest=best,clocks=pairs,min_d=max(0,8-best))

def variants(phrase):
    words=phrase.split()
    for mask in product([0,1],repeat=len(words)):
        s=''.join(w+' '*b for w,b in zip(words,mask))
        assert s.replace(' ','')==phrase.replace(' ','')
        yield s

def test(p,s,t,end):
    n=len(s)
    m=len(t)
    if n+m>end-1:return Counter(overlap=1)
    w=s+t
    y=p[:n]+p[end-1-m:end-1]
    u=s.index('SALAISUU')
    v=n+t.index('SALAISUU')
    stem=y[u:u+8]==y[v:v+8]
    blocks=defaultdict(set)
    for r,c in zip(y,w):
        if c!=' ':blocks[r].add(c)
    ok=all(len(a)==1 for a in blocks.values())
    start=[i for i in range(1,n+1) if s[i-1]!=' ']
    stop=[i for i in range(end-m,end) if t[i-end+m]!=' ']
    ix=start+stop
    letters=w.replace(' ','')
    assert all(p[start[s.replace(' ','').index('SALAISUU')+j]-1]==p[stop[t.replace(' ','').index('SALAISUU')+j]-1] for j in range(8))==stem
    # Compare only equal-rank pairs, via sorted raw clocks.
    ordered=sorted((p[a-1],letters[i]) for i,a in enumerate(ix))
    assert ok==all(a!=b or c==d for (a,c),(b,d) in zip(ordered,ordered[1:]))
    return Counter(eligible=1,letter=int(ok),stem=int(stem),both=int(ok and stem))

def main():
    start=time.perf_counter()
    h,seqs,ends=data()
    for k in range(24):
        g=rng('length',k)
        x,z=PH[::1-2*(k%2)]
        a=g.choice(list(variants(x)))
        b=g.choice(list(variants(z)))
        u=g.sample([i for i in range(83) if i!=h],80)
        indices=iter(canon(tags(x,'V')+tags(z,'V')))
        y=[u[next(indices)] if c!=' ' else u[70] for c in a+b]
        assert prepare.legal(y,h) and test(y,a,b,len(y)+1)['both']
        assert repeats(y)['longest']>=8
        j=len(a)+b.index('SALAISUU')
        y[j]=u[71]
        assert prepare.legal(y,h) and not test(y,a,b,len(y)+1)['stem']
        assert test(y,a,b,len(y))['overlap']
    out={name:repeats(p) for name,p in zip(NAMES,seqs)}
    print({k:v['longest'] for k,v in out.items()})
    for key,(a,b) in zip(('AB','BA'),(PH,PH[::-1])):
        totals=defaultdict(Counter)
        for name,p,ee in zip(NAMES,seqs,ends):
            byend=defaultdict(Counter)
            for s,t in product(variants(a),variants(b)):
                for label,e in ee.items():byend[label].update(test(p,s,t,e))
            out[name][key]=byend
            for label,c in byend.items():totals[label].update(c)
        out[key]=totals
        print(key,dict(totals))
    out['seconds']=time.perf_counter()-start
    print(out['seconds'])
    (OUT/'length.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
