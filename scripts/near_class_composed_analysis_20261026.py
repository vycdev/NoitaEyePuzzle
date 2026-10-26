"""Exact synthetic witnesses, wrong-crib controls, replay and compact summaries."""
import argparse
import ast
import ctypes
import itertools
import json
import math
from pathlib import Path
import random
import sys
import unicodedata
sys.dont_write_bytecode=True
import near_class_composed_solver_20261026 as c
read_packet=c.read_packet

def borrow(names):
    path=c.ROOT/'scripts/near_class_propagator_analysis_20261026.py';tree=ast.parse(path.read_text(encoding='utf8'));body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names]
    assert {x.name for x in body}==set(names);exec(compile(ast.Module(body=body,type_ignores=[]),str(path),'exec'),globals())

def exhaustive():
    borrow(['exhaustive_audit']);exhaustive_audit()

def restarts():
    c.clock('Before learning/restart finite oracle');c.functions();rng=random.Random(c.SEED+800);n=4;a=2;taus=[[-1,-1]]+[list(x) for x in itertools.combinations(range(n),2)];keys=[]
    for ss in itertools.permutations(range(n)):
        for rr in itertools.permutations(range(n),a):
            if set(ss[x] for x in rr)&set(rr):continue
            for ts in itertools.product(taus,repeat=a):
                kk=dict(S=list(ss),read=list(rr),transpositions=list(ts))
                if c.legal(kk,n):keys.append(kk)
    rows=[]
    for trial in range(48):
        pt=[[rng.randrange(a) for _ in range(14)] for _ in range(2)];ct=c.physical(rng.choice(keys),pt,n);known=[s[:1 if trial%2 else 2] for s in pt]
        if trial>=24:
            for m in range(2):
                for t in range(1,14):ct[m][t]=rng.choice([x for x in range(n) if x!=ct[m][t-1]])
        count=0
        for kk in keys:
            dec=c.decode(kk,ct)
            if dec is not None and all(p[:len(q)]==q for p,q in zip(dec,known)):count+=1
        stem=f'restart_{trial:02}';c.packet(c.GEN/'solver'/f'{stem}.txt',ct,known,a,n);v=c.run(stem,10,binary='restart_audit.exe');assert v['status']==('SAT' if count else 'UNSAT');c.verified(v,read_packet(c.GEN/'solver'/f'{stem}.txt'));rows.append(dict(trial=trial,all_keys=len(keys),consistent_keys=count,**{k:x for k,x in v.items() if k not in ['key','plaintext']}))
    c.put(c.OUT/'RESTART_EXHAUSTIVE_AUDIT.json',dict(status='PASS',rows=rows,forced_first_restart_conflicts=1,subsequent_restarts_unchanged=True,clock=c.clock('Learning/restart oracle checkpoint')))

def wrong_generate():
    c.clock('Before wrong-crib generation');c.functions();rng=random.Random(c.SEED+400);src=c.ROOT/'data/raw/gutenberg_45046_finnish.txt'
    c.put(c.OUT/'WRONG_SOURCE_ADDENDUM.json',dict(source=c.pin(src),reason='Public distinct-root Finnish corpus; development corpus has one complete root. No historical answers.',normalization='NFC uppercase, retain FI30 alphabet, collapse spaces, remove Gutenberg pre/postamble.'))
    alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ';s=src.read_text(encoding='utf8');s=s[s.index('Ennen muinoin, jolloinka'):];stop=s.find('*** END OF THE PROJECT GUTENBERG');s=s[:stop] if stop>=0 else s
    s=' '.join(''.join(x if x in alpha else ' ' for x in unicodedata.normalize('NFC',s).upper()).split());tree,meta=c.natural_tree(s);fi=dict(text=s,alphabet=alpha,tree=tree);assert tree['candidates'];c.put(c.OUT/'WRONG_SOURCE_ROOTS.json',meta)
    rows=[]
    for item in c.read(c.OUT/'INPUTS.json')['cases']:
        ident=item['id'];p=read_packet(c.GEN/'solver'/f'{ident}_opening.txt');source=fi if item['language']=='fi' else c.corpus('en')
        for attempt in range(200):
            wp=c.source(source,rng);known=[s[:l] for s,l in zip(wp,c.CRIBS)]
            if known!=p['known']:break
        else:raise RuntimeError('bounded distinct wrong-root draw exhausted')
        assert c.pairs(known)==c.PREFIX
        c.packet(c.GEN/'solver'/f'{ident}_wrong.txt',p['ciphertext'],known,p['a'])
        conflict=[s[:] for s in p['known']];conflict[1][0]=(conflict[0][0]+1)%p['a'];c.packet(c.GEN/'solver'/f'{ident}_reset_conflict.txt',p['ciphertext'],conflict,p['a'])
        # Distinguish a plausible guess from a mere global alphabet renaming.
        mapping={};reverse={};renaming=True
        for true,wrong in zip(p['known'],known):
            for x,y in zip(true,wrong):
                if x in mapping and mapping[x]!=y:renaming=False
                if y in reverse and reverse[y]!=x:renaming=False
                mapping[x]=y;reverse[y]=x
        rows.append(dict(id=ident,plausible=c.pin(c.GEN/'solver'/f'{ident}_wrong.txt'),conflict=c.pin(c.GEN/'solver'/f'{ident}_reset_conflict.txt'),whole_alphabet_renaming=renaming))
    c.put(c.OUT/'WRONG_INPUTS.json',dict(cases=rows,seed=c.SEED+400,clock=c.clock('Wrong generation checkpoint')))

