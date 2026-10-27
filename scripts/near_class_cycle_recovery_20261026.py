"""Synthetic-only known-plaintext cycle-coordinate and discrepancy experiments."""
from collections import Counter, defaultdict
import itertools
import json
import math
import random
import subprocess
import sys
import time
import near_class_cycle_view_20261026 as f

def inverse(s):
    q=[0]*len(s)
    for i,x in enumerate(s):q[x]=i
    return q
def packet(path,ct,pt,a,n=83):
    with path.open('x') as out:
        out.write(f'{n} {a} {len(ct)}\n')
        for c,p in zip(ct,pt):out.write(f'{len(c)}\n'+ ' '.join(map(str,c))+'\n'+' '.join(map(str,p))+'\n')
def hint(path,q,r,ts=None,assigned=0):
    ts=ts or [[-1,-1] for _ in r]
    with path.open('x') as out:out.write(' '.join(map(str,q+r+[v for x in ts for v in x]+[assigned]))+'\n')
def key_from_result(v):return dict(S=inverse(v['Q']),read=v['read'],transpositions=v['transpositions'])
def run(stem,ip,hp,seconds=30,qrep=0,rrep=0):
    cp=f.clock('Before discrepancy '+stem)
    if cp['remaining_seconds']<seconds+600:raise TimeoutError('Closeout reserve')
    op=f.GEN/'solver'/f'{stem}.json';lp=op.with_suffix('.log');assert not op.exists()
    with lp.open('x') as log:
        child=subprocess.Popen([str(f.GEN/'solver/solver.exe'),str(ip),str(hp),str(op),str(seconds),str(qrep),str(rrep)],stdout=log,stderr=subprocess.STDOUT,cwd=f.GEN/'solver')
        begin=f.awake()
        while child.poll() is None:
            time.sleep(.15)
            if f.awake()-begin>seconds+60:child.terminate();child.wait();raise TimeoutError('own-child awake watchdog')
    assert child.returncode==0,lp.read_text();v=f.read(op)
    f.put(f.OUT/'seals'/f'{stem}.json',dict(packet=f.pin(ip),hint=f.pin(hp),output=f.pin(op),budget=seconds,qrep=qrep,rrep=rrep,clock=f.clock('Sealed discrepancy '+stem)))
    print(json.dumps(dict(id=stem,**{k:x for k,x in v.items() if k not in ['Q','read','transpositions']})),flush=True)
    return v
def verify(v,pt,ct,n=83):
    if v['status']!='SAT':return False
    k=key_from_result(v);assert f.legal(k,n) and f.physical(k,pt,n)==ct
    # Independent inverse decoding checks all latent text positions too.
    dec=[]
    for row in ct:
        d=list(range(n));p=[]
        for c in row:
            b=k['read'].index(d.index(c));p.append(b);x,y=k['transpositions'][b];old=d;d=[old[k['S'][y if u==x else x if u==y else u]] for u in range(n)]
        dec.append(p)
    assert dec==pt;return True
def development():
    f.functions();rng=random.Random(f.SEED+41000);rows=[]
    for lang in ['en','fi']:
        c=f.corpus(lang);pt=f.source(c,rng);k=f.key(rng,len(c['alphabet']));ct=f.physical(k,pt);stem='dev_'+lang
        ip=f.GEN/'solver'/f'{stem}.txt';hp=ip.with_suffix('.hint');packet(ip,ct,pt,len(c['alphabet']));hint(hp,inverse(k['S']),k['read']);f.put(f.GEN/'evaluator'/f'{stem}.json',dict(plaintext=pt,key=k,ciphertext=ct))
        v=run(stem,ip,hp,30);ok=verify(v,pt,ct);rows.append(dict(language=lang,success=ok,**{x:y for x,y in v.items() if x not in ['Q','read','transpositions']}))
    f.put(f.OUT/'DEVELOPMENT_B.json',dict(rows=rows,clock=f.clock('Part B development checkpoint')))

