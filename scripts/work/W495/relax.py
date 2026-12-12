"""Finite relaxations of the single-chart requirement. No chart optimization."""
from replay import *

def segments(s,g):
    # Maximal-prefix split. Every subinterval of a compatible interval works.
    start=0
    count=1
    for j in range(len(s)):
        if any((s[i]==s[j])!=(g[i]==g[j]) for i in range(start,j)):
            start=j
            count+=1
    # Shortest path on intervals, validity by previous-distance coding.
    dp=[0]
    for j in range(1,len(s)+1):
        dp.append(1+min(dp[i] for i in range(j)
                       if previous(s[i:j])==previous(g[i:j])))
    assert dp[-1]==count
    return count

def evaluate(s,g):
    assert len(s)==len(g)==37
    zones=[0]*9+[1]*19+[2]*9
    broken=Counter()
    for i in range(len(g)):
        for j in range(i):
            if g[j]==g[i] and s[j]!=s[i]:
                broken[str(zones[j])+str(zones[i])]+=1
    def allowed(a,b):
        return len(set(zip(g[a:b],s[a:b])))==len(set(g[a:b]))
    left=allowed(0,9)
    right=allowed(28,37)
    train=allowed(0,28)
    full=allowed(0,37)
    assert (left,right,train,full)==(not broken['00'],not broken['22'],
        not (broken['00']+broken['11']+broken['01']),not broken)
    same=lambda a,b:previous(s[a:b])==previous(g[a:b])
    return dict(injective_legs=int(same(0,9) and same(28,37)),
                homo_first=int(left),homo_legs=int(left and right),
                homo_train=int(train),homo_full=int(full),
                segments=segments(s,g),broken=broken)

def controls(g):
    # Canonical renaming with a second sign for a repeated source token.
    w=[x+5 for x in g]
    a=evaluate(w,g)
    assert a['segments']==1 and a['homo_full'] and a['injective_legs']
    w[1]=w[0]
    b=evaluate(w,g)
    assert b['homo_full'] and not b['injective_legs'] and b['segments']==3
    w[7]=-1
    c=evaluate(w,g)
    assert not c['homo_first'] and not c['homo_full']
    return [a,b,c]

def summarize(items):
    return dict(n=len(items),**{k:sum(item[k] for item in items) for k in
                ('injective_legs','homo_first','homo_legs','homo_train','homo_full')},
                segments=Counter(x['segments'] for x in items),
                broken=sum((x['broken'] for x in items),Counter()),
                conflicts=Counter(sum(x['broken'].values()) for x in items))

def run(groups,g,mode,hits):
    pattern=previous(g[:9])
    assert pattern==previous(g[-9:])
    pairs=[(i,j) for i in range(9) for j in range(i) if g[i]==g[j]]
    found=[]
    allitems=[]
    whole=[]
    lookup=set(map(tuple,hits))
    for r,row in enumerate(groups,1):
        tok,cuts,pos=tape(row,mode)
        for i in range(len(tok)-8):
            # Two independent shape enumerators. Predecessor code clipped to window.
            if all(tok[i+j]==tok[i+k] for j,k in pairs):
                if len(set(tok[i:i+9]))==len(set(g[:9])):
                    found.append((r,i,cuts.get(i)))
            if (r,i) in lookup:
                item=evaluate(tok[i:i+37],g)
                allitems.append(item)
                if i in cuts and i+28 in cuts:
                    whole.append(dict(**item,runo=r,word=cuts[i]))
        p=previous(tok)
        check=[i for i in range(len(p)-8) if p[i+5]==pattern[5] and
               [x if x<=k else 0 for k,x in enumerate(p[i:i+9])]==pattern]
        assert check==[i for rr,i,w in found if rr==r]
    assert len(allitems)==len(hits)
    return dict(shape=len(found),whole_shape=sum(w is not None for r,i,w in found),
                locations=found,all=summarize(allitems),whole=summarize(whole),cases=whole)

if __name__=='__main__':
    start=time.monotonic()
    g=eye()
    out=dict(controls=controls(g))
    for lang in BOOKS:
        groups=independent(lang)
        for mode in range(2):
            counts,hits=recount(groups,mode,g)
            obj=run(groups,g,mode,hits)
            print(lang,mode,{k:v for k,v in obj.items() if k!='locations'},flush=True)
            out[lang+str(mode)]=obj
    out['seconds']=time.monotonic()-start
    save('relax.json',out)
