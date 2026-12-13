"""Coalescing the three source hyphens, with exact finite word-order replay."""
import time, json
from itertools import product
from collections import Counter
from replay import intro, tail, pattern, data, failure, OUT


def choices():
    for mask in product([0,1],repeat=3):
        a,b=[s.split() for s in intro]
        if mask[0]: a[2:4]=['WELLHIDDEN']
        if mask[2]: b[2:4]=['INPROGRESS']
        if mask[1]: b[1:3]=[b[1]+b[2]]
        yield ''.join(map(str,mask)),a,b


def patterns(a,b):
    # Positions of NEW, NEW, A, A determine every equality edge.
    for i,j,f,g in product(range(len(a)),range(len(b)),range(len(a)),range(5)):
        if i==f: continue
        x=a[:]
        y=b[:]
        z=tail[1].split()
        x.remove('NEW')
        x.remove('A')
        x=[('NEW' if k==i else 'A' if k==f else x.pop(0)) for k in range(len(a))]
        y.insert(j,y.pop(0))
        z.insert(g,z.pop(1))
        yield x+tail[0].split()+z+y+tail[0].split()+z


def check(u,v,w,forms):
    m,n=len(u),len(v)
    one=len(set(u))==m and len(set(v))==n and len(set(u)&set(v))==1
    ok=(one and not set(v)&set(w) and not set(u)&set(w[:2])
        and len(set(u)&set(w[2:]))==1)
    exact=ok and u[1]==v[0] and u[0]==w[3]
    full=u+w+v+w
    assert (failure(forms[0],full)[1]==len(full))==exact
    assert sum(failure(z,full)[1]==len(full) for z in forms[1:])==int(ok)
    return one,ok,exact


def main():
    start=time.monotonic()
    x=data()
    pairs=[]
    for p,u in x.items():
        for q,v in x.items():
            if p==q: continue
            for i in range(len(u)-6):
                w=u[i:i+7]
                if len(set(w))!=7: continue
                for j in range(len(v)-6):
                    if v[j:j+7]==w: pairs.append((p,i,q,j,w))
    assert len(pairs)==178
    ans={}
    for mask,a,b in choices():
        m,n=len(a),len(b)
        literal=pattern([' '.join(a)]+tail+[' '.join(b)]+tail,'words')
        forms=[literal]+list(patterns(a,b))
        w=pattern(tail,'words')
        assert check(a,b,w,forms)==(True,True,True)
        assert check(a,['OTHER']+b[1:],w,forms)==(False,False,False)
        stats=Counter()
        hits=[]
        for p,i,q,j,w in pairs:
            if i<m or j<n: continue
            u=x[p][i-m:i]
            v=x[q][j-n:j]
            one,ok,exact=check(u,v,w,forms)
            for tag in ['independent']+(['equal'] if i-m==j-n else []):
                stats[tag]+=1
                if one: stats[tag+'_one']+=1
                if ok: stats[tag+'_reordered']+=1
                if exact: stats[tag+'_exact']+=1
            if i-m==j-n and i-m in (0,23): stats['anchor'+str(i-m+1)]+=1
            if ok: hits.append([p,i-m+1,q,j-n+1,exact])
        ans[mask]=dict(widths=[m,n],patterns=len(forms)-1,counts=stats,hits=hits)
        print(mask,stats,len(hits))
    ans['seconds']=time.monotonic()-start
    print(ans['seconds'])
    (OUT/'hyphens.json').write_text(json.dumps(ans,indent=1)+'\n')


if __name__=='__main__': main()
