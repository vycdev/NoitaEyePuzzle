"""Fresh synthetic witness families, false cribs and crib-length diagnostics."""
import argparse
from collections import Counter
import itertools
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import time
sys.dont_write_bytecode=True
import near_class_crib_feasibility_20261025 as G

def renamed(k,pi):
    r=[None]*len(pi);ts=[None]*len(pi)
    for a,b in enumerate(pi):r[b]=k['read'][a];ts[b]=k['transpositions'][a]
    return dict(S=k['S'],read=r,transpositions=ts)

def swap(p,t):
    x,y=t;return y if p==x else x if p==y else p

def family(k,texts,n=83):
    """Exact Cartesian subfamily, not an exact count of the full solution set.

    Preserve every action entry along each backwards output dependency path.
    Simultaneous changes preserving those entries preserve all outputs by induction.
    """
    need=[set() for _ in k['read']]
    for p in texts:
        for t,a in enumerate(p):
            z=k['read'][a]
            for b in reversed(p[:t]):
                need[b].add(z);z=k['S'][swap(z,k['transpositions'][b])]
    choices=[]
    for a,coords in enumerate(need):
        good=[]
        for t in [(-1,-1)]+list(itertools.combinations(range(n),2)):
            if any(swap(p,t)!=swap(p,k['transpositions'][a]) for p in coords):continue
            # Fixed S/read: only this letter's universal repeat guard can change.
            if any(k['S'][swap(p,t)]==k['read'][a] for p in k['read']):continue
            good.append(list(t))
        assert k['transpositions'][a] in good
        choices.append(good)
    return need,choices

def witnesses():
    G.clock('Stage 2 certified consistent-key families and crib-length bounds');G.load_functions()
    rows=[];rng=random.Random(G.SEED+200)
    for item in G.read(G.OUT/'INPUTS.json')['cases']:
        ident=item['id'];truth=G.read(G.GEN/'evaluator'/f'{ident}.json');pt=truth['plaintext'];k=truth['key'];a=len(k['read'])
        ct=G.read(G.GEN/'solver'/f'{ident}_full.json')['ciphertext'];grid=[]
        for width in ['opening',24,32,48,64,80,96,112,128,'full']:
            known=[p[:l] for p,l in zip(pt,G.CRIBS)] if width=='opening' else [p[:(len(p) if width=='full' else width)] for p in pt]
            seen=set(itertools.chain.from_iterable(known));absent=sorted(set(range(a))-seen)
            used=set(itertools.chain.from_iterable(pt))&set(absent)
            continuation_count=math.factorial(len(absent))//math.factorial(len(absent)-len(used))
            need,choices=family(k,known);count=math.prod(map(len,choices))
            # Certified independent Cartesian alternatives, with full crib replay.
            for trial in range(3):
                kk=dict(S=k['S'],read=k['read'],transpositions=[rng.choice(c) for c in choices])
                assert G.legal(kk) and G.physical(kk,known)==[c[:len(p)] for c,p in zip(ct,known)]
            if len(used) and len(absent)>=2:
                pi=list(range(a));u=next(iter(used));v=next(x for x in absent if x!=u);pi[u],pi[v]=pi[v],pi[u]
                alt=[[pi[b] for b in p] for p in pt];kk=renamed(k,pi)
                assert alt!=pt and [p[:len(q)] for p,q in zip(alt,known)]==known
                assert G.legal(kk) and G.physical(kk,alt)==ct
            grid.append(dict(width=width,known_characters=sum(map(len,known)),known_distinct_letters=len(seen),unanchored_letters=len(absent),unanchored_letter_names=''.join(truth['alphabet'][b] for b in absent),unanchored_letters_used_later=len(used),distinct_plaintext_lower_bound=str(continuation_count),letter_renaming_key_lower_bound=str(math.factorial(len(absent))),fixed_S_read_swap_family_lower_bound=str(count),fixed_S_read_swap_family_bits=math.log2(count),per_letter_swap_choices=list(map(len,choices)),per_letter_required_action_entries=list(map(len,need))))
        rows.append(dict(id=ident,language=item['language'],grid=grid))
    G.put(G.OUT/'WITNESSES.json',dict(rows=rows,created_utc=G.stamp(),scope='Exact certified lower bounds on complete legal model keys in D=id gauge, not exhaustive solution counts or recovered-key values. Fixed-S/read subfamily and letter-renaming family may overlap: never multiply these counts. All alternatives preserve supplied crib outputs; renamings also preserve the entire1027-symbol ciphertext while changing unknown plaintext.',independent_replays=len(rows)*10*3,proof='For each observed output, preserve U_b at every backwards argument on its planted dependency path. Induction from read site preserves the path and ciphertext. Separate letter renaming pi fixes all crib letters and permutes read/actions by pi, preserving all ciphertexts. Distinct reads make the renamed keys distinct.'))
    print(json.dumps([{r['id']:r['grid'][0]} for r in rows]),flush=True)
    G.clock('Stage 2 witness checkpoint')