def controls_b():
    f.functions();rng=random.Random(f.SEED+42000);rows=[]
    for i in range(32):
        n=6 if i<24 else 83;a=3 if n==6 else (27 if i%2==0 else 30)
        pt=[[rng.randrange(a) for _ in range(12 if n==6 else 110)] for _ in range(3 if n==6 else 9)]
        k=f.key(rng,a,n);ct=f.physical(k,pt,n);ip=f.GEN/'solver'/f'control_{i}.txt';hp=ip.with_suffix('.hint');packet(ip,ct,pt,a,n)
        # Supplied-full-key checks every code path in simulation and legality.
        hint(hp,inverse(k['S']),k['read'],k['transpositions'],(1<<a)-1)
        v=run(f'control_{i}',ip,hp,2);assert verify(v,pt,ct,n);rows.append(dict(case=i,n=n,kind='full_key',seconds=v['awake_seconds']))
        if i<12:
            # Release a single active action; exhaustive finite oracle is the
            # actual planted key. Failure is allowed and reveals incompleteness.
            active=[b for b,x in enumerate(k['transpositions']) if x[0]>=0]
            if active:
                b=active[0];ts=[x[:] for x in k['transpositions']];ts[b]=[-1,-1];hh=ip.with_suffix('.released.hint');hint(hh,inverse(k['S']),k['read'],ts,((1<<a)-1)^(1<<b))
                vv=run(f'released_{i}',ip,hh,2);ok=verify(vv,pt,ct,n);rows.append(dict(case=i,n=n,kind='single_release',success=ok,seconds=vv['awake_seconds']))
    f.put(f.OUT/'CONTROLS_B.json',dict(status='PASS',rows=rows,scope='Witness verification and supplied-key controls; heuristic completeness is measured separately, never inferred.',clock=f.clock('Part B controls checkpoint')))

def freeze():
    f.clock('Before Part B freeze');assert f.read(f.OUT/'CONTROLS_B.json')['status']=='PASS'
    names=['scripts/near_class_cycle_solver_20261026.cpp','scripts/near_class_cycle_recovery_20261026.py','scripts/near_class_cycle_coordinates_20261026.py','results/near_class_cycle_view_20261026/generated/solver/solver.exe']
    f.put(f.OUT/'PART_B_PROTOCOL.json',dict(seed=f.SEED+60000,pins=[f.pin(f.ROOT/p) for p in names],source='Same frozen public-corpus source and legal key prior as Part A; fresh cases after freeze, four English then four Finnish; paired inputs across rungs.',geometry=f.LENGTHS,knowledge='Full plaintext supplied at both rungs. S+reads supplied at rung1, no key components at rung2.',rungs=[dict(id='supplied',seconds=120,Q_repairs=0,read_repairs=0),dict(id='unknown',seconds=240,coordinate_max_seconds=20,Q_repairs=8,read_repairs=30)],search='Unknown actions start at identity. Earliest chronological mismatch: for every previous undetermined-letter occurrence in that body, swap current after-Q positions of predicted and actual cards. Re-simulate all bodies; retain prefix-preserving proposals including equal-prefix plateaus. DFS in decreasing correct prefix, deterministic ties, at most one million cached states. This proposal family is heuristic: exhaustion/cap is UNKNOWN. No forced identity claim or completeness claim.',unknown='Weighted modular reader/card votes over lengths2..83; eight frequent-reader anchors and four complex phase eigenvectors, seven alternating mode passes. Distinct nonadjacent read coords; greedy distinct label phases; first reads since reset weighted exp(-t/45), remaining obs .25*exp(-t/65). Cycle score=support-baseline-.60*cards-1.5*readers, ranked score/L^.35. Greedy disjoint cycle selection, complete remaining cards/reads legally. Then discrepancy proposals also permit <=8 Q row-image swaps and <=30 read-site repairs, preserving all earlier outputs.',success='A complete legal key must independently reproduce all1,027 supplied plaintext/ciphertext positions and decode exactly. Equivalent keys count. SAT only after full replay; no partial progress credit.',sealing='Native outputs hashed/sealed before evaluator checks. Coordinate solver receives pt/ct only; no key/oracle parameter. Supervised diagnostic, not technical blinding or a recovery gate.',conditional='Partial opening/32/64/96 and wrong-opening rungs only after reliable full-plaintext recovery; otherwise prerequisite failure is reported.',gate_credit=0,Eye_unknown_key_fit=0,clock=f.clock('Part B frozen before fresh cases')))

def fresh():
    f.functions();f.clock('Before fresh eight full-size draws');protocol=f.read(f.OUT/'PART_B_PROTOCOL.json');rng=random.Random(protocol['seed']);rows=[]
    for lang in ['en','fi']:
        c=f.corpus(lang);a=len(c['alphabet'])
        for j in range(4):
            stem=f'fresh_{lang}_{j}';pt=f.source(c,rng);k=f.key(rng,a);ct=f.physical(k,pt);ip=f.GEN/'solver'/f'{stem}.txt';hp=ip.with_suffix('.hint');packet(ip,ct,pt,a);hint(hp,inverse(k['S']),k['read'])
            truth=f.GEN/'evaluator'/f'{stem}.json';f.put(truth,dict(plaintext=pt,ciphertext=ct,key=k,alphabet=c['alphabet']))
            rows.append(dict(id=stem,language=lang,alphabet=a,packet=f.pin(ip),supplied_hint=f.pin(hp),truth=f.pin(truth)))
    f.put(f.OUT/'INPUTS_B.json',dict(cases=rows,clock=f.clock('Fresh inputs committed checkpoint')))

