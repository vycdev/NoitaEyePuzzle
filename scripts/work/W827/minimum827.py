"""Compress a simultaneous rejection by covering cheaper prefix vectors."""
from common827 import W,load,save,time,ct,I,D,P,L,pack,TMP,it,rng,HERE
import hashlib

# W814's pure antichain enumerators without loading its unrelated library.
src=(HERE.parent/'W814/minimum.py').read_text()
exec(src[src.index('def cost('):src.index('def minimum(')])
project=ct.CDLL(str(TMP/'cover.dylib')).cover
project.argtypes=[I]*4+[P]*4+[D,ct.POINTER(L),I,P,I,I,I,P,P]
project.restype=I
class Menu:
    def __init__(self,raw,laws,k,limit,plans):
        self.raw,self.laws,self.k,self.limit,self.plans=raw,laws,k,limit,plans
        self.seq=b''.join(plans)
        self.full=b''.join(raw)
        self.cells=[(m,f) for m in range(len(laws)) for f in (1,3)]
    def cut(self,idx,f):
        return [r[f-1:k] for r,k in zip(self.raw,self.plans[idx])]
    def trial(self,idx,m,f,seconds=60):
        start=time.process_time()
        out=(L*4)()
        fits=ct.create_string_buffer((len(self.plans)+7)//8)
        code=project(len(self.laws[m][0]),len(self.raw),self.k,5000000,*self.laws[m],
                     pack(self.cut(idx,f)),seconds,out,f,self.full,len(self.raw[0]),
                     self.limit,len(self.plans),self.seq,fits)
        covered=int.from_bytes(fits.raw,'little')
        if code==1 and out[3]<=self.limit:assert (covered>>idx)&1
        if code!=1:assert not covered
        return [idx,m,f,code,*out,time.process_time()-start],covered

def controls():
    rand=rng('short')
    start=time.process_time()
    checks=successes=0
    for case in range(32):
        n=4
        b=bytes(range(n))
        s,q=[bytes(rand.sample(b,n)) for _ in range(2)]
        raw=[bytes([0,1])+bytes(rand.choices(b,k=3)) for _ in range(3)]
        plans=candidates(raw)
        assert independent(raw)==plans
        mm=Menu(raw,[(b,s,q)],2,3,plans)
        for f in [1,3]:
            possible=0
            for y in it.product(b,repeat=n):
                if sum(i!=j for i,j in zip(y,q))>2:continue
                prefix=[]
                for w in raw:
                    pairs=[(0,0)]*f
                    deck=b
                    for g in w[f-1:]:
                        r=deck.index(g)
                        deck=[deck[j] for j in s]
                        deck[y[r]],deck[q[r]]=deck[q[r]],deck[y[r]]
                        u,v=pairs[-1]
                        pairs.append((u|(1<<r),v|(1<<deck.index(g))))
                    prefix.append(pairs)
                for i,plan in enumerate(plans):
                    u=v=0
                    for h,a in enumerate(plan):
                        x,z=prefix[h][a];u|=x;v|=z
                    if not u&v:possible|=1<<i
            for i in range(len(plans)):
                z,cover=mm.trial(i,0,f)
                assert z[3]==(possible>>i)&1 and not (cover&~possible)
                checks+=1
                successes+=z[3]
    return dict(cases=32,checks=checks,positive=successes,cpu=time.process_time()-start)

def minimize(mm,record):
    # All lengths are paid before trimming the common frame. Start with
    # large feasible witnesses, then visit the cheapest uncovered set.
    known=load('front')['eye']
    order=sorted(mm.cells,key=lambda c:-(next(z['best'] for z in known
                                          if (z['m'],z['f'])==c)+c[1]-1))
    seen=set()
    trials=record['trials']=[]
    universe=(1<<len(mm.plans))-1
    covered=0
    start=time.process_time()
    def probe(i,m,f):
        nonlocal covered
        assert (i,m,f) not in seen
        seen.add((i,m,f))
        left=1750-(time.process_time()-start)
        if left<1:raise TimeoutError
        row,bits=mm.trial(i,m,f,seconds=left)
        new=bits&~covered
        covered|=bits
        trials.append([*row,bin(new).count('1')])
        return row[3]
    full=mm.plans[-1]
    near=[bytes(min(a,11) for a in full)]
    near.extend(full[:i]+b'\0'+full[i+1:] for i,a in enumerate(full) if a)
    for plan in near:
        i=mm.plans.index(plan)
        if (covered>>i)&1:continue
        for m,f in order[:3]:
            if probe(i,m,f)==1:break
        print('seed',list(plan),bin(covered).count('1'),flush=True)
    while covered!=universe:
        gap=universe^covered
        i=(gap&-gap).bit_length()-1
        for m,f in order:
            if (i,m,f) not in seen:probe(i,m,f)
            if (covered>>i)&1:break
        record.update(first=i,plan=list(mm.plans[i]),cost=sum(mm.plans[i]),
                      cpu=time.process_time()-start,covered=bin(covered).count('1'))
        if not (covered>>i)&1:
            z=[r for r in trials if r[0]==i]
            assert len(z)==len(mm.cells)
            record['boundary']=[r[:8] for r in z]
            print('boundary',record['plan'],record['boundary'],flush=True)
            return
        if len(trials)%25<3:
            print(len(trials),record['cost'],record['covered'],record['cpu'],flush=True)
            save('minimum',record)
    raise AssertionError('whole rectangle feasible')

def main():
    summary=dict(controls=controls())
    print(summary,flush=True)
    raw=[w[1:13] for w in W.eyes()[0]]
    plans=candidates(raw)
    assert independent(raw)==plans
    mm=Menu(raw,W.deals(),5,37,plans)
    summary.update(plans=len(plans),sha=hashlib.sha256(mm.seq).hexdigest())
    minimize(mm,summary)
    save('minimum',summary)
if __name__=='__main__':main()