def falsecribs():
    G.clock('Stage 3 false-crib construction and consistency filtering');G.load_functions();rng=random.Random(G.SEED+300);rows=[]
    # Contradictory equal-state letter identities: exact UNSAT under distinct reads.
    for i in range(8):
        ident=G.read(G.OUT/'INPUTS.json')['cases'][i]['id'];p=G.read(G.GEN/'solver'/f'{ident}_opening.json')
        p['known'][1][0]=(p['known'][0][0]+1)%p['a'];kind='false_contradiction'
        G.put(G.GEN/'solver'/f'{ident}_{kind}.json',p)
        stem=ident+'_'+kind;v=G.run_one(ident,kind,10,'uf',tag=stem)
        assert v['status']=='UNSAT',v
        rows.append(dict(id=ident,kind='equal_state_conflict',status='UNSAT',seconds=v['awake_seconds'],seal=G.pin(G.OUT/f'SEAL_{stem}.json')))
    # Whole-alphabet renamings produce wrong cribs with complete legal witnesses.
    for i in range(32):
        ident=G.read(G.OUT/'INPUTS.json')['cases'][i%8]['id'];truth=G.read(G.GEN/'evaluator'/f'{ident}.json');a=len(truth['alphabet']);pi=list(range(a));rng.shuffle(pi)
        pt=[[pi[b] for b in p] for p in truth['plaintext']];kk=renamed(truth['key'],pi);ct=G.read(G.GEN/'solver'/f'{ident}_opening.json')['ciphertext']
        assert G.legal(kk) and G.physical(kk,pt)==ct
        known=[p[:l] for p,l in zip(pt,G.CRIBS)];assert known!=[p[:l] for p,l in zip(truth['plaintext'],G.CRIBS)]
        proof=G.GEN/'development'/f'false_rename_{i}.json';G.put(proof,dict(known=known,key=kk,full_plaintext=pt))
        rows.append(dict(id=ident,kind='global_letter_bijection',status='SAT_WITNESS',proof=G.pin(proof),readability='No language selection; this is a structural adversarial control.'))
    # Fresh plausible source openings with exact shared-start geometry, never altered
    # to create an immediate reset/fork inconsistency. These are the practical nulls.
    for i,item in enumerate(G.read(G.OUT/'INPUTS.json')['cases']):
        ident=item['id'];p=G.read(G.GEN/'solver'/f'{ident}_opening.json');c=G.corpus(item['language'])
        for attempt in range(32):
            pt=G.source(c,rng);known=[q[:l] for q,l in zip(pt,G.CRIBS)]
            if known!=p['known']:break
        else:
            rows.append(dict(id=ident,kind='fresh_source_opening',status='NO_DISTINCT_SOURCE_CRIB',attempts=32));continue
        p['known']=known;kind='false_corpus';G.put(G.GEN/'solver'/f'{ident}_{kind}.json',p)
        stem=ident+'_'+kind;v=G.run_one(ident,kind,30,'uf',tag=stem)
        row=dict(id=ident,kind='fresh_source_opening',status=v['status'],seconds=v['awake_seconds'],seal=G.pin(G.OUT/f'SEAL_{stem}.json'))
        if v['status']=='SAT':
            assert G.legal(v['key']) and G.physical(v['key'],known)==[q[:len(t)] for q,t in zip(p['ciphertext'],known)]
            row['exact_crib_replay']=True
        rows.append(row)
    G.put(G.OUT/'FALSE_CRIBS.json',dict(rows=rows,groups={name:dict(Counter(r['status'] for r in rows if r['kind']==name)) for name in sorted({r['kind'] for r in rows})},scope='Stratified controls, not a population estimate over English/Finnish guesses. UNKNOWN is neither rejection nor acceptance. Renaming SAT is proved by explicit legal key/full physical replay, not discovered by the unknown-key solver.'))
    G.clock('Stage 3 false-crib checkpoint')