def wrong():
    c.functions();rows=[]
    for item in c.read(c.OUT/'WRONG_INPUTS.json')['cases']:
        for kind in ['reset_conflict','wrong']:
            stem=item['id']+'_'+kind;v=c.run(stem,30 if kind=='wrong' else 5);c.verified(v,read_packet(c.GEN/'solver'/f'{stem}.txt'))
            if kind=='reset_conflict':assert v['status']=='UNSAT'
            rows.append(dict(id=item['id'],kind=kind,**{k:x for k,x in v.items() if k not in ['key','plaintext']}))
    c.put(c.OUT/'WRONG_CRIBS.json',dict(rows=rows,clock=c.clock('Wrong rejection checkpoint'),interpretation='UNKNOWN does not reject; UNSAT is exact for supplied constraints. No population false-acceptance rate.'))

def certificates():
    c.clock('Before independent wrong-crib certificates');rows=[]
    for row in c.read(c.OUT/'WRONG_CRIBS.json')['rows']:
        p=read_packet(c.GEN/'solver'/f"{row['id']}_{row['kind']}.txt")
        if row['kind']=='reset_conflict':
            assert p['ciphertext'][0][0]==p['ciphertext'][1][0] and p['known'][0][0]!=p['known'][1][0]
            rows.append(dict(id=row['id'],kind='reset_collision',messages=[0,1],position=0,ciphertext=p['ciphertext'][0][0],different_letters=[p['known'][0][0],p['known'][1][0]]));continue
        if row['status']!='UNSAT':continue
        found=None
        # Independently compare both directions of a proposed label bijection.
        for length in range(2,33):
            seen={}
            for msg,text in enumerate(p['known']):
                for at in range(len(text)-length+1):
                    word=tuple(text[at:at+length]);cipher=p['ciphertext'][msg][at:at+length]
                    if word in seen:
                        other,start,old=seen[word]
                        for i in range(length):
                            for j in range(i+1,length):
                                if (old[i]==old[j])!=(cipher[i]==cipher[j]):
                                    found=dict(id=row['id'],kind='repeated_word_nonbijection',word=list(word),occurrences=[dict(message=other,start=start,ciphertext=old),dict(message=msg,start=at,ciphertext=cipher)],unequal_equality_pair=[i,j]);break
                            if found:break
                    else:seen[word]=(msg,at,cipher)
                    if found:break
                if found:break
            if found:break
        assert found is not None,'Rejected plausible crib needs a separate certificate'
        a,b=found['occurrences'];i,j=found['unequal_equality_pair'];assert p['known'][a['message']][a['start']:a['start']+len(found['word'])]==p['known'][b['message']][b['start']:b['start']+len(found['word'])]
        assert (a['ciphertext'][i]==a['ciphertext'][j])!=(b['ciphertext'][i]==b['ciphertext'][j]);rows.append(found)
    c.put(c.OUT/'WRONG_CERTIFICATES.json',dict(status='PASS',rows=rows,proof='A repeated plaintext word has one canonical output pattern; two starting decks differ by a bijection of labels, which preserves every equality and inequality. Reset injective reads similarly forbid different letters at the same output.',clock=c.clock('Independent wrong-crib certificate checkpoint')))

