"""Task-owned witness/false-crib/oracle analysis. Never reads old answers or Eyes."""
import argparse
import ast
import ctypes
import itertools
import json
import math
import os
from pathlib import Path
import random
import sys
import time
import unicodedata

sys.dont_write_bytecode=True
import near_class_propagator_20261026 as c

def read_packet(path):
    it=iter(map(int,Path(path).read_text().split()));n=next(it);a=next(it);m=next(it);ct=[];known=[]
    for _ in range(m):
        l=next(it);k=next(it);ct.append([next(it) for _ in range(l)]);known.append([next(it) for _ in range(k)])
    return dict(n=n,a=a,ciphertext=ct,known=known)

def demands(k,pt,ct,lengths):
    n=len(k['S']);q=[0]*n
    for i,x in enumerate(k['S']):q[x]=i
    needed=[{} for _ in k['read']]
    for text,cipher,length in zip(pt,ct,lengths):
        for t,card in enumerate(cipher[:length]):
            pos=card
            for b in text[:t]:
                z=q[pos];x,y=k['transpositions'][b];nxt=y if z==x else x if z==y else z
                assert needed[b].get(z,nxt)==nxt;needed[b][z]=nxt;pos=nxt
            assert pos==k['read'][text[t]]
    return needed

def choices(k,needed):
    n=len(k['S']);q=[0]*n
    for i,x in enumerate(k['S']):q[x]=i
    rb=set(k['read']);out=[]
    for b,req in enumerate(needed):
        options=[]
        for x,y in [(-1,-1)]+list(itertools.combinations(range(n),2)):
            def tau(z):return y if z==x else x if z==y else z
            if any(tau(z)!=v for z,v in req.items()):continue
            if tau(q[k['read'][b]]) in rb:continue
            options.append([x,y])
        assert options;out.append(options)
    return out

def witnesses():
    c.clock('Before exact constructive witness counts');c.functions();rng=random.Random(c.SEED+300);rows=[]
    for item in c.read(c.OUT/'INPUTS.json')['cases']:
        ident=item['id'];truth=c.read(c.GEN/'evaluator'/f'{ident}.json');pt=truth['plaintext'];k=truth['key'];a=len(k['read']);ct=c.physical(k,pt)
        fullopts=choices(k,demands(k,pt,ct,c.LENGTHS));fullcount=math.prod(map(len,fullopts));replays=0
        for _ in range(8):
            kk=dict(S=k['S'],read=k['read'],transpositions=[rng.choice(o) for o in fullopts])
            assert c.legal(kk) and c.physical(kk,pt)==ct;replays+=1
        for level in ['opening',32,64,96,'full']:
            lengths=c.CRIBS if level=='opening' else c.LENGTHS if level=='full' else [level]*9
            anchored={b for p,l in zip(pt,lengths) for b in p[:l]};free=sorted(set(range(a))-anchored);seen={b for p in pt for b in p};v=len(set(free)&seen)
            plaintexts=math.factorial(len(free))//math.factorial(len(free)-v)
            # This subfamily preserves ALL ciphertexts, not merely known prefixes.
            count=fullcount*math.factorial(len(free))
            prefixopts=choices(k,demands(k,pt,ct,lengths));prefixcount=math.prod(map(len,prefixopts))
            for _ in range(3):
                values=free[:];rng.shuffle(values);rename=list(range(a))
                for x,y in zip(free,values):rename[x]=y
                kk=dict(S=k['S'],read=[0]*a,transpositions=[None]*a)
                for b in range(a):kk['read'][rename[b]]=k['read'][b];kk['transpositions'][rename[b]]=rng.choice(fullopts[b])
                alt=[[rename[b] for b in p] for p in pt]
                assert all(p[:l]==q[:l] for p,q,l in zip(alt,pt,lengths))
                assert c.legal(kk) and c.physical(kk,alt)==ct;replays+=1
            rows.append(dict(id=ident,language=item['language'],level=level,known_positions=sum(min(l,len(p)) for l,p in zip(lengths,pt)),unanchored_letters=len(free),
                distinct_full_plaintexts_at_least=str(plaintexts),full_ciphertext_consistent_keys_at_least=str(count),
                same_full_text_swap_keys=str(fullcount),prefix_only_fixed_Q_read_swap_keys=str(prefixcount),
                per_letter_full_swap_options=list(map(len,fullopts)),count_type='Constructive lower bound, not search enumeration or uniqueness proof',physical_witness_replays=replays))
    c.put(c.OUT/'CONSISTENT_KEY_BOUNDS.json',dict(rows=rows,proof='Fix Q and reads. Trace every required card to every full output; independently replace each letter swap by any identity/transposition agreeing at every demanded position and satisfying no-repeat legality. The Cartesian product preserves the complete trace. Permute crib-unseen letter names and corresponding read/action entries. Injective reads make renamed families disjoint; u! keys and u!/(u-v)! texts. Prefix-only larger counts are labelled separately.',clock=c.clock('Constructive witnesses checkpoint')))

