"""Universal independent SAT check of the Boolean classification."""
from itertools import combinations
from collections import Counter, defaultdict
from time import process_time as cpu
from math import comb
from pysat.solvers import Solver
from transport import load,save,flat,support,witness,restrict
from link import replay

NEW=[44,45,50]
OLD=[c for c in range(54) if c not in NEW]

class Proof:
    def __init__(self,part,model,fixed):
        self.f=Solver(name='g4')
        self.high=54
        self.memo={}
        self.fixed=fixed
        self.cnt=Counter()
        for i,c in enumerate(NEW):
            self.f.add_clause([c+1 if part>>i&1 else -c-1])
        self.true=self.both([])
        node=[-self.true,self.true]
        # Verify the exported circuit has the recorded mask totals by forward flow.
        for c,lo,hi in model['nodes']:
            assert c in OLD
            node.append(self.either([self.both([c+1,node[hi]]),self.both([-c-1,node[lo]])]))
        self.cross,self.false=[node[r] for r in model['roots']]
        def flow(r):
            paths={r:1}
            for c in OLD:
                out=Counter()
                for v,n in paths.items():
                    if v>=2:
                        pos,a,b=model['nodes'][v-2]
                        assert pos>=c
                    if v<2 or pos>c: a=b=v
                    out[a]+=n
                    out[b]+=n
                paths=out
            assert set(paths)<={0,1}
            return paths.get(1,0)
        self.counts=[flow(r) for r in model['roots']]
        exact=self.either([self.both([j+1 for j in range(54) if d>>j&1])
                           for d,*rest in load('loss.json')['cross']['clauses']])
        self.equal(self.cross,exact)
        if part<7: self.equal(self.false,exact)

    def equal(self,a,b):
        if a!=b:
            assert not self.f.solve(assumptions=[a,-b])
            assert not self.f.solve(assumptions=[b,-a])

    def both(self,args):
        items=tuple(sorted(set(args)))
        if len(items)==1: return items[0]
        if items not in self.memo:
            self.high+=1
            v=self.memo[items]=self.high
            self.f.add_clause([v]+[-k for k in items])
            for k in items: self.f.add_clause([-v,k])
        return self.memo[items]

    def either(self,args): return -self.both([-a for a in args])

    def compatible(self,x,y):
        # c+1 means erased. Every surviving pair of slots must have identical
        # equality type, including equality to any named prefix glyph.
        terms=[]
        anonymous=[]
        for c,(a,b) in enumerate(zip(x,y)):
            if a in self.fixed or b in self.fixed:
                if a!=b: terms.append(c+1)
            else: anonymous.append(c)
        for c,d in combinations(anonymous,2):
            if (x[c]==x[d])!=(y[c]==y[d]):
                terms.append(self.either([c+1,d+1]))
        self.cnt['relations']+=1
        return self.both(terms)

def verify_old(proof,data,free):
    anchors=[]
    for group in data:
        # Keep one representative for each old observation.
        anchors.append(list({restrict(x,OLD,free):x for x in group}.values()))
    outcomes=[]
    for i,group in enumerate(anchors[:8]):
        for x in group:
            off=proof.either([proof.compatible(x,y) for g in anchors[8:] for y in g])
            rivals=proof.either([proof.compatible(x,y) for j,g in enumerate(anchors[:8]) if i!=j for y in g])
            outcomes.append(proof.both([off,-rivals]))
    proof.equal(proof.false,proof.either(outcomes))

def verify_new(proof,data,free,part,p,start):
    selected=[c for j,c in enumerate(NEW) if not part>>j&1]
    bank=defaultdict(list)
    for i,g in enumerate(data[:8]):
        for x in g: bank[restrict(x,selected,free)].append((i,x))
    proof.f.add_clause([proof.cross])
    examples=[]
    while proof.f.solve():
        if cpu()-start>1180: raise TimeoutError
        model=set(proof.f.get_model())
        keep=[c for c in range(54) if c+1 not in model]
        # Match a singleton on this mask and forbid every mask it disproves.
        owners={}
        for i,g in enumerate(data[:8]):
            for x in g:
                k=restrict(x,keep,free)
                if k not in owners: owners[k]=(i,x)
                elif owners[k] and owners[k][0]!=i: owners[k]=None
        found=False
        for j,g in enumerate(data[8:],8):
            for y in g:
                key=restrict(y,keep,free)
                match=owners.get(key)
                if not match: continue
                i,x=match
                rivals=bank[restrict(x,selected,free)]
                tie=proof.either([proof.compatible(x,z) for q,z in rivals if q!=i])
                proof.f.add_clause([-proof.compatible(x,y),tie])
                # Align y labels to x on retained cells, then physically replay both.
                inject={v:v for v in proof.fixed}
                for c in keep: assert inject.setdefault(y[c],x[c])==x[c]
                spare=iter(sorted(set(free)-set(inject.values())))
                for v in free:
                    if v not in inject: inject[v]=next(spare)
                z=bytes(inject[v] for v in y)
                assert all(x[c]==z[c] for c in keep)
                for q,orig,sig in ((i,x,x),(j,y,z)):
                    m=(p['offers']+p['off'])[q]
                    w=witness(p['text'],p['wire'],m,data[q][orig],range(54),sig)
                    replay(p['text'],p['wire'],sig,m,w)
                examples.append([i,x.hex(),j,z.hex()])
                found=True
                break
            if found: break
        assert found,keep
        assert not proof.f.solve(assumptions=[c+1 if c+1 in model else -c-1 for c in OLD])
        if len(examples)%20==0: print('progress',part,len(examples),cpu()-start,flush=True)
    return examples

def main():
    start=cpu()
    p=load('inputs.json')
    fixed=set(flat(p['wire']))
    free=sorted(set(range(83))-fixed)
    obj=load('classification.json')
    data=[support(p['text'],p['wire'],m)[0] for m in p['offers']+p['off']]
    stats={}
    for part in reversed(range(8)):
        proof=Proof(part,obj['models'][part],fixed)
        assert proof.counts==list(map(sum,obj['parts'][part]['counts'][:2]))
        examples=[]
        try:
            if part==7: verify_old(proof,data,free)
            else: examples=verify_new(proof,data,free,part,p,start)
        finally:
            proof.f.delete()
        stats[part]=dict(counts=proof.counts,comparisons=proof.cnt['relations'],
                         witnesses=len(examples),examples=examples[:10])
        print(part,proof.cnt,len(examples),cpu()-start,flush=True)
        save('proof.json',dict(parts=stats,cpu=cpu()-start))

if __name__=='__main__': main()
