from common import *
from main import direct
from functools import lru_cache
from itertools import combinations_with_replacement
from bisect import bisect_right
from time import perf_counter

def layers(bags):
    result={}
    for i,bag in enumerate(bags):
        used={}
        for x in bag:
            k=used.get(x,0)+1
            used[x]=k
            result[x,k]=result.get((x,k),0)|(1<<i)
    return result

def pop(m):
    return bin(m).count('1')

def costs(bags):
    l=len(bags[0])
    f=len(bags)
    bits=layers(bags)
    shared=tuple(sorted(x for x in bits.values() if x&(x-1)))
    return bound(l,f,shared)

@lru_cache(None)
def bound(l,f,shared):
    saving=sum(v-1 for v in sorted(map(pop,shared),reverse=True)[:l])
    value=(f-1)*l-saving
    # Prefer private copies for residual requirements. If a residual
    # uses a shared layer twice, the true required size can only decrease.
    rows=tuple(tuple(i for i in range(f) if s>>i&1) for s in shared)
    def feasible(k,quota,left):
        if max(quota)<=0:return True
        if sum(quota)<=left:return True
        if not left or k==len(rows):return False
        if len(rows)-k<=left and sum(quota)>left+sum(len(v)-1 for v in rows[k:]):return False
        rest=quota.copy()
        for i in rows[k]:rest[i]=max(0,rest[i]-1)
        if feasible(k+1,rest,left-1):return True
        return feasible(k+1,quota,left)
    for d in range((value+f-1)//f,l+1):
        if feasible(0,[l-d]*f,l):
            return value,d
    raise AssertionError

def assignments(z,sizes,keys):
    groups={}
    at=0
    for l,x in zip(sizes,keys):
        groups.setdefault(x,[]).append((at,z[at:at+l]))
        at+=l
    return [v for v in groups.values() if len(v)>1]

def target(bags,radius,rand):
    items=list(layers(bags).items())
    rand.shuffle(items)
    items.sort(key=lambda x:-pop(x[1]))
    l=len(bags[0])
    if radius is None:return bytes(k[0] for k,v in items[:l])
    # Try a balanced allocation. Require an exact lower bound before
    # recording the resulting witness.
    left=[l-radius]*len(bags)
    bag=[]
    for _ in range(l):
        scores=[sum(max(0,q)**3 for i,q in enumerate(left) if m>>i&1) for k,m in items]
        (x,t),m=items.pop(scores.index(max(scores)))
        bag.append(x)
        for i in range(len(bags)):left[i]-=int(bool(m>>i&1))
    if max(left)>0:return None
    return bytes(bag)

def realize(z,groups,head,radius,rand):
    out=list(z)
    for group in groups:
        bags=[b for at,b in group]
        t=target(bags,radius,rand)
        if t is None:return None
        for at,b in group:
            ids=list(range(len(b)))
            rand.shuffle(ids)
            need=Counter(t)
            replace=[]
            for j in ids:
                if need[b[j]]:need[b[j]]-=1
                else:replace.append(j)
            missing=list(need.elements())
            rand.shuffle(missing)
            assert len(replace)==len(missing)
            for k,x in zip(replace,missing):out[at+k]=x
    if not legal(head,out):return None
    return bytes(out)

def tiny():
    cases=0
    for l in range(1,5):
        opts=list(combinations_with_replacement(range(3),l))
        diff={(x,y):sum((Counter(x)-Counter(y)).values()) for x in opts for y in opts}
        for f in range(2,5):
            for bags in combinations_with_replacement(opts,f):
                expected=tuple(min(fun(diff[x,y] for x in bags) for y in opts) for fun in (sum,max))
                assert costs(bags)==expected
                cases+=1
    return cases

def run():
    start=perf_counter()
    test=tiny()
    head,eye,_=eyes()
    ref=json.loads((OUT/'repair.json').read_text())['results']
    data=[]
    for h,lang in enumerate(BOOKS):
        b=Book(verse(lang))
        totals,sizes,keys,windows=b.windows()
        for t,win in enumerate(windows):
            a,p=divmod(t,9)
            z=eye[p]
            hist=[Counter(),Counter()]
            rows=[]
            for i,j,_ in win:
                g=assignments(z,sizes[i:j],keys[a][i:j])
                pairs=[costs([v for at,v in group]) for group in g]
                s=sum(x for x,y in pairs)
                r=max(y for x,y in pairs)
                hist[0][s]+=1;hist[1][r]+=1
                rows.append((s,r,i,j))
            assert hist[0]=={int(k):v for k,v in ref[18*h+t]['hist'][0].items()}
            samples=[]
            for mode in range(2):
                rand=rng('tight',36*h+2*t+mode)
                lower=min(hist[mode])
                best=None
                trials=0
                for s,r,i,j in sorted(rows,key=lambda x:(x[mode],x[1-mode],x[2])):
                    if best and (s,r)[mode]>=best[0]:break
                    g=assignments(z,sizes[i:j],keys[a][i:j])
                    for trial in range(200):
                        trials+=1
                        y=realize(z,g,head,r if mode else None,rand)
                        if y is None or not direct(y,b.words[i:j],a):continue
                        changes=[[k,v] for k,v in enumerate(y) if v!=z[k]]
                        at=0
                        count=[]
                        for l in sizes[i:j]:
                            count.append(sum(z[k]!=y[k] for k in range(at,at+l)))
                            at+=l
                        assert [sum(count),max(count)][mode]==(s,r)[mode]
                        run=bisect_right(b.ends,i)
                        best=[(s,r)[mode],run+1,i-([0]+b.ends)[run],j-i,changes,max(count)]
                        break
                    if best and best[0]==lower:break
                samples.append([lower,best,trials])
            print(lang,t,[(v,w[0] if w else None,trials) for v,w,trials in samples],perf_counter()-start,flush=True)
            data.append([hist[1],samples])
    save('strict.json',dict(tiny=test,data=data,seconds=perf_counter()-start))
if __name__=='__main__':run()
