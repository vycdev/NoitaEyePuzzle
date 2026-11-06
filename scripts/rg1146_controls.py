"""Exhaustive forward puzzle oracles, proved faults and a disabled-rule mutant."""
import hashlib
import itertools
import json
import random
from rg1146_admin import OUT,dump,clock
from rg1146_model import NAMES,CHAIN,ALIGN,spec,bank,chart,encode,decode,observations
from rg1146_sat import PuzzleSAT


def physical_body(d,key,b,word,previous_last):
    # Direct formula from SPEC1146, independent of slot/emissions/encode.
    result=[]
    face=chart(b,d['n']);public=bank(d['recipe'],d['n'],d['A']);p=d['P']
    for t,a in enumerate(word):
        if t<d['switch']:phase=t%p
        else:
            turns=(t-ALIGN[b])//p;position=t-ALIGN[b]-turns*p
            if d['mode']==0:phase=position
            elif d['mode']==1:phase=(position+turns)%p
            elif d['mode']==2:phase=position if turns%2==0 else p-position-1
            else:phase=(position+sum(range(turns+1)) if turns>=0 else position+turns*(turns+1)//2)%p
        v=(public[a]+key[phase])%d['n']
        if t>=d['switch']:
            v=face[v]
            if d['chained'] and b:v=(v+previous_last)%d['n']
        result.append(v)
    return result


def oracle(d,ct):
    accepted={}
    for key in itertools.product(range(d['n']),repeat=d['P']):
        words=[]
        for b,target in enumerate(ct):
            found=None
            for word in itertools.product(range(d['A']),repeat=len(target)):
                if physical_body(d,key,b,word,ct[b-1][-1] if b else 0)==target:
                    assert found is None # injective emission at every fixed key
                    found=list(word)
            if found is None:break
            words.append(found)
        if len(words)==len(ct):accepted[key]=words
    return accepted


def sat_all(d,ct):
    s=PuzzleSAT(d)
    try:
        for cell in observations(d,ct):s.add(cell)
        accepted={}
        while s.sat():
            model={v for v in s.solver.get_model() if v>0}
            key=tuple(next(k for k in range(d['n']) if s.var(p,k) in model) for p in range(d['P']))
            accepted[key]=decode(d,key,ct)
            s.solver.add_clause([-s.var(p,k) for p,k in enumerate(key)])
        return accepted
    finally:s.close()


def controls():
    clock('Stage2 reduced controls start');rows=[];faults=[];mutants=[]
    for i,name in enumerate(NAMES+[CHAIN]):
        for case in range(6):
            n,p=(5,2) if case%2==0 else (7,3)
            d=spec(name,n,2,period=p,switch=2);r=random.Random(1146000000+i*100+case)
            key=[r.randrange(n) for _ in range(p)]
            words=[[r.randrange(2) for _ in range(length)] for length in (3,4,4)]
            ct=encode(d,key,words) if case<3 else [[r.randrange(n) for _ in range(length)] for length in (3,4,4)]
            expected=oracle(d,ct);actual=sat_all(d,ct)
            assert actual==expected,(name,case,expected,actual)
            digest=hashlib.sha256(json.dumps(sorted((list(k),v) for k,v in actual.items()),sort_keys=True).encode()).hexdigest()
            rows.append(dict(design=name,case=case,n=n,P=p,source_words_per_body=[8,16,16],
                             enumerated_keys=n**p,accepted_keys=len(actual),set_sha256=digest,agrees=True))
        # Independently enumerate missing differences of a two-site bank.
        d=spec(name,7,2,period=2,switch=100);public=bank(d['recipe'],7,2)
        missing=next(v for v in range(7) if all((a-b)%7!=v for a in public for b in public))
        atoms=[dict(body=0,clock=0,glyph=0,phase=0,carry=0),
               dict(body=0,clock=2,glyph=missing,phase=0,carry=0)]
        assert not any((a+k)%7==0 and (b+k)%7==missing for k in range(7) for a in public for b in public)
        for kind,cells in [('MISSING_DIFFERENCE',atoms),('RESET_PIGEONHOLE',[
            dict(body=b,clock=0,glyph=b,phase=0,carry=0) for b in range(3)])]:
            # Exhaust ALL wheel/source assignments before asking SAT.
            proof=all(not all(any((x+k)%7==cell['glyph'] for x in public) for cell in cells) for k in range(7))
            assert proof
            s=PuzzleSAT(d)
            for cell in cells:s.add(cell)
            assert not s.sat();s.close()
            faults.append(dict(design=name,kind=kind,independent_UNSAT_proof=True,production='UNSAT'))
            mutant=PuzzleSAT(d,mutant=True)
            for cell in cells:mutant.add(cell)
            assert mutant.sat();mutant.close()
            mutants.append(dict(design=name,fault=kind,disabled='Repeated observation coupling',production='UNSAT',mutant='SAT'))
        print('CONTROLS',name,'6 complete sets,2 proved faults,2 mutant accepts',flush=True)
    dump(OUT/'SOLVER_CONTROLS1146.json',dict(status='AGREES',reduced_packets=len(rows),rows=rows,
        faults=faults,mutants=mutants,complete_set_disagreements=0,
        independence='All key tuples and every source word per body enumerated with separate physical phase formula. SAT models blocked only by original wheel variables; auxiliary encodings do not duplicate keys.'))
    clock('Stage2 reduced controls complete')


if __name__=='__main__':controls()