def witnesses():
    c.clock('Before complete synthetic witnesses');c.functions();borrow(['demands','choices']);rng=random.Random(c.SEED+600);rows=[];bounds=[]
    for item in c.read(c.OUT/'INPUTS.json')['cases']:
        ident=item['id'];truth=c.read(c.GEN/'evaluator'/f'{ident}.json');pt=truth['plaintext'];k=truth['key'];a=len(k['read']);ct=c.physical(k,pt)
        stem=f'{ident}_full_witness';c.packet(c.GEN/'solver'/f'{stem}.txt',ct,pt,a);kp=c.GEN/'controls'/f'{stem}.key';c.oracle(kp,k);v=c.run(stem,10,kp);assert v['status']=='SAT' and v['plaintext']==pt;c.verified(v,read_packet(c.GEN/'solver'/f'{stem}.txt'));rows.append(dict(id=ident,kind='full_key',**{x:y for x,y in v.items() if x not in ['key','plaintext']}))
        # Certified alternative keys preserve ALL ciphertext, including suffixes.
        opts=choices(k,demands(k,pt,ct,c.LENGTHS));swapcount=math.prod(map(len,opts))
        for level in ['opening',32,64,96,'full']:
            ls=c.CRIBS if level=='opening' else c.LENGTHS if level=='full' else [level]*9;anchored={b for s,l in zip(pt,ls) for b in s[:l]};free=sorted(set(range(a))-anchored);used=len(set(free)&{b for s in pt for b in s});alternatives=math.factorial(len(free))//math.factorial(len(free)-used)
            for _ in range(2):
                rename=list(range(a));vals=free[:];rng.shuffle(vals)
                for x,y in zip(free,vals):rename[x]=y
                kk=dict(S=k['S'],read=[0]*a,transpositions=[None]*a)
                for b in range(a):kk['read'][rename[b]]=k['read'][b];kk['transpositions'][rename[b]]=rng.choice(opts[b])
                alt=[[rename[b] for b in s] for s in pt];assert c.legal(kk) and c.physical(kk,alt)==ct and all(s[:l]==t[:l] for s,t,l in zip(pt,alt,ls))
            bounds.append(dict(id=ident,level=level,unanchored_names=len(free),distinct_full_plaintexts_at_least=str(alternatives),full_ciphertext_factor_keys_at_least=str(swapcount*math.factorial(len(free))),same_text_swap_keys_at_least=str(swapcount),not_exhaustive=True))
        rename=list(range(a));rng.shuffle(rename);alt=[[rename[b] for b in s] for s in pt];kk=dict(S=k['S'],read=[0]*a,transpositions=[None]*a)
        for b in range(a):kk['read'][rename[b]]=k['read'][b];kk['transpositions'][rename[b]]=k['transpositions'][b]
        stem=f'{ident}_renaming_witness';c.packet(c.GEN/'solver'/f'{stem}.txt',ct,[s[:l] for s,l in zip(alt,c.CRIBS)],a);kp=c.GEN/'controls'/f'{stem}.key';c.oracle(kp,kk);v=c.run(stem,10,kp);assert v['status']=='SAT' and v['plaintext']==alt;c.verified(v,read_packet(c.GEN/'solver'/f'{stem}.txt'));rows.append(dict(id=ident,kind='renamed_full_key',**{x:y for x,y in v.items() if x not in ['key','plaintext']}))
        inactive={b for b,(x,y) in enumerate(k['transpositions']) if x<0};longest=0
        for s in pt:
            run=0
            for b in s:run=run+1 if b in inactive else 0;longest=max(longest,run)
        rows.append(dict(id=ident,kind='algebra_applicability',inactive_letters=len(inactive),longest_actual_inactive_run=longest))
    c.put(c.OUT/'WITNESSES.json',dict(rows=rows,clock=c.clock('Full existence and renaming checkpoint'),gate_credit=0))
    c.put(c.OUT/'CONSISTENT_KEY_BOUNDS.json',dict(rows=bounds,proof='Independently replayed Cartesian swap witnesses agree at every demanded full-trace position. Permute only crib-unseen names and their read/action entries. Distinct texts u!/(u-v)!, distinct factor keys at least full-swap-product times u!. Not exhaustive counts.',gate_credit=0))