def load_packet(path):
    it=iter(map(int,path.read_text().split()));n=next(it);a=next(it);m=next(it);ct=[];pt=[]
    for _ in range(m):
        l=next(it);ct.append([next(it) for _ in range(l)]);pt.append([next(it) for _ in range(l)])
    assert next(it,None) is None;return n,a,ct,pt

def ladder_supplied():
    f.functions();f.clock('Before supplied S/read rung');rows=[]
    for item in f.read(f.OUT/'INPUTS_B.json')['cases']:
        stem=item['id'];ip=f.ROOT/item['packet']['path'];hp=f.ROOT/item['supplied_hint']['path'];v=run(stem+'_supplied',ip,hp,120);n,a,ct,pt=load_packet(ip);ok=verify(v,pt,ct,n)
        rows.append(dict(id=stem,language=item['language'],success=ok,**{x:y for x,y in v.items() if x not in ['Q','read','transpositions']}))
    f.put(f.OUT/'LADDER_SUPPLIED.json',dict(rows=rows,successes=sum(x['success'] for x in rows),clock=f.clock('Supplied S/read rung checkpoint')))

def ladder_unknown():
    from near_class_cycle_coordinates_20261026 import estimate
    f.functions();f.read(f.OUT/'LADDER_SUPPLIED.json');rows=[];f.clock('Before nothing-supplied rung')
    for i,item in enumerate(f.read(f.OUT/'INPUTS_B.json')['cases']):
        stem=item['id'];ip=f.ROOT/item['packet']['path'];n,a,ct,pt=load_packet(ip);begin=f.awake();v=estimate(pt,ct,a,seed=f.SEED+61000+i,max_seconds=20);est_time=f.awake()-begin
        ep=f.GEN/'solver'/f'{stem}_estimated.json';f.put(ep,v);hp=ep.with_suffix('.hint');hint(hp,v['Q'],v['read']);output=run(stem+'_unknown',ip,hp,max(.1,240-est_time),8,30);ok=verify(output,pt,ct,n)
        # Evaluator truth is read only after the complete solver output seal.
        truth=f.read(f.ROOT/item['truth']['path']);q=inverse(truth['key']['S']);readsites=truth['key']['read'];truecycles=f.cycle_lengths(q)
        row=dict(id=stem,language=item['language'],success=ok,coordinate_seconds=est_time,total_seconds=est_time+output['awake_seconds'],initial_Q_correct=sum(x==y for x,y in zip(v['Q'],q)),initial_reads_correct=sum(x==y for x,y in zip(v['read'],readsites)),fitted_cycles=v['diagnostics'],true_read_cycle_lengths=sorted({truecycles[x] for x in readsites}),**{x:y for x,y in output.items() if x not in ['Q','read','transpositions']});rows.append(row)
        f.put(f.OUT/'unknown_rows'/f'{stem}.json',row)
    f.put(f.OUT/'LADDER_UNKNOWN.json',dict(rows=rows,successes=sum(x['success'] for x in rows),clock=f.clock('Nothing-supplied rung checkpoint')))

def witnesses():
    f.functions();rows=[]
    for item in f.read(f.OUT/'INPUTS_B.json')['cases']:
        stem=item['id'];d=f.read(f.ROOT/item['truth']['path']);ip=f.ROOT/item['packet']['path'];hp=f.GEN/'solver'/f'{stem}_full_key.hint';a=len(d['key']['read']);hint(hp,inverse(d['key']['S']),d['key']['read'],d['key']['transpositions'],(1<<a)-1)
        v=run(stem+'_full_key',ip,hp,2);assert verify(v,d['plaintext'],d['ciphertext']);rows.append(dict(id=stem,seconds=v['awake_seconds'],status='PASS'))
    f.put(f.OUT/'FRESH_WITNESSES.json',dict(status='PASS',rows=rows,clock=f.clock('Fresh full-key witnesses checkpoint')))

if __name__=='__main__':
    globals()[sys.argv[1]]()
