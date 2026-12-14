"""Upper bounds for arbitrary slot maps via nonnegative combinations of inequalities.
No key variables are optimized. Rounded duals are checkable with Python integers.
"""
from collections import Counter
import itertools as it
import random
from time import perf_counter
import warnings

import numpy as np
from scipy.optimize import linprog, OptimizeWarning
from scipy.sparse import coo_matrix
import packing as p
from frequency import sample,copy_packet
import verify_dual

TYPES=['000','001','010','011','012']
SCALE=10**6


def signature(t,abc):
    return sum(int(yes)<<i for i,yes in enumerate((
        t[:3]==abc,t[1:]==abc,t[-1]==abc[0],t[:2]==abc[1:],
        t[2:]==abc[:2],t[0]==abc[2])))


def types(rank):
    return [signature(''.join(z),rank) for z in it.product('012',repeat=4)]


def add(*terms):
    out=Counter()
    for expr,scale in terms:
        for i,k in expr.items():
            out[i]+=k*scale
    return {i:k for i,k in out.items() if k}


def problem(rows,abc,clean):
    classes=Counter(types(abc))
    cons={}
    def row(tag,terms,rhs):
        cons[tuple(tag)]=(tuple(sorted(terms.items())),rhs)
    def mass(y,bit):
        return {(0,y,c):1 for c in classes if c&bit}
    for y in range(82):
        anytype={(0,y,c):1 for c in classes}
        row((0,y),anytype,1)
        row((1,y),{i:-1 for i in anytype},-1)
    for c,n in classes.items():
        row((2,c),{(0,y,c):-1 for y in range(82)},-n)
    obj=Counter()
    for seq in rows:
        symbols=[]
        for i,y in enumerate(seq):
            if i%3==0:
                symbols.append(mass(y,1))
                continue
            h=i%3
            x=seq[i-1]
            z={(h,x,y):1}
            a,b=(4,8) if h==1 else (16,32)
            L,R=mass(x,a),mass(y,b)
            row((3,h,x,y),add((z,1),(L,-1)),0)
            row((4,h,x,y),add((z,1),(R,-1)),0)
            row((5,h,x,y),add((L,1),(R,1),(z,-1)),1)
            if x==y:
                common={j:1 for j in L if j in R}
                row((6,h,x,y),add((z,1),(common,-1)),0)
                row((7,h,x,y),add((common,1),(z,-1)),0)
            if clean:
                # A and B cannot both be markers, likewise C and D.
                eligible=({j:1 for j in L if j not in mass(x,1)} if h==1 else
                          {j:1 for j in R if j not in mass(y,2)})
                row((8,h,x,y),add((z,1),(eligible,-1)),0)
                if h==2:
                    union=mass(x,8|16)
                    row((9,seq[i-2],x,y),add((symbols[-1],1),(z,1),(union,-1)),0)
            symbols.append(z)
            if h==2:
                symbols.append(mass(y,2))
        assert len(symbols)==4*len(seq)//3
        for e in symbols:
            obj.update(e)
        if clean:
            for j,(left,right) in enumerate(zip(symbols,symbols[1:])):
                b=j//4*3
                if j%4==0: tag=(10,seq[b],seq[b+1])
                elif j%4==1: continue  # stronger constraint 9
                elif j%4==2: tag=(11,seq[b+1],seq[b+2])
                else: tag=(12,seq[b+2],seq[b+3])
                row(tag,add((left,1),(right,1)),1)
    return obj,cons


def certify(rows,rank,clean):
    obj,cons=problem(rows,rank,clean)
    tick=perf_counter()
    # Minimize b dot lambda, subject to A^T lambda >= c. Each column
    # of this system is a valid inequality on unknown indicator variables.
    ids={}
    tags=list(cons)
    i,j,z=[],[],[]
    b=[]
    for col,name in enumerate(tags):
        terms,rhs=cons[name]
        b.append(rhs)
        for key,val in terms:
            i.append(ids.setdefault(key,len(ids)))
            j.append(col)
            z.append(-val)
    assert obj.keys()<=ids.keys()
    mat=coo_matrix((z,(i,j)),shape=(len(ids),len(tags))).tocsc()
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',category=OptimizeWarning,message='Unrecognized options.*')
        sol=linprog(b,A_ub=mat,b_ub=[-obj[k] for k in ids],method='highs',
                    options={'time_limit':60,'threads':1})
    if not sol.success:
        return None,None
    cert=[[*k,int(round(v*SCALE))] for k,v in zip(tags,sol.x) if round(v*SCALE)>0]
    rem=Counter(obj)
    for key in rem:
        rem[key]*=SCALE
    value=0
    for *tag,w in cert:
        terms,rhs=cons[tuple(tag)]
        value+=rhs*w
        for key,val in terms:
            rem[key]-=w*val
    final=value+sum(max(0,n) for n in rem.values())
    assert verify_dual.audit(rows,rank,clean,cert,SCALE)==final
    return dict(bound=final//SCALE,scaled=final,inequalities=len(tags),used=len(cert),
                seconds=round(perf_counter()-tick,4)),cert