def wrong_generate():
    c.clock('Before wrong-crib inputs');c.functions();rng=random.Random(c.SEED+400)
    src=c.ROOT/'data/raw/gutenberg_45046_finnish.txt'
    c.put(c.OUT/'WRONG_SOURCE_ADDENDUM.json',dict(source=c.pin(src),reason='Public distinct-root Finnish source; development book has one opening root. No historical answer read.',normalization='NFC uppercase, retain declared alphabet, collapse whitespace; clip Gutenberg pre/postamble.'))
    alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ';s=src.read_text(encoding='utf8');s=s[s.index('Ennen muinoin, jolloinka'):];stop=s.find('*** END OF THE PROJECT GUTENBERG');s=s[:stop] if stop>=0 else s
    s=' '.join(''.join(x if x in alpha else ' ' for x in unicodedata.normalize('NFC',s).upper()).split());tree,meta=c.natural_tree(s);fi=dict(text=s,alphabet=alpha,tree=tree);assert tree['candidates']
    c.put(c.OUT/'WRONG_SOURCE_ROOTS.json',meta)
    rows=[]
    for item in c.read(c.OUT/'INPUTS.json')['cases']:
        ident=item['id'];p=read_packet(c.GEN/'solver'/f'{ident}_opening.txt')
        if item['language']=='fi':
            for attempt in range(100):
                wp=c.source(fi,rng);known=[s[:l] for s,l in zip(wp,c.CRIBS)]
                if known!=p['known']:break
            else:raise RuntimeError('No distinct FI crib')
            c.packet(c.GEN/'solver'/f'{ident}_wrong.txt',p['ciphertext'],known,p['a'])
        else:known=read_packet(c.GEN/'solver'/f'{ident}_wrong.txt')['known']
        assert known!=p['known'] and c.pairs(known)==c.PREFIX
        # Immediate reset contradiction control: same label at t=0, different reads.
        conflict=[s[:] for s in p['known']];conflict[1][0]=(conflict[0][0]+1)%p['a']
        c.packet(c.GEN/'solver'/f'{ident}_reset_conflict.txt',p['ciphertext'],conflict,p['a'])
        rows.append(dict(id=ident,plausible=c.pin(c.GEN/'solver'/f'{ident}_wrong.txt'),conflict=c.pin(c.GEN/'solver'/f'{ident}_reset_conflict.txt')))
    c.put(c.OUT/'WRONG_INPUTS.json',dict(cases=rows,seed=c.SEED+400,clock=c.clock('Wrong inputs checkpoint')))

def wrong():
    rows=[]
    for item in c.read(c.OUT/'WRONG_INPUTS.json')['cases']:
        for kind in ['reset_conflict','wrong']:
            v=c.run(item['id']+'_'+kind,30 if kind=='wrong' else 5)
            if kind=='reset_conflict':assert v['status']=='UNSAT'
            rows.append(dict(id=item['id'],kind=kind,**{k:x for k,x in v.items() if k not in ['key','plaintext']}))
    c.put(c.OUT/'WRONG_CRIBS.json',dict(rows=rows,clock=c.clock('Wrong cribs checkpoint'),interpretation='Plausible independent source cribs versus deliberate reset contradictions. Timeouts cannot reject. No pooled population rejection claim.'))

