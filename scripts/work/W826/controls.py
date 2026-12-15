"""Small exhaustive controls and practice in all 48 cells."""
from itertools import product
from math import gcd
from time import process_time
from types import SimpleNamespace
from collections import Counter
import json
from model import L, base, sd, plants, prepare, original, split, ranks, replay, rng, save, LENGTHS, DEPTHS
from decide import Back, Forward, Budget, Cap


def tiny():
    tally = Counter()
    r = rng('toy')
    def one(f,d,ys,m,u,v,a=None,pre=None):
        A = len(f[0])
        D = [[row.index(y) if y in row else -1 for y in range(A+1)] for row in f]
        c = SimpleNamespace(A=A,F=f,d=d,tape=d,D=D)
        # Reconstruct the history as a string of the last m bits of the letter sequence.
        def ok(first,b):
            for seq in ys:
                hist = '0'*m
                for t,y in enumerate(seq):
                    row = first if not t else (d[t]+u*int(hist,2)+v)%A
                    if y not in f[row]: return False
                    hist = hist[1:]+str(b[f[row].index(y)])
            return True
        truth = {(x,b) for x in range(A+1) if a is None or x==a
                 for b in product((0,1),repeat=A) if (pre is None or
                 all(z<0 or z==w for z,w in zip(pre,b))) and ok(x,b)}
        for alg in (Back,Forward):
            budget = Budget()
            ans = alg(c,ys).decide(m,u,v,budget,a,pre)
            assert ans in truth if truth else ans is None
            tally[alg.__name__+'_splits'] += budget.n
        tally['tests'] += 1
        tally['yes'] += bool(truth)
        tally['unique'] += len(truth)==1
    F = [(0,1),(1,2),(2,0)]
    for m in DEPTHS:
        for xx in product(range(3),repeat=5):
            for d1,d2,v in product(range(2),repeat=3):
                one(F,[1,d1,d2],(xx[:3],xx[3:]),m,1,v)
    tally['grid'] = tally['tests']
    for i in range(1200):
        A = 3+i%4
        f = [r.sample(range(A+1),A) for _ in range(A+1)]
        m,u,v = r.choice(DEPTHS),r.randrange(1,A),r.randrange(A)
        d = [r.randrange(A) for _ in range(18)]
        a = r.randrange(A+1)
        b = [r.randrange(2) for _ in range(A)]
        ys = []
        for p in range(r.randrange(1,5)):
            seq,h = [],0
            for t in range(r.randint(1,18)):
                j = r.randrange(A)
                seq.append(f[(d[t]+u*h+v)%A if t else a][j])
                h = (h*2+b[j])%(2**m)
            ys.append(seq)
        if i%2: ys[-1][-1] = r.randrange(A+1)
        if i%7==0: ys.append(ys[0][:r.randint(1,len(ys[0]))])
        pre = [r.choice([-1,x]) for x in b] if i%3==0 else None
        one(f,d,ys,m,u,v,a if i%5==1 else None,pre)
    toy = SimpleNamespace(A=2,F=F,d=[0,0],D=[[0,1,-1],[-1,0,1],[1,-1,0]],tape=[0,0])
    for alg in (Back,Forward):
        for budget in (Budget(seconds=0),Budget(splits=0)):
            try: alg(toy,[[0,0]]).decide(2,1,0,budget)
            except Cap: tally['caps'] += 1
            else: raise AssertionError
    return dict(tally)


def letters(c,r):
    # W790 controls.py practice(), generalized to EN27 and using actual panel lengths.
    book = base.book(c.lang)
    js = plants.texts(r,book,c)
    for i,n in enumerate(LENGTHS):
        want = n+1-c.frame
        if want>len(js[i]):
            k = r.randrange(len(book)-want)
            js[i].extend(L.text_letters(c,book[k:k+want-len(js[i])]))
        js[i] = js[i][:want]
    for group,col,idx in [(range(9),3,[0,0,0,1,1,1,1,1,1]),
                          (range(3,9),6,[0,1,2,1,1,1]),([4,6,7,8],10,[0,1,1,1]),
                          ([6,7,8],21,[0,1,2]),([0,1,2],25,[0,1,2])]:
        t = col-c.frame
        vals = r.sample(range(c.A),max(idx)+1)
        for i,k in zip(group,idx):
            js[i][:t] = js[group[0]][:t]
            js[i][t] = vals[k]
    return js