def language():
    G.clock('Stage 2 stronger-oracle language continuation freeze')
    widths=['opening',24,32,48,64,80,96,112,128,'full']
    G.put(G.OUT/'ORACLE_LANGUAGE_PROTOCOL.json',dict(created_utc=G.stamp(),solver=G.pin(G.ROOT/'scripts/near_class_crib_language_20261025.py'),widths=widths,cases=8,budget='24restarts x2400swap proposals per case/width; no tuning after answer evaluation',extra_information='Entire correct abstract plaintext token stream is supplied, with only uncribbed letter names hidden by a random bijection. Actual cipher actions/common shuffle are bypassed. Stronger oracle feasibility only; zero recovery gate credit.',tables=[G.pin(G.ROOT/f'results/near_class_recovery_gate_20261025/generated/development/lm_{lang}.f32') for lang in ['en','fi']]))
    rng=random.Random(G.SEED+400);jobs=[]
    for item in G.read(G.OUT/'INPUTS.json')['cases']:
        ident=item['id'];truth=G.read(G.GEN/'evaluator'/f'{ident}.json');pt=truth['plaintext'];a=len(truth['alphabet'])
        for width in widths:
            known=[p[:l] for p,l in zip(pt,G.CRIBS)] if width=='opening' else [p[:(len(p) if width=='full' else width)] for p in pt]
            locked=set(itertools.chain.from_iterable(known));hidden=sorted(set(range(a))-locked);values=hidden[:];rng.shuffle(values);pi=list(range(a))
            for u,v in zip(hidden,values):pi[u]=v
            packet=dict(a=a,tokens=[[pi[b] for b in p] for p in pt],locked=sorted(locked))
            stem=f'{ident}_lm_{width}';p=G.GEN/'solver'/f'{stem}.json';G.put(p,packet);jobs.append((item,width,stem,p))
    seals=[]
    for item,width,stem,p in jobs:
        G.clock('Before language oracle '+stem);dest=G.GEN/'solver'/f'{stem}.out.json';table=G.ROOT/f'results/near_class_recovery_gate_20261025/generated/development/lm_{item["language"]}.f32'
        cmd=[sys.executable,str(G.ROOT/'scripts/near_class_crib_language_20261025.py'),str(p),str(table),str(dest),'--seed',str(G.SEED%1000000)]
        proc=subprocess.run(cmd,cwd=G.GEN/'solver',text=True,capture_output=True);assert proc.returncode==0,proc.stderr
        seal=dict(id=item['id'],width=width,output=G.pin(dest),packet=G.pin(p),created_utc=G.stamp());G.put(G.OUT/f'SEAL_{stem}.json',seal);seals.append(seal)
    G.put(G.OUT/'ORACLE_LANGUAGE_ALL_SEALED.json',dict(created_utc=G.stamp(),outputs=seals))
    rows=[]
    for seal in seals:
        out=G.read(G.ROOT/seal['output']['path']);assert G.pin(G.ROOT/seal['output']['path'])==seal['output'];truth=G.read(G.GEN/'evaluator'/f'{seal["id"]}.json')
        correct=sum(x==y for p,q in zip(out['plaintext'],truth['plaintext']) for x,y in zip(p,q));rows.append(dict(id=seal['id'],width=seal['width'],correct_characters=correct,total=1027,exact_plaintext=out['plaintext']==truth['plaintext'],seconds=out['seconds'],unanchored=out['unanchored'],score_evaluations=out['score_evaluations']))
    G.put(G.OUT/'ORACLE_LANGUAGE.json',dict(rows=rows,summary=[dict(width=w,exact=sum(r['exact_plaintext'] for r in rows if r['width']==w),cases=8) for w in widths],scope='After all80outputs sealed, new evaluator plaintext compared exactly. Not a blind cipher gate; token oracle removes almost all key uncertainty. This scorer is heuristic, not a proof of optimal language inference.'))
    print(json.dumps(G.read(G.OUT/'ORACLE_LANGUAGE.json')['summary']),flush=True);G.clock('Stage 2 language oracle checkpoint')