def probes():
    c.functions();rows=[];rng=random.Random(c.SEED+600)
    c.put(c.OUT/'COMPONENT_PROBE_PROTOCOL.json',dict(cases=['en_01','fi_01'],masks=[1,6,3],seconds=30,meaning='1=Q supplied; 6=reads and swaps supplied; 3=Q and reads supplied. Not unknown-key recovery credit.',source=c.pin(c.ROOT/'scripts/near_class_propagator_20261026.cpp'),clock=c.clock('Component probes frozen')))
    for item in c.read(c.OUT/'INPUTS.json')['cases']:
        ident=item['id'];truth=c.read(c.GEN/'evaluator'/f'{ident}.json');pt=truth['plaintext'];k=truth['key'];a=len(k['read']);ct=c.physical(k,pt)
        for mask in ([7,1,6,3] if ident in ['en_01','fi_01'] else [7]):
            stem=f'{ident}_component_{mask}';c.packet(c.GEN/'solver'/f'{stem}.txt',ct,pt,a);kp=c.GEN/'controls'/f'{stem}.key';c.oracle(kp,k,mask);v=c.run(stem,10 if mask==7 else 30,kp)
            if mask==7:assert v['status']=='SAT' and v['plaintext']==pt
            if v['status']=='SAT':assert c.legal(v['key']) and c.physical(v['key'],v['plaintext'])==ct
            rows.append(dict(id=ident,mask=mask,**{x:y for x,y in v.items() if x not in ['key','plaintext']}))
        # Wrong letter-name crib with explicit full legal acceptance witness.
        rename=list(range(a));rng.shuffle(rename);alt=[[rename[b] for b in p] for p in pt];kk=dict(S=k['S'],read=[0]*a,transpositions=[None]*a)
        for b in range(a):kk['read'][rename[b]]=k['read'][b];kk['transpositions'][rename[b]]=k['transpositions'][b]
        stem=f'{ident}_wrong_renaming';c.packet(c.GEN/'solver'/f'{stem}.txt',ct,[p[:l] for p,l in zip(alt,c.CRIBS)],a);kp=c.GEN/'controls'/f'{stem}.key';c.oracle(kp,kk)
        v=c.run(stem,10,kp);assert v['status']=='SAT' and v['plaintext']==alt and c.physical(kk,alt)==ct
        rows.append(dict(id=ident,kind='wrong_renaming_supplied_witness',**{x:y for x,y in v.items() if x not in ['key','plaintext']}))
    c.put(c.OUT/'COMPONENT_AND_RENAMING_PROBES.json',dict(rows=rows,clock=c.clock('Component and renaming probes checkpoint'),gate_credit=0))

def exhaustive_audit():
    c.clock('Before independent random tiny exhaustive audit');c.functions();rng=random.Random(c.SEED+700);n=4;a=2
    taus=[[-1,-1]]+[list(x) for x in itertools.combinations(range(n),2)];keys=[]
    for ss in itertools.permutations(range(n)):
        for rr in itertools.permutations(range(n),a):
            if set(ss[x] for x in rr)&set(rr):continue
            for ts in itertools.product(taus,repeat=a):
                kk=dict(S=list(ss),read=list(rr),transpositions=list(ts))
                if c.legal(kk,n):keys.append(kk)
    rows=[]
    for trial in range(24):
        pt=[[0]+[rng.randrange(a) for _ in range(9)],[1]+[rng.randrange(a) for _ in range(9)]]
        ct=c.physical(rng.choice(keys),pt,n)
        if trial>=12:
            # Preserve distinct reset read anchors and no adjacent ciphertext repeat.
            for m in range(2):
                for t in range(1,10):ct[m][t]=rng.choice([x for x in range(n) if x!=ct[m][t-1]])
        known=pt if trial%2==0 else [p[:4] for p in pt]
        expected=False;count=0
        for kk in keys:
            dec=c.decode(kk,ct)
            if dec is not None and all(p[:len(q)]==q for p,q in zip(dec,known)):count+=1
        expected=count>0;stem=f'exhaustive_{trial:02}';c.packet(c.GEN/'solver'/f'{stem}.txt',ct,known,a,n)
        v=c.run(stem,15);assert v['status']==('SAT' if expected else 'UNSAT'),(trial,count,v)
        if expected:assert c.legal(v['key'],n) and c.physical(v['key'],v['plaintext'],n)==ct
        rows.append(dict(trial=trial,randomized_ciphertext=trial>=12,complete_known_text=trial%2==0,all_legal_keys_examined=len(keys),exact_consistent_factor_key_count=count,**{x:y for x,y in v.items() if x not in ['key','plaintext']}))
    c.put(c.OUT/'RANDOM_TINY_EXHAUSTIVE_AUDIT.json',dict(status='PASS',rows=rows,seed=c.SEED+700,clock=c.clock('Independent random tiny audit checkpoint')))