def validate(rows,q,v,marker,clean):
    inv=p.inverse(q)
    abc=''.join(map(str,p.trits(marker,3,False)))
    sig=types(abc)
    obj,cons=problem(rows,abc,clean)
    active={(0,y,sig[v if k==81 else k]) for y,k in enumerate(inv)}
    count=0
    for r in rows:
        vals=[v if inv[y]==81 else inv[y] for y in r]
        digits=[d for x in vals for d in p.trits(x,4,False)]
        letters=[p.value(digits[j:j+3],False) for j in range(0,len(digits)-2,3)]
        if clean:
            assert all(a!=marker or b!=marker for a,b in zip(letters,letters[1:]))
        count+=letters.count(marker)
        for i,a in enumerate(letters):
            if a==marker and i%4 in (1,2):
                j=i//4*3+i%4
                active.add((i%4,r[j-1],r[j]))
    assert sum(obj[k] for k in active)==count
    for terms,rhs in cons.values():
        assert sum(a for k,a in terms if k in active)<=rhs
    return count


def controls(wires):
    rng=random.Random(p.SEED)
    local=0
    for i in range(27):
        abc=''.join(map(str,p.trits(i,3,False)))
        sig=types(abc)
        for x,y in it.product(range(81),repeat=2):
            digits=p.trits(x,4,False)+p.trits(y,4,False)
            for k,off in [(1,3),(2,2)]:
                e=bool((sig[x] & (4 if k==1 else 16)) and (sig[y] & (8 if k==1 else 32)))
                assert e==(p.value(digits[off:off+3],False)==i)
                local+=1
    # Exhaust all 3-slot sequences through one group including repeated ranks.
    tiny=0
    for j in [0,1,3,5,14]:
        for x,y in [(0,1),(0,40),(23,80)]:
            for dup in (x,y):
                q=list(range(82))
                rows=[list(r) for n in [1,2,3] for r in it.product([x,y,81],repeat=n)]
                validate(rows,q,dup,j,False)
                tiny+=len(rows)
    legal=[]
    for lang,text in enumerate(p.books()):
        for start,rk,spaced in it.product([1,3],[0,1,3,4,5],[0,1]):
            alphabet=rng.sample(p.ALPHA[lang],27)
            pos=alphabet.index(' ')
            alphabet[pos],alphabet[rk]=alphabet[rk],alphabet[pos]
            q=rng.sample(range(82),82)
            dup=rng.randrange(81)
            book=text if spaced else text.replace(' ','')
            packet=sample(rng,book,[4*(len(m)-start)//3 for m in wires])
            rows=[]
            for s in packet:
                x=[alphabet.index(c) for c in s]
                codes=p.pack(x,False,rng.choices([0,1],k=150),dup)
                rows.append(p.apply(codes,q))
            goal=rk if spaced else rng.randrange(27)
            observed=validate(rows,q,dup,goal,spaced)
            assert observed==sum(z.count(alphabet[goal]) for z in packet)
            if len(legal)<2 or lang==1 and len(legal)<4:
                abc=''.join(map(str,p.trits(goal,3,False)))
                result,_=certify(rows,abc,spaced)
                assert result['bound']>=observed
            legal.append(observed)
    return dict(local=local,tiny=tiny,plants=len(legal),solved=4)


def run(wires,decks):
    rng=random.Random(p.SEED)
    out={}
    for start in [1,3]:
        lengths=[4*(len(m)-start)//3 for m in wires]
        src={}
        for tag,text in zip(['EN','FI'],p.books()):
            data=[sample(rng,text,lengths) for _ in range(1999)]
            src[tag]=[sum(s.count(' ') for s in row) for row in data]
            src[tag+'_copy']=[sum(s.count(' ') for s in copy_packet(row,start)) for row in data]
        for deck in ['D9','D']:
            key=deck+'c'+str(start)
            rows=p.ranks(decks[deck],start,wires)
            certs={}
            summary={}
            for clean in [False,True]:
                tag='spaced' if clean else 'all'
                cells={}
                certs[tag]={}
                for t in TYPES:
                    cells[t],certs[tag][t]=certify(rows,t,clean)
                    if cells[t] is None: raise RuntimeError('uncertified, UNKNOWN')
                bound=max(c['bound'] for c in cells.values())
                comparison={k:[min(v),int(np.median(v)),max(v),sum(n<=bound for n in v)]
                            for k,v in src.items()}
                summary[tag]=dict(bound=bound,cells=cells,books=comparison)
                print(key,tag,[c['bound'] for c in cells.values()],comparison,flush=True)
            out[key]=summary
            p.save('proof_'+key+'.json',certs)
    return out


if __name__=='__main__':
    t=perf_counter()
    wires,decks,_=p.inputs()
    out=dict(controls=controls(wires))
    print(out,flush=True)
    out.update(run(wires,decks))
    out['seconds']=round(perf_counter()-t,3)
    p.save('dual.json',out)
    print(out['seconds'])