def plant(cid,tag='plant',depth=None):
    c = original(cid)
    r = rng(tag,cid,depth)
    js = letters(c,r)
    A = c.A
    m = depth if depth else DEPTHS[cid%3]
    b = [r.randrange(2) for _ in range(A)]
    for seq in js:
        for j in seq[:2]: b[j]=0
    z = b.index(0)
    if 1 not in b:
        b[next(x for x in range(A) if all(x not in s[:2] for s in js))] = 1
    # Different histories ending in the same letter, distinct rows at the next clock.
    js[0][39:42],js[1][39:42] = [z,z,z],[z,b.index(1),z]
    a = [A,0,r.randrange(1,A)][(cid//3)%3]
    u = r.choice([i for i in range(1,A) if (gcd(i,A)>1)==(cid%2==0) and 2*i%A])
    v = r.randrange(A)
    assert 2*u%A and all(b[x]==0 for s in js for x in s[:2])
    return c,js,m,a,u,v,b


def wires_for(c,js,m,a,u,v,b):
    ys = [ranks(c,s,m,a,u,v,b) for s in js]
    wires = [sd.enc_sd(c.B,y,c.frame,[base.C0[p],66,5][:c.frame]) for p,y in enumerate(ys)]
    replay(c,wires,ys,m,a,u,v,b,js)
    return ys,wires


def changed(c,js,m,a,u,v,b):
    # W2 alone uses a different bit at its penultimate read. Pick a column
    # used in a prior message that separates the two next rows observably.
    for j in sorted(set(js[0][:-1])):
        for last in range(c.A):
            js[3][-2:] = [j,last]
            y = ranks(c,js[3],m,a,u,v,b)
            h = sum(b[x]<<i for i,x in enumerate(reversed(js[3][-1-m:-1])))
            t = len(y)-1
            r = (c.tape[t]+v+u*h)%c.A
            other = (c.tape[t]+v+u*(h^1))%c.A
            alt = c.F[other][last]
            if alt not in c.F[r]:
                return j,alt
    raise AssertionError


def run_cases():
    records = []
    for cid in range(48):
        c,js,m,a,u,v,b = plant(cid)
        j,alt = changed(c,js,m,a,u,v,b)
        ys,w = wires_for(c,js,m,a,u,v,b)
        yy = [s[:] for s in ys]
        yy[3][-1] = alt
        ww = [sd.enc_sd(c.B,y,c.frame,w[i][:c.frame]) for i,y in enumerate(yy)]
        assert ww[3][:-1]==w[3][:-1] and ww[3][-1]!=w[3][-1]
        rec = dict(id=cid,m=m,a=a,u=u,v=v,nonunit=gcd(u,c.A)>1,letters=sum(map(len,js)))
        for typ,y,wire in [('ok',ys,w),('late',yy,ww)]:
            check,s = split(c,wire)
            assert check==y and s['status']=='pass' and sum(n>1 for t,n,r in s['events'])==5
            for mode,pre in [('true',b),('single',[-1 if x==j else z for x,z in enumerate(b)]),('open',None)]:
                pair = []
                for alg in (Back,Forward):
                    start = process_time()
                    budget = Budget(4)
                    try:
                        ans = alg(c,y).decide(m,u,v,budget,a if mode!='open' else None,pre)
                    except Cap:
                        raise AssertionError((cid,typ,mode,alg))
                    if ans is not None:
                        replay(c,wire,y,m,ans[0],u,v,ans[1])
                    if typ=='ok' or mode=='true': assert bool(ans)==(typ=='ok')
                    pair.append([int(bool(ans)),budget.n,round(process_time()-start,6)])
                assert pair[0][0]==pair[1][0]
                rec[typ+'_'+mode] = pair
        # A true keyed literal case for every mechanical cell.
        word = L.KEYS[(cid//2)%8]
        alpha = base.keyed(word,c.lang)
        group = word if cid%2 else ('AEIOU' if c.A==27 else 'AEIOUYÅÄÖ')
        keybits = tuple(int(ch in group) for ch in alpha)
        cols = [[alpha.index(c.alpha[j]) for j in s] for s in js]
        ly,lw = wires_for(c,cols,m,c.A,1,0,keybits)
        assert split(c,lw)[1]['status']=='pass'
        records.append(rec)
        if cid%8==7: print(cid+1,'controls',flush=True)
    return records


if __name__=='__main__':
    prepare()
    start = process_time()
    counts = tiny()
    counts['cpu'] = process_time()-start
    print(counts,flush=True)
    save('tiny',counts)
    rows = run_cases()
    save('practice',dict(cases=rows,cpu=process_time()-start-counts['cpu']))
    for k in ('ok_open','late_single','late_open'):
        print(k,sum(r[k][0][0] for r in rows),[sum(r[k][i][1] for r in rows) for i in range(2)])