def language():
    c.clock('Before stronger-token-oracle language diagnostic')
    # Reuse only an audited pure solve function and existing local public package.
    sys.path.insert(0,str(c.ROOT/'results/near_class_crib_feasibility_20261025/generated/python-cp'))
    import numpy as np
    src=c.ROOT/'scripts/near_class_crib_language_20261025.py'
    tree=ast.parse(src.read_text(encoding='utf8'));body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='solve'];assert len(body)==1
    namespace=dict(np=np,math=math,random=random,time=time)
    exec(compile(ast.Module(body=body,type_ignores=[]),str(src),'exec'),namespace)
    c.put(c.OUT/'TOKEN_ORACLE_PROTOCOL.json',dict(source=c.pin(src),levels=['opening',32,64,96],cases=8,budget='Unchanged 24 x 2400 swaps of missing letter names; existing noisy four-gram tables',
        extra_information='ENTIRE TRUE ABSTRACT TOKEN SEQUENCE supplied. Cipher/key search bypassed. Evaluator witness is not recovered key. No gate credit.',tables=[c.pin(c.ROOT/f'results/near_class_recovery_gate_20261025/generated/development/lm_{x}.f32') for x in ['en','fi']],seed=c.SEED+500,clock=c.clock('Token oracle frozen')))
    rng=random.Random(c.SEED+500);pending=[]
    for item in c.read(c.OUT/'INPUTS.json')['cases']:
        truth=c.read(c.GEN/'evaluator'/f"{item['id']}.json");pt=truth['plaintext'];a=len(truth['alphabet'])
        table=np.fromfile(c.ROOT/f"results/near_class_recovery_gate_20261025/generated/development/lm_{item['language']}.f32",dtype='<f4')
        for level in ['opening',32,64,96]:
            c.clock('Before oracle '+item['id']+' '+str(level))
            ls=c.CRIBS if level=='opening' else [level]*9;locked={b for p,l in zip(pt,ls) for b in p[:l]};hidden=sorted(set(range(a))-locked);vals=hidden[:];rng.shuffle(vals);rename=list(range(a))
            for x,y in zip(hidden,vals):rename[x]=y
            inp=dict(a=a,tokens=[[rename[b] for b in p] for p in pt],locked=sorted(locked))
            begin=c.awake();v=namespace['solve'](inp,table,c.SEED+501)
            dest=c.GEN/'solver'/f"oracle_{item['id']}_{level}.json";c.put(dest,v)
            seal=dict(id=item['id'],level=level,output=c.pin(dest),source=c.pin(src),awake_seconds=c.awake()-begin)
            c.put(c.OUT/'seals'/f"oracle_{item['id']}_{level}.json",seal)
            pending.append((item,level,rename,seal))
    # Every language output is sealed before scoring ANY language output.
    c.put(c.OUT/'TOKEN_ORACLE_ALL_SEALED.json',dict(rows=[x[3] for x in pending],clock=c.clock('All token-oracle outputs sealed')))
    c.functions();rows=[]
    for item,level,rename,seal in pending:
        truth=c.read(c.GEN/'evaluator'/f"{item['id']}.json");v=c.read(c.ROOT/seal['output']['path']);pt=truth['plaintext'];k=truth['key'];a=len(k['read']);mapping=[v['mapping'][rename[b]] for b in range(a)];kk=dict(S=k['S'],read=[0]*a,transpositions=[None]*a)
        for b in range(a):kk['read'][mapping[b]]=k['read'][b];kk['transpositions'][mapping[b]]=k['transpositions'][b]
        assert c.legal(kk) and c.physical(kk,v['plaintext'])==c.physical(k,pt)
        rows.append(dict(id=item['id'],level=level,unanchored=v['unanchored'],exact_plaintext=v['plaintext']==pt,correct_characters=sum(x==y for p,q in zip(v['plaintext'],pt) for x,y in zip(p,q)),awake_seconds=seal['awake_seconds'],score_evaluations=v['score_evaluations'],legal_evaluator_witness=True))
    c.put(c.OUT/'TOKEN_ORACLE_RESULTS.json',dict(rows=rows,clock=c.clock('Token oracle evaluation checkpoint'),gate_credit=0))

def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['witnesses','wrong_generate','wrong','language','probes','exhaustive_audit']);args=p.parse_args()
    if not ctypes.windll.kernel32.SetThreadExecutionState(0x80000001):raise OSError('wake')
    try:globals()[args.stage]()
    finally:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
if __name__=='__main__':main()
