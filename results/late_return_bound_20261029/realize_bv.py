"""Finite-bit-vector exact key realization; complements the integer model."""
from common import *
import argparse
import math
import z3
from validate import physical,recount

def build(pt,S,N,A):
    width=(N-1).bit_length();sort=z3.BitVecSort(width)
    val=lambda x:z3.BitVecVal(x,width)
    s=z3.SolverFor('QF_UFBV');s.set(threads=1,random_seed=256000004)
    V=[z3.Function(f'V{a}',sort,sort) for a in range(A)]
    def inrange(x):return z3.ULT(x,val(N)) if N<(1<<width) else z3.BoolVal(True)
    for a in range(A):
        cells=[V[a](val(i)) for i in range(N)]
        s.add(z3.Distinct(cells))
        s.add(*[inrange(x) for x in cells])
        s.add(z3.UGE(V[a](val(a)),val(A)))
    colors=sorted(set(x for row in S for x in row))
    start={c:z3.BitVec(f'initial{c}',width) for c in colors}
    s.add(z3.Distinct(list(start.values())))
    s.add(*[inrange(x) for x in start.values()])
    cache={}
    for word,cipher in zip(pt,S):
        for c in colors:
            last=max((i for i,x in enumerate(cipher) if x==c),default=-1)
            pos=start[c];prefix=()
            for t in range(last+1):
                if cipher[t]==c:s.add(pos==val(word[t]))
                if t==last:break
                prefix=prefix+(word[t],);key=c,prefix
                if key not in cache:
                    v=z3.BitVec(f'p{len(cache)}',width)
                    s.add(v==V[word[t]](pos),inrange(v));cache[key]=v
                pos=cache[key]
    return s,V,start,len(cache),val

def controls():
    from full_bank_witness import cycle
    pt=[[0,0,0,0],[0,1,0,0]];bad=[[0,1,0,2],[0,3,1,2]]
    receipt=[]
    for N in (4,5,6):
        s,*_=build(pt,bad,N,2);s.set(timeout=10000);assert s.check()==z3.unsat
        k=dict(deck=list(range(N)),read=[0,1],actions=[cycle(N,[0,1,2]),cycle(N,[1,2,3])])
        good=physical(k,pt);s,*_=build(pt,good,N,2);s.set(timeout=10000);assert s.check()==z3.sat
        receipt.append(dict(N=N,positive='SAT',negative='UNSAT'))
    dump('BV_CONTROLS.json',dict(status='PASS',sizes=receipt))

def main(kind,seconds):
    clock('Stage2 BV realization before controls');controls()
    q=json.loads((GEN/'inputs.jsonl').read_text().splitlines()[0]);A=len(q['key']['read']);N=83
    path=GEN/('color_lift_words.json' if kind=='color' else 'partition_optimal_words.json')
    S=json.loads(path.read_text())
    s,V,start,nterms,val=build(q['pt'],S,N,A)
    s.set(timeout=seconds*1000)
    name='BV_REALIZE_'+kind
    dump(name+'_MODEL.json',dict(terms=nterms,N=N,A=A,seconds=seconds,
        input=pin(GEN/'inputs.jsonl'),words=pin(path),code=pin(OUT/'realize_bv.py'),
        scope='exact realization of one source-specific collision word; not S0-law design'))
    (GEN/(name+'.smt2')).write_text(s.sexpr())
    clock(name+' before solve');begin=time.monotonic();r=s.check()
    out=dict(status=str(r),seconds=time.monotonic()-begin,terms=nterms,
             reason=s.reason_unknown() if r==z3.unknown else None,statistics=str(s.statistics()))
    if r==z3.sat:
        m=s.model();inverse=[[m.eval(V[a](val(i))).as_long() for i in range(N)] for a in range(A)]
        U=[[v.index(i) for i in range(N)] for v in inverse]
        colors=set(start);deck=[None]*N
        for c,x in start.items():deck[m.eval(x).as_long()]=c
        rest=iter(x for x in range(N) if x not in colors)
        for i in range(N):
            if deck[i] is None:deck[i]=next(rest)
        key=dict(deck=deck,read=list(range(A)),actions=U)
        actual=physical(key,q['pt']);assert actual==S
        out.update(physical_exact=True,scalars=recount(actual),
            limitation='one supplied source path was used to design the key; no independent-key S0-law or ESCAPE certificate')
        dump('generated/'+name+'_key.json',key)
    dump(name+'.json',out);clock(name+' checkpoint '+str(r))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--kind',choices=['color','partition'],default='color')
    a.add_argument('--seconds',type=int,default=1800);p=a.parse_args();main(p.kind,p.seconds)