def regeneration():
    c.clock('Before independent seed replay');c.functions();rng=random.Random(c.SEED+100);rows=[]
    for lang in ['en','fi']:
        source=c.corpus(lang)
        for i in range(4):
            ident=f'{lang}_{i+1:02}';pt=c.source(source,rng);k=c.key(rng,len(source['alphabet']));ct=c.physical(k,pt);truth=c.read(c.GEN/'evaluator'/f'{ident}.json');assert pt==truth['plaintext'] and k==truth['key']
            for level in ['full','opening',32,64,96]:
                p=read_packet(c.GEN/'solver'/f'{ident}_{level}.txt');ls=c.LENGTHS if level=='full' else c.CRIBS if level=='opening' else [level]*9
                assert p['ciphertext']==ct and p['known']==[s[:l] for s,l in zip(pt,ls)]
            rows.append(dict(id=ident,key_plaintext_replay=True,packets=5))
    c.put(c.OUT/'INPUT_REGENERATION_AUDIT.json',dict(status='PASS',rows=rows,seed=c.SEED+100,clock=c.clock('Seed replay checkpoint')))

def summary():
    full=c.read(c.OUT/'BENCHMARK_FULL.json')['rows'];partial=c.read(c.OUT/'BENCHMARK_PARTIAL.json')['rows'];wrong=c.read(c.OUT/'WRONG_CRIBS.json')['rows'];controls=c.read(c.OUT/'COMPONENT_CONTROLS_v2.json')['rows'];witness=c.read(c.OUT/'WITNESSES.json')['rows'];bounds=c.read(c.OUT/'CONSISTENT_KEY_BOUNDS.json')['rows'];baseline=c.read(c.ROOT/'results/near_class_propagator_20261026/SUMMARY.json')
    supplied=[x for x in controls if x['supplied_mask']==7]+[x for x in witness if x['kind']=='full_key'];plausible=[x for x in wrong if x['kind']=='wrong'];reset=[x for x in wrong if x['kind']=='reset_conflict'];grid=[]
    for level in ['opening',32,64,96]:
        rows=[x for x in partial if x['level']==level];b=[x for x in bounds if x['level']==level];grid.append(dict(level=level,sat=sum(x['legal_full_witness'] for x in rows),exact=sum(x['exact_plaintext'] for x in rows),unknown=sum(x['status']=='UNKNOWN' for x in rows),awake_seconds=sum(x['awake_seconds'] for x in rows),named_texts_at_least_min=str(min(int(x['distinct_full_plaintexts_at_least']) for x in b)),named_texts_at_least_max=str(max(int(x['distinct_full_plaintexts_at_least']) for x in b))))
    c.put(c.OUT/'SUMMARY.json',dict(clock=c.clock('Research complete; before closeout'),fresh_supplied_key_cases=len(supplied),supplied_seconds_min=min(x['awake_seconds'] for x in supplied),supplied_seconds_max=max(x['awake_seconds'] for x in supplied),component_nonfull_sat=sum(x['status']=='SAT' for x in controls if x['supplied_mask']!=7),component_nonfull_cases=6,full_cases=8,full_sat=sum(x['legal_full_witness'] for x in full),full_exact=sum(x['exact_plaintext'] for x in full),full_awake_seconds=sum(x['awake_seconds'] for x in full),full_nodes=sum(x['nodes'] for x in full),full_conflicts=sum(x['conflicts'] for x in full),full_restarts=sum(x['restarts'] for x in full),full_matching_removed=sum(x['matching_removed'] for x in full),full_nogood_units=sum(x['nogood_units'] for x in full),full_orbit_prunes=sum(x['orbit_prunes'] for x in full),partial_grid=grid,wrong_unsat=sum(x['status']=='UNSAT' for x in plausible),wrong_unknown=sum(x['status']=='UNKNOWN' for x in plausible),wrong_seconds=sum(x['awake_seconds'] for x in plausible),reset_unsat=sum(x['status']=='UNSAT' for x in reset),reset_seconds_min=min(x['awake_seconds'] for x in reset),reset_seconds_max=max(x['awake_seconds'] for x in reset),baseline_reference=dict(full_sat=baseline['known_plaintext_sat'],full_awake_seconds=baseline['known_plaintext_awake_seconds'],full_nodes=baseline['known_plaintext_nodes'],partial=[dict(level=x['level'],sat=x['sat_keys'],exact=x['exact'],awake_seconds=x['awake_seconds']) for x in baseline['partial_grid']],wrong_unsat=baseline['wrong_plausible_unsat']),comparison_limit='Different fresh draws, same source law and per-case caps; descriptive comparison, not paired speedup.',viability='No demonstrated operational crib recovery. No gate launched.',gate_credit=0,eye_reads_hashes=0))

def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['exhaustive','restarts','wrong_generate','wrong','certificates','witnesses','regeneration','summary']);args=p.parse_args();assert ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    try:globals()[args.stage]()
    finally:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
if __name__=='__main__':main()
