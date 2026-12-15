"""Practice cases only. The Eye inputs are not needed by this script."""
from common import (menu, books, rng, edits, banks, save, count, test, join,
                    Cap, Model, screen, integer, dll, common)
import itertools as it
import time
from collections import Counter
from statistics import median
from operator import itemgetter

def safe(m,R,c):
    land=m.s.index(R[c])
    if land==m.x[c]: land=m.y[c]
    elif land==m.y[c]: land=m.x[c]
    return land not in R

def draw(m,rand):
    a=len(m.x)
    R=banks(m.s,a).draw(rand)
    assert set(R).isdisjoint(m.s[i] for i in R)
    switches=tuple(bool(rand.getrandbits(1)) and safe(m,R,c) for c in range(a))
    return R,switches

def encoder(m,R,on):
    rows=[]
    for c,r in enumerate(R):
        p=list(m.s)
        if on[c]:
            x,y=m.x[c],m.y[c]
            p[x],p[y]=p[y],p[x]
        assert all(p[j]!=r for j in R)
        rows.append(itemgetter(*p))
    def emit(text):
        d=m.b
        out=bytearray()
        for c in text:
            out.append(d[R[c]])
            d=rows[c](d)
        assert not edits.has_double(out)
        return bytes(out)
    return emit

def toy_banks():
    tested=0
    for n in range(1,6):
        for perm in it.permutations(range(n)):
            s=bytes(perm)
            valid=[set(ii) for a in range(n//2+1) for ii in it.combinations(range(n),a)
                   if set(ii).isdisjoint(s[v] for v in ii)]
            for marks in it.product(range(3),repeat=n):
                f={i for i,v in enumerate(marks) if v==1}
                b={i for i,v in enumerate(marks) if v==2}
                truth=Counter(len(u) for u in valid if f<=u and not u&b)
                for a in range(n//2+2):
                    assert count(s,a,bytes(marks))==truth[a]
                    tested+=1
    return tested

def toy_pairs():
    n=4
    a=2
    cards=bytes(range(n))
    letters=list(map(bytes,it.product(range(a),repeat=2)))
    wires=list(map(bytes,it.product(cards,repeat=2)))
    got=Counter()
    for q in it.permutations(cards):
        # Deduplicate the four reorderings within the two given pairs.
        if q[0]>q[2] or q[1]>q[3]: continue
        for seq in it.permutations(cards):
            s=bytes(seq)
            m=Model(cards,s,bytes(q[:2]),bytes(q[2:]))
            truth=set()
            for R in it.permutations(cards,a):
                if not set(R).isdisjoint(s[v] for v in R): continue
                for on in it.product((0,1),repeat=a):
                    if any(enabled and not safe(m,R,c) for c,enabled in enumerate(on)): continue
                    emit=encoder(m,R,on)
                    for x,y in it.product(letters,repeat=2):
                        truth.add((x,y,emit(x),emit(y)))
                    got['legal_keys']+=1
            for u,v in it.product(wires,repeat=2):
                pack=m.pack((u,v))
                for x,y in it.product(letters,repeat=2):
                    target=(x,y,u,v) in truth
                    p=dll.trial(pack,x,y,2,2,0,False)
                    b=dll.trial(pack,x,y,2,2,1,False)
                    assert (p==5)==target and p==b
                    if target:
                        assert dll.split(x,y,2,2,common(u,v))
                    got['yes' if target else 'no']+=1
    return got

def tiny_more():
    # A full truth set for each small model, including repeated uses,
    # an unassigned third reader and both placements of fixed points.
    rand=rng('six')
    total=Counter()
    for i in range(120):
        n=6 if i%2 else 7
        a=3
        def perm():
            return bytes(rand.sample(range(n),n))
        q=perm()
        m=Model(perm(),perm(),q[:a],q[a:2*a])
        x,y=(bytes(rand.choices(range(a if i%3 else 2),k=k)) for k in (6,5))
        all_outputs=set()
        none=set()
        for R in it.permutations(range(n),a):
            if not set(R).isdisjoint(m.s[v] for v in R): continue
            for on in it.product((0,1),repeat=a):
                if any(enabled and not safe(m,R,c) for c,enabled in enumerate(on)): continue
                emit=encoder(m,R,on)
                obs=emit(x),emit(y)
                all_outputs.add(obs)
                if not any(on): none.add(obs)
        for u,v in sorted(all_outputs) or [(perm()[:6],perm()[:5])]:
            for row in [(u,v),(u,v[:-1]+bytes([(1+v[-1])%n]))]:
                spec=m.pack(row)
                for engine in (0,1):
                    assert test(spec,x,y,engine)==(row in all_outputs)
                    assert test(spec,x,y,engine,True)==(row in none)
                total['pass' if row in all_outputs else 'reject']+=1
    return total

def pair_check(m,x,y,u,v,expected):
    # Local support on each side and joint result via the complete pipeline.
    spec=m.pack((u,v))
    text=x+y+x+y
    offsets=(integer*4)(0,64,128,192)
    for engine in (0,1):
        for side in (0,1):
            t=screen(spec,text,offsets,side,64,engine)
            assert t[side]==t[side+2]==65
        lists=([0,128],[64,192])
        sets,n,skipped=join(spec,(u,v),text,lists,engine)
        assert n==4 and len(sets[-1])==4*int(expected)
        assert all(len(s) in (0,4) for s in sets)
        if engine==0:
            previous=sets
        else:
            assert sets==previous
        if expected:
            assert all(len(a)==4 for a in sets)
            try:
                join(spec,(u,v),text,lists,engine,limit=3)
            except Cap:
                pass
            else:
                raise AssertionError('cap ignored')
    return [int(bool(s)) for s in sets]

def full_controls():
    info=[]
    for a in books():
        source,starts,_=books()[a]
        entries=list(menu(a).items())
        for i in range(24):
            name,m=entries[(i%6)*9+(i//6+2*(i%6))%9]
            rand=rng(f'practice/{a}/{i}')
            for attempt in range(1,2001):
                j,k=rand.sample(starts,2)
                x,y=source[j:j+64],source[k:k+64]
                if common(x,y)>2 or not (set(x[:12])&set(x[56:]) and set(y[:12])&set(y[56:])):
                    continue
                R,on=draw(m,rand)
                emit=encoder(m,R,on)
                u,v=emit(x),emit(y)
                if any(test(m.pack((u,v)),x,y,e,True) for e in [0,1]): continue
                # A switch disagreement at the same reader placement. Require
                # a late change in the second panel and the proper split.
                for c in sorted(set(x)&set(y)):
                    if not safe(m,R,c): continue
                    toggle=list(on)
                    toggle[c]=not toggle[c]
                    w=encoder(m,R,toggle)(y)
                    if not 30<=common(v,w)<64: continue
                    if test(m.pack((u,w)),x,y,0): continue
                    break
                else:
                    continue
                break
            else:
                raise AssertionError('no hard negative')
            pair_check(m,x,y,u,v,True)
            switches=pair_check(m,x,y,u,w,False)
            # Same first letter at different readers under the two resets.
            alt=R.copy()
            z=next(t for t in range(a) if t!=x[0])
            alt[x[0]],alt[z]=alt[z],alt[x[0]]
            bad=encoder(m,alt,[False]*a)(x)
            assert u[0]!=bad[0]
            clash=pair_check(m,x,x,u,bad,False)
            assert not any(clash)
            # Same-offset case and simultaneous deck/card renaming.
            p=bytes(rand.sample(range(83),83))
            mapped=m._replace(b=bytes(p[c] for c in m.b))
            for engine in (0,1):
                assert test(m.pack((u,u)),x,x,engine)
                assert test(mapped.pack(tuple(bytes(p[c] for c in t) for t in (u,v))),x,y,engine)
            info.append([a,name,attempt,sum(on),common(v,w),switches])
    return info

def fork_edits():
    out=[]
    for a in books():
        source=books()[a][0]
        models=list(menu(a).values())
        for k in range(1,5):
            rand=rng(f'edits/{a}/{k}')
            values=[]
            for i in range(2000):
                m=models[i%len(models)]
                R,on=draw(m,rand)
                fn=encoder(m,R,on)
                x,y=edits.make_pair(rand,source,k)
                u,v=fn(x)[20:],fn(y)[20:]
                diff=bytes(i!=j for i,j in zip(u,v))
                t=edits.xq(diff,4)
                assert diff[0] and (t or 41)==next((j for j in range(1,41) if u[j:j+4]==v[j:j+4]),41)
                values.append(t or 41)
            out.append([a,k,median(values),sum(t<=4 for t in values),values.count(41)])
    return out

if __name__=='__main__':
    t=time.process_time()
    checks=dict(banks=toy_banks(),four=toy_pairs(),more=tiny_more())
    print(checks,flush=True)
    for a in books():
        for m in menu(a).values():
            assert count(m.s,a)==banks(m.s,a).total>0
    checks['pairs']=full_controls()
    print('pairs',len(checks['pairs']),flush=True)
    checks['edits']=fork_edits()
    checks['cpu']=time.process_time()-t
    print(checks['edits'],checks['cpu'])
    save('controls.json',checks)
