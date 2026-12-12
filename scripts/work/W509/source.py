"""Source-backed variants. Test local necessities before joining spans."""
from windows import *
from bisect import bisect_left
from itertools import accumulate
import re, unicodedata

C,D='POHJANAKKA','LOUHI'+B
U,V,W=T+'EN',T+'ENAMPUMISEN','KUNAMMUTJOUTSENENJOESTA'
titles=(A,B,C,D)
tasks=(T,U,V,W)
def words():
    raw=(ROOT/FI).read_text(encoding='utf-8-sig').splitlines()
    def normalize(s):
        return ''.join(re.findall('[A-ZÅÄÖ]+',unicodedata.normalize('NFC',s.upper())))
    full=normalize(''.join(raw[5768:5773]))
    assert full==D+'HÄNPÄTUONSANOIKSIVIRKKIÄSKENANNANTYTTÄRENISEKÄNUORENMORSIAMEN'+W
    out=Counter()
    for verse_words in verse():
        text=''.join(verse_words)
        boundary=set(accumulate(map(len,verse_words)))|{0}
        for s in titles+tasks+(full,):
            out[s]+=sum(i+len(s) in boundary and text.startswith(s,i) for i in boundary)
    return full,out

def audit(w,g):
    # Sign-position direction: inspect only repeated glyph pairs, plus triples of a letter.
    eq=matrix(g)
    if any(w[i]!=w[j] for i,j in eq): return False
    for letter in set(w):
        ix=[i for i,c in enumerate(w) if c==letter]
        if len(ix)>2 and any((i,j) not in eq and (i,k) not in eq and (j,k) not in eq
                             for i,j,k in combinations(ix,3)): return False
    return True

def bank(bodies,s):
    data=[]
    counts=Counter()
    key=partition(tags(s,'',False))
    for p,b in enumerate(bodies):
        good=[]
        for i,u in starts(b,len(s),False):
            counts['all']+=1
            ok=free(s,u)
            assert ok==audit(s,u)
            exact=partition(u)==key
            assert exact==(ok and local(s,u))
            if ok:
                good.append((i,u))
                counts['free']+=1
                counts['alternating']+=exact
        data.append(good)
    return data,counts

def joint(a,t,u,v,keys):
    w=a+t
    g=u+v
    ok=free(w,g)
    assert ok==audit(w,g)
    alt=partition(g) in keys
    assert (ok,alt)==check(a,t,u,v)
    return ok,alt,sum(s in u for s in v)

def scan(bodies,a,t,left,right):
    keys=variants(a,t)
    base=[partition(tags(a,t,r)) for r in (False,True)]
    cnt=Counter()
    hits=[]
    for p,b in enumerate(bodies):
        space=max(0,len(b)-len(a)-len(t))
        cnt['all']+=space*(space+1)//2
        for (x,u),(y,v) in product(left[p],right[p]):
            if y<x+len(a): continue
            cnt['both_local']+=1
            ok,alt,reuse=joint(a,t,u,v,keys)
            if ok:
                cnt['free']+=1
                cnt['free4']+=reuse>=4
                cnt['phase']+=alt
                cnt['phase4']+=alt and reuse>=4
                key=partition(u+v)
                for k,mode in zip(base,('carry','reset')):
                    cnt[mode]+=key==k
                    cnt[mode+'4']+=key==k and reuse>=4
                hits.append([p,x,y,reuse,alt])
    return dict(counts=cnt,hits=hits)

def plants(a,t):
    n=len(a)
    for reset in (False,True):
        k=list(partition(tags(a,t,reset)))
        v=[66]+k[:n]+[81,82]+k[n:]
        b=[v]
        hit=scan(b,a,t,bank(b,a)[0],bank(b,t)[0])
        assert [0,1,n+3,sum(s in k[:n] for s in k[n:]),True] in hit['hits']
        v[n+3]=v[1]
        assert a[0]!=t[0] and not joint(a,t,v[1:n+1],v[n+3:],variants(a,t))[0]
        j=next(j for j in range(len(t)) if t[j] in t[:j])
        k[n+j]=k[n+t.index(t[j])]
        assert joint(a,t,k[:n],k[n:],variants(a,t))[:2]==(True,False)

if __name__=='__main__':
    tic=time.monotonic()
    full,occ=words()
    b,_,_=load()
    data={}
    result=dict(verse=occ,local={},joint={})
    for s in titles+tasks+(full,):
        data[s],cnt=bank(b,s)
        result['local'][s]=cnt
        print(s,len(s),occ[s],cnt)
    true=[66]+list(partition(tags(full,'',False)))
    assert bank([true],full)[1]['alternating']==1
    true[2]=true[1]
    assert not bank([true],full)[1]['free']
    for a,t in product(titles,tasks):
        plants(a,t)
        res=scan(b,a,t,data[a],data[t])
        result['joint'][a+' '+t]=res
        print(a,t,res['counts'])
    result['seconds']=time.monotonic()-tic
    print(result['seconds'])
    (OUT/'source.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