def traced_source(c,rng):
    # Same historical source law, additionally retaining the pre-edit characters.
    base=G.source_packet(c['text'],c['alphabet'],c['tree'],rng);s=c['text'];positions=base['positions'];cps=[24,24,24,5,9,5,20,20,20];b=rng.randrange(9);end=lambda p:s.index(' ',p)
    bend=end(positions[b]+cps[b]);out=[];plain=[]
    for i in range(9):
        p=positions[i];e=end(p+cps[i]);prefix=s[p:e];tail=s[bend:positions[b]+700];leading=' ' if tail.startswith(' ') else '';tail=leading+' '.join(tail.split());text=tail
        mu=.12*min(110,len(text.strip()));stop=math.exp(-mu);prod=1.;events=-1
        while prod>stop:prod*=rng.random();events+=1
        leading=' ' if text.startswith(' ') else '';text=text.strip()
        plain.append([c['alphabet'].index(ch) for ch in (prefix+leading+text)[:G.LENGTHS[i]]])
        for _ in range(events):
            at=rng.randrange(min(130,len(text)));new=rng.choice(c['alphabet'])
            while new==text[at]:new=rng.choice(c['alphabet'])
            text=text[:at]+new+text[at+1:]
        t=(prefix+leading+text)[:G.LENGTHS[i]];out.append([c['alphabet'].index(ch) for ch in t])
    return out,plain

def noise():
    G.clock('Stage 2 exact source-channel symmetry audit');G.load_functions();rows=[]
    for lang in ['en','fi']:
        c=G.corpus(lang);rng=random.Random(G.SEED+(lang=='fi')*100000)
        for i in range(4):
            ident=f'{lang}_{i+1:02}';pt,base=traced_source(c,rng);k=G.key(rng,len(c['alphabet']));truth=G.read(G.GEN/'evaluator'/f'{ident}.json');assert pt==truth['plaintext'] and k==truth['key']
            ct=G.read(G.GEN/'solver'/f'{ident}_opening.json')['ciphertext'];baseletters=set(itertools.chain.from_iterable(base));grid=[]
            for width in ['opening',24,32,48,64,80,96,112,128,'full']:
                known=[p[:l] for p,l in zip(pt,G.CRIBS)] if width=='opening' else [p[:(len(p) if width=='full' else width)] for p in pt]
                seen=set(itertools.chain.from_iterable(known));absent=sorted(set(range(len(c['alphabet'])))-baseletters-seen);used=set(itertools.chain.from_iterable(pt))&set(absent)
                count=math.factorial(len(absent))//math.factorial(len(absent)-len(used))
                if len(absent)>=2 and used:
                    pi=list(range(len(c['alphabet'])));u=next(iter(used));v=next(x for x in absent if x!=u);pi[u],pi[v]=pi[v],pi[u]
                    alt=[[pi[b] for b in p] for p in pt];kk=renamed(k,pi)
                    assert alt!=pt and [[pi[b] for b in p] for p in base]==base
                    assert [p[:len(q)] for p,q in zip(alt,known)]==known
                    assert G.legal(kk) and G.physical(kk,alt)==ct
                grid.append(dict(width=width,exchangeable_noise_letters=''.join(c['alphabet'][b] for b in absent),count=len(absent),used=len(used),equiprobable_distinct_plaintexts=str(count),conditional_exact_success_upper_bound=1/count))
            # Dense minimum for removing this obstruction, not a recovery threshold.
            thresholds=[]
            for width in range(1,max(G.LENGTHS)+1):
                seen=set(itertools.chain.from_iterable(p[:width] for p in pt));absent=set(range(len(c['alphabet'])))-baseletters-seen;used=set(itertools.chain.from_iterable(pt))&absent
                if not used or len(absent)<=1:thresholds.append(width)
            rows.append(dict(id=ident,language=lang,grid=grid,min_uniform_crib_removing_noise_symmetry=min(thresholds)))
    G.put(G.OUT/'NOISE_SYMMETRY.json',dict(rows=rows,created_utc=G.stamp(),status='Exact conditional source-law obstruction; not a cipher-family exclusion.',assumptions='Condition on the entire pre-edit natural template. The Poisson channel independently chooses edit positions and a uniformly different new alphabet character, allowing repeated hits. Permuting letters absent from that template fixes its initial state, and commutes with every symmetric substitution transition. If those letters are also absent from cribs, the event law and letter-exchangeable legal-key prior assign equal probability to the renamed plaintext/key pairs. Count distinct observed plaintexts by u!/(u-v)!, with v exchangeable letters actually appearing. This remains an upper bound for exact decoding even with the pre-edit source template and full key modulo the named-letter permutations supplied. It does not assert human/game text contains this edit noise, or extend to noiseless prose.',proof_replays='Each nontrivial orbit checked with one explicit legal renamed key and full1027-character physical replay. All8source and key RNG streams independently replay byte-for-byte from the declared seed.',gate_credit=0))
    print(json.dumps([{r['id']:r['grid'][0]} for r in rows]),flush=True);G.clock('Stage 2 noise symmetry checkpoint')

def replacementbench():
    G.clock('Stage1 add two fresh replacement cases for sleep-interrupted benchmarks');G.load_functions()
    G.put(G.OUT/'REPLACEMENT_PROTOCOL.json',dict(created_utc=G.stamp(),why='Originalen02/en03 solver children interrupted by a wall-based watchdog after sleep. Keep both ERROR receipts uncredited. Two new English draws replace them in the balanced8complete-case timing summary; no old case or selected output is rerun/regraded.',budget_seconds_each=240,solver='Same exact UF scientific functions; no key hints; first SAT only; no gate credit.',inputs_generated_after_protocol=True))
    c=G.corpus('en');rng=random.Random(G.SEED);items=[]
    for i in range(6):
        pt=G.source(c,rng);k=G.key(rng,len(c['alphabet']));ident=f'en_{i+1:02}'
        if i<4:
            t=G.read(G.GEN/'evaluator'/f'{ident}.json');assert t['plaintext']==pt and t['key']==k;continue
        ct=G.physical(k,pt);G.put(G.GEN/'evaluator'/f'{ident}.json',dict(plaintext=pt,key=k,alphabet=c['alphabet']))
        G.put(G.GEN/'solver'/f'{ident}_full.json',dict(n=83,a=len(c['alphabet']),ciphertext=ct,known=pt))
        items.append(dict(id=ident,truth=G.pin(G.GEN/'evaluator'/f'{ident}.json'),packet=G.pin(G.GEN/'solver'/f'{ident}_full.json')))
    G.put(G.OUT/'REPLACEMENT_INPUTS.json',dict(seed=G.SEED,stream_indices=[4,5],rows=items,clock=G.clock('Replacement inputs checkpoint')))
    rows=[]
    for item in items:
        stem=item['id']+'_full_replacement';G.run_one(item['id'],'full',240,'uf',tag=stem);rows.append(G.evaluate(stem))
    G.put(G.OUT/'REPLACEMENT_BENCHMARK.json',dict(rows=rows,clock=G.clock('Replacement benchmark checkpoint')))

def falsefinish():
    G.clock('Stage3 finish stratified false crib controls with a distinct public Finnish source');G.load_functions();rng=random.Random(G.SEED+900)
    path=G.ROOT/'data/raw/gutenberg_45046_finnish.txt';raw=path.read_text(encoding='utf8');raw=raw[raw.index('Ennen muinoin, jolloinka'):];stop=raw.find('*** END OF THE PROJECT GUTENBERG');raw=raw[:stop] if stop>=0 else raw
    alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ';text=' '.join(''.join(ch if ch in alpha else ' ' for ch in raw.upper()).split());tree,meta=G.natural_tree(text);assert tree['candidates']
    G.put(G.OUT/'FALSE_FINNISH_SOURCE.json',dict(created_utc=G.stamp(),source=G.pin(path),metadata=meta,selection='Existing public Kalevala text, different from the one-root FI development book. Selected for different natural opening availability; no answer artifact or target access. All case candidates use the same exact source genealogy and edit law.',allowlist_addendum=[str(path.relative_to(G.ROOT))]))
    c=dict(alphabet=alpha,text=text,tree=tree);rows=[]
    for item in G.read(G.OUT/'INPUTS.json')['cases']:
        ident=item['id'];seal=G.read(G.OUT/f'SEAL_{ident}_false_contradiction.json');out=G.read(G.ROOT/seal['output']['path']);rows.append(dict(id=ident,kind='equal_state_conflict',status=out['status'],seconds=out['awake_seconds']))
    for i in range(32):rows.append(dict(id=i,kind='global_letter_bijection',status='SAT_WITNESS',proof=G.pin(G.GEN/'development'/f'false_rename_{i}.json')))
    for i in range(4):
        ident=f'en_{i+1:02}';seal=G.read(G.OUT/f'SEAL_{ident}_false_corpus.json');out=G.read(G.ROOT/seal['output']['path']);rows.append(dict(id=ident,kind='fresh_source_opening',status=out['status'],seconds=out.get('awake_seconds')))
    for i in range(4):
        ident=f'fi_{i+1:02}';p=G.read(G.GEN/'solver'/f'{ident}_opening.json')
        for attempt in range(64):
            pt=G.source(c,rng);known=[q[:l] for q,l in zip(pt,G.CRIBS)]
            if known!=p['known']:break
        else:raise ValueError('No distinct source opening within declared64draw cap')
        p['known']=known;kind='false_corpus_distinct';G.put(G.GEN/'solver'/f'{ident}_{kind}.json',p);stem=ident+'_'+kind
        v=G.run_one(ident,kind,30,'uf',tag=stem);row=dict(id=ident,kind='fresh_source_opening',status=v['status'],seconds=v.get('awake_seconds'))
        if v['status']=='SAT':
            assert G.legal(v['key']) and G.physical(v['key'],known)==[q[:len(t)] for q,t in zip(p['ciphertext'],known)];row['exact_crib_replay']=True
        rows.append(row)
    G.put(G.OUT/'FALSE_CRIBS.json',dict(rows=rows,groups={name:dict(Counter(r['status'] for r in rows if r['kind']==name)) for name in sorted({r['kind'] for r in rows})},scope='Stratified controls, not a population frequency over English/Finnish guesses. UNKNOWN counts as neither rejection nor acceptance. Renaming SAT is certified by a legal complete key/full physical replay. Original one-root FI resampling loop produced no new result; its task-owned controller was stopped and bounded before this distinct-source continuation.'))
    G.clock('Stage3 false crib final checkpoint')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['witnesses','falsecribs','language','noise','replacementbench','falsefinish']);args=p.parse_args();globals()[args.stage]()
