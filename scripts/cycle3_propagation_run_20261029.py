"""Synthetic-only controller; child packets contain no planted keys except explicit controls."""
import sys
sys.dont_write_bytecode=True
import datetime as dt, hashlib, itertools, json, math, os, random, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/cycle3_propagation_solver_20261029';GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T04:19:32+00:00')
ENV=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),TMP=str(GEN/'tmp'),TEMP=str(GEN/'tmp'),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',MKL_NUM_THREADS='1',UV_THREADPOOL_SIZE='1',NODE_OPTIONS='--v8-pool-size=1')
def put(name,x):
    with (OUT/name).open('x') as f:json.dump(x,f,indent=2);f.write('\n')
def pin(p):
    b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);p=OUT/'CLOCK_BASE.json'
    if not p.exists():put(p.name,dict(monotonic=time.monotonic(),initial_charge=(now-START).total_seconds()))
    base=json.loads(p.read_text());elapsed=max((now-START).total_seconds(),time.monotonic()-base['monotonic']+base['initial_charge'])
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,remaining_s=10800-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    assert elapsed<10800,'Hard cap';return row
def setup():
    for p in ('tmp','inputs','evaluator','outputs','logs','build','development'): (GEN/p).mkdir(parents=True,exist_ok=True)
def inverse(p):
    q=[0]*len(p)
    for i,x in enumerate(p):q[x]=i
    return q
def canon(key):
    n=len(key['deck']);coord=[None]*n;p=key['deck'].index(0)
    for i in range(n):coord[p]=i;p=key['S'][p]
    triples=[]
    for on,desc in zip(key['enabled'],key['perturbations']):
        q=[coord[p] for p in desc] if on else [0,0,0]
        if on:k=q.index(min(q));q=q[k:]+q[:k]
        triples.append(q)
    deck=[None]*n
    for p,c in enumerate(key['deck']):deck[coord[p]]=c
    return dict(deck=deck,read=[coord[p] for p in key['read']],kind=[int(x) for x in key['enabled']],triples=triples)
def actions(k):
    n=len(k['deck']);out=[]
    for on,tri in zip(k['kind'],k['triples']):
        p=list(range(n))
        if on:
            for x,y in zip(tri,tri[1:]+tri[:1]):p[x]=y
        out.append([(x+1)%n for x in p])
    return out
def physical(k,letters):
    # Explicit card positions, inverse of the native deck-array transition.
    pos=inverse(k['deck']);inv=[inverse(p) for p in actions(k)];out=[]
    for a in letters:out.append(pos.index(k['read'][a]));pos=[inv[a][p] for p in pos]
    return out
def decode(k,ct):
    pos=inverse(k['deck']);inv=[inverse(p) for p in actions(k)];out=[]
    for c in ct:
        try:a=k['read'].index(pos[c])
        except ValueError:return None
        out.append(a);pos=[inv[a][p] for p in pos]
    return out
def legal(k):
    n=len(k['deck']);assert sorted(k['deck'])==list(range(n));assert len(set(k['read']))==len(k['read'])
    assert not set(k['read'])&{(p+1)%n for p in k['read']}
    for a,p in enumerate(actions(k)):
        assert all(p[r]!=k['read'][a] for r in k['read'])
        if k['kind'][a]:assert len(set(k['triples'][a]))==3
    return True
def packet_file(packet,op,seconds,reads=None,key=None,n=83):
    a=packet['A'];r=reads if reads is not None else [-1]*a
    s=[f"{n} {a} {len(packet['known'])} {seconds}",' '.join(map(str,r))]
    for i in range(a):s.append(' '.join(map(str,([key['kind'][i]]+key['triples'][i]) if key else [-1,0,0,0])))
    for p,c in zip(packet['known'],packet['ciphertext']):s.extend([str(len(c)),' '.join(map(str,p)),' '.join(map(str,c))])
    op.write_text('\n'.join(s)+'\n')
def compile_solver():
    clock('before native build')
    cp=subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/cycle3_propagation_solver_20261029.cpp'),'-o',str(GEN/'build/solver')],env=ENV,capture_output=True,text=True)
    (GEN/'logs/build.log').write_text(cp.stdout+cp.stderr);assert cp.returncode==0,cp.stderr
    print(json.dumps(dict(build='PASS',clock=clock('native build checkpoint'))))
def development():
    clock('before development controls');r=random.Random(202610290429);rows=[]
    n=5;a=2;reads=[0,2]
    candidates=[(0,[0,0,0])]+[(1,[x,y,z]) for x in range(n) for y in range(x+1,n) for z in range(x+1,n) if y!=z]
    keys=[]
    for desc in itertools.product(candidates,repeat=a):
        k=dict(deck=list(range(n)),read=reads,kind=[q[0] for q in desc],triples=[q[1] for q in desc])
        try:legal(k)
        except AssertionError:continue
        keys.append(k)
    for i in range(24):
        true=dict(r.choice(keys));true['deck']=r.sample(range(n),n)
        pt=[[r.randrange(a) for _ in range(7)] for _ in range(2)];ct=[physical(true,p) for p in pt]
        if i%3==0:ct[1][r.randrange(7)]=r.randrange(n)
        packet=dict(A=a,known=pt,ciphertext=ct)
        oracle=False
        for k in keys:
            labels={};origins={};ok=True;aa=actions(k)
            for p,c in zip(pt,ct):
                d=list(range(n))
                for letter,v in zip(p,c):
                    slot=d[reads[letter]]
                    if (slot in labels and labels[slot]!=v) or (v in origins and origins[v]!=slot):ok=False;break
                    labels[slot]=v;origins[v]=slot;d=[d[x] for x in aa[letter]]
                if not ok:break
            if ok:oracle=True;break
        ip=GEN/'development'/f'{i}.txt';op=GEN/'development'/f'{i}.json';packet_file(packet,ip,5,reads=reads,n=n)
        cp=subprocess.run([str(GEN/'build/solver'),str(ip),str(op),'unused'],env=ENV,capture_output=True,text=True);assert cp.returncode==0
        out=json.loads(op.read_text());assert (out['status']=='SAT')==oracle and out['status']!='UNKNOWN'
        if oracle:legal(out['key']);assert [physical(out['key'],p) for p in pt]==ct
        rows.append(dict(case=i,oracle_sat=oracle,status=out['status'],nodes=out['nodes']))
    put('DEVELOPMENT.json',dict(rows=rows,finite_oracle='All legal oriented3/identity action pairs at N5, readers0/2; initial deck inferred by exact partial-bijection constraints.',clock=clock('development checkpoint')))
    print(json.dumps(dict(development=len(rows),pass_all=True)))
def freeze():
    clock('before protocol freeze');base=14000001
    def specs(offset,mi):
        en=[t for t in range(base+offset,base+offset+40) if t%9==0][:2]
        fi=[t for t in range(base+offset,base+offset+40) if t%9==3][:2]
        return [dict(id=('xgak' if mi==4 else 'cycle3')+'_'+lang+str(i),trial=t,book=book,mi=mi,wrong_trials=[t+9000,t+18000]) for lang,book,trials in [('en',1400,en),('fi',11940,fi)] for i,t in enumerate(trials)]
    files=['scripts/cycle3_propagation_solver_20261029.cpp','scripts/cycle3_propagation_plants_20261029.cjs','scripts/cycle3_propagation_run_20261029.py']
    historical=json.loads((ROOT/'results/known_plaintext_ladder_20261029/PROTOCOL.json').read_text())['code'][4:]
    p=dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),start_utc=START.isoformat(),cap_awake_s=10800,workers=4,solver_threads=1,subagents=0,
        cases=dict(stage0=specs(0,4),pilot=specs(1000,3)),source='Unchanged E.eyeVariant and P.makeKey; fresh trial namespace14000000, exact book indices0/3; no resampling.',
        solver=dict(method='Chronological depth-first exact symbolic deck; partial bijection between initial slots and labels; reader then identity/oriented3cycle branching at each first use; immediate observation contradictions; common resets; heldout alphabet-only decoding branches after known bodies.',order='identity first, then smallest endpoint x, y>x, z>x,z!=y; readers ascending, alphabet ascending; first legal witness only',gauge='S(p)=p+1; R0/R1 supplied reads transformed with phi(card0)=0; R2 first-used reader=0 global rotation quotient',cap_check_nodes=1024,seed='deterministic enumeration, no search RNG'),
        rungs=dict(R0=dict(seconds=10,supplied='readers and all actions; unknown initial deck'),R1=dict(seconds=900,supplied='readers'),R2=dict(seconds=900,supplied='none')),
        pass_rule='>=3/4 legal keys independently reencrypt both known bodies and validly decode/re-encrypt heldout body3 at>=98%; every difference certified by this legal same-ciphertext key. R0 sanity requires4/4 consistency within10s, with heldout gate reported separately; stop/debug any consistency failure.',
        controls='Each passing rung: two wrong-passage packets per plant, same cap; fixed-key replay per plant. Wrong passages same public book, fresh source draw, unchanged ciphertext. Not random-cipher nulls and not owner recovery-gate credit.',
        stop='R1<3/4: stop after stage1. R2 only if R1 passes. No stage2 work after9000s elapsed; reserve1800s for closeout.',
        stage2='Only highest passing R1/R2: new8 plants4EN4FI, full9bodies, hold body9 out;1200s each. Dose96,64,32 plus shared openings only if>=6/8; separate frozen latent solver protocol required before generation, up to16 completions,2wrong/dose,stop after3failures.',
        stage0='No search. Literal physical permutation usage and entry-domain propagation; distinguish unconditional numeric forcing, oracle-path conditional factorial completion certificate, and probabilistic key-count bounds. Never call free same-plaintext keys a proof of differing plaintext.',
        code=[pin(ROOT/p) for p in files]+historical,scope='Synthetic-only Tier1; zero Eye input/map reads/hashes/fits; no actual run or gate credit.')
    put('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'  PROTOCOL.json\n')
    put('PRESERVATION.json',dict(baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),files=[pin(ROOT/'AGENTS.md')]+historical))
    print(json.dumps(dict(frozen=pin(OUT/'PROTOCOL.json'),clock=clock('protocol frozen checkpoint'))))
def verify_freeze():
    p=json.loads((OUT/'PROTOCOL.json').read_text());assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().split()[0]
    for q in p['code']:assert pin(ROOT/q['path'])==q,q['path']
    return p
def run_rung(rung,wrong=False):
    p=verify_freeze();clock('before '+rung+(' wrong controls' if wrong else ''));rows=[];jobs=[]
    cases=[(s,w) for s in p['cases']['pilot'] for w in (range(2) if wrong else [None])]
    for offset in range(0,len(cases),4):
        jobs=[]
        try:
            for spec,w in cases[offset:offset+4]:
                cid=spec['id']+(f'_wrong{w}' if w is not None else '');name=rung+'_'+cid
                op=GEN/'outputs'/f'{name}.json';ip=GEN/'inputs'/f'{name}.txt'
                if op.exists():rows.append(dict(id=cid,output=pin(op)));continue
                packet=json.loads((GEN/'inputs'/f'{cid}.json').read_text())
                # Only the explicit supplied component is exported to the native input.
                k=canon(json.loads((GEN/'evaluator'/f"{spec['id']}.json").read_text())['key']) if rung!='R2' else None
                sec=p['rungs'][rung]['seconds'];packet_file(packet,ip,sec,reads=k['read'] if k else None,key=k if rung=='R0' else None)
                log=(GEN/'logs'/f'{name}.log').open('x');begin=time.monotonic()
                child=subprocess.Popen([str(GEN/'build/solver'),str(ip),str(op),'unused'],env=ENV,stdout=log,stderr=log)
                jobs.append((cid,child,log,op,begin,sec))
            for cid,child,log,op,begin,sec in jobs:
                try:rc=child.wait(timeout=max(1,sec+10-(time.monotonic()-begin)))
                except subprocess.TimeoutExpired:child.terminate();child.wait(timeout=5);rc=child.returncode
                log.close()
                if not op.exists():op.write_text(json.dumps(dict(status='UNKNOWN_outer',seconds=time.monotonic()-begin,exit_code=rc))+'\n')
                out=json.loads(op.read_text());rows.append(dict(id=cid,output=pin(op),**{k:v for k,v in out.items() if k!='key'}));print(json.dumps(rows[-1]),flush=True)
        finally:
            for _,child,log,_,_,_ in jobs:
                if child.poll() is None:child.terminate();child.wait(timeout=5)
                log.close()
        clock(rung+(' wrong' if wrong else '')+f' batch{offset//4} checkpoint')
    put(rung+('_WRONG_SEAL.json' if wrong else '_SEAL.json'),dict(rows=rows,clock=clock(rung+' sealed checkpoint')))
def evaluate(rung,wrong=False):
    clock('before '+rung+' evaluation');p=verify_freeze();seal=json.loads((OUT/(rung+('_WRONG_SEAL.json' if wrong else '_SEAL.json'))).read_text());rows=[]
    for row in seal['rows']:
        assert pin(ROOT/row['output']['path'])==row['output'];cid=row['id'];base=cid.split('_wrong')[0]
        ans=json.loads((GEN/'evaluator'/f'{base}.json').read_text());packet=json.loads((GEN/'inputs'/f'{cid}.json').read_text());out=json.loads((ROOT/row['output']['path']).read_text())
        replay=False;accuracy=None;valid=False;unused=sorted(set(range(ans['A']))-set(sum(ans['plaintext'][:2],[])));train_labels=set(sum(ans['ciphertext'][:2],[]));held=ans['plaintext'][2]
        diagnostic=dict(unused_letters=unused,unused_names=[ans['alphabet'][a] for a in unused],heldout_characters_on_unused_letters=sum(a in unused for a in held),heldout_cipher_labels_unseen_in_training=sum(c not in train_labels for c in ans['ciphertext'][2]),undetermined_actions='Unused actions are explicitly counted; no exact action-identifiability claim is made for used actions.')
        fixed=canon(ans['key']);legal(fixed);assert [physical(fixed,q) for q in ans['plaintext']]==ans['ciphertext']
        if out.get('key'):
            k=out['key'];legal(k);replay=[physical(k,q) for q in packet['known'][:2]]==packet['ciphertext'][:2];assert replay
            recovered=decode(k,packet['ciphertext'][2]);valid=recovered is not None
            assert valid and physical(k,recovered)==packet['ciphertext'][2]
            accuracy=sum(a==b for a,b in zip(recovered,held))/len(held)
            # Save complete equivalence certificate as a bulk output, not plaintext in compact receipts.
            cert=GEN/'outputs'/f'{rung}_{cid}_certificate.json';cert.write_text(json.dumps(dict(key=k,plaintext=packet['known'][:2]+[recovered],ciphertext=packet['ciphertext'],legal=True,exact_reencryption=True))+'\n')
            diagnostic['certificate']=pin(cert)
        rows.append(dict(id=cid,status=out['status'],seconds=out['seconds'],nodes=out.get('nodes'),steps=out.get('steps'),max_assigned_actions=out.get('max_assigned_actions'),max_events=out.get('max_events'),max_bound_deck_entries=out.get('max_bound_deck_entries'),propagation_steps_per_second=out.get('propagation_steps_per_second'),reencrypts=replay,heldout_valid=valid,heldout_accuracy=accuracy,success=replay and valid and accuracy>=.98,fixed_key_replay=True,diagnostics=diagnostic))
    result=dict(rung=rung,wrong=wrong,rows=rows,successes=sum(q['success'] for q in rows),reencrypting_keys=sum(q['reencrypts'] for q in rows),plants=len(rows),median_seconds=sorted(q['seconds'] for q in rows)[len(rows)//2-1:len(rows)//2+1],clock=clock(rung+' evaluated checkpoint'))
    result['median_seconds']=sum(result['median_seconds'])/len(result['median_seconds']);result['passes']=result['successes']>=3 if not wrong else None
    put(rung+('_WRONG_RESULTS.json' if wrong else '_RESULTS.json'),result);print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
def stage0():
    clock('before stage0');p=verify_freeze();rows=[];logfac=lambda n:math.lgamma(n+1)/math.log(2)
    for s in p['cases']['stage0']:
        ans=json.loads((GEN/'evaluator'/f"{s['id']}.json").read_text());key=ans['key'];a=ans['A'];Q=[inverse(q) for q in key['actions']];forced=[set() for _ in range(a)];physical_touched=[set() for _ in range(a)]
        # Unary-domain forward propagation with no planted coordinate supplied.
        # Initial positions are all unknown; Q_a(0)!=0 enforces the no-double head rule.
        full=(1<<83)-1;domains=[[full^1]+[full]*82 for _ in range(a)];domain_steps=0
        for pt,ct in zip(ans['plaintext'],ans['ciphertext']):
            positions=[full]*83
            for letter,c in zip(pt,ct):
                nxt=[]
                for card,domain in enumerate(positions):
                    union=0;remaining=domain
                    while remaining:
                        low=remaining&-remaining;union|=domains[letter][low.bit_length()-1];remaining-=low
                        if union==full:break
                    union=union&1 if card==c else union&(full^1)
                    assert union,'Forward-domain contradiction in a valid plant';nxt.append(union);domain_steps+=1
                positions=nxt
        unary_forced=sum(v.bit_count()==1 for row in domains for v in row)
        # Stronger diagnostic oracle: preserve each emitted card's entire prefix path to its last observed output.
        for pt,ct in zip(ans['plaintext'],ans['ciphertext']):
            for c in set(ct):
                pos=key['deck'].index(c);last=max(i for i,v in enumerate(ct) if v==c)
                for t,letter in enumerate(pt[:last+1]):forced[letter].add(pos);pos=Q[letter][pos]
            for letter in pt:physical_touched[letter].update(range(83))
        # Pin every legal head as well, so independently permuting residual ranges preserves universal no doubles.
        path_forced=[len(x) for x in forced]
        for letter in range(a):forced[letter].add(key['actions'][letter][0])
        free=[83-len(x) for x in forced];bits=sum(logfac(q) for q in free)
        alternate=json.loads(json.dumps(key));changed=0
        for letter in range(a):
            # Q inputs free correspond to P output values; permute their Q images, then invert back.
            slots=[x for x in range(83) if x not in forced[letter]]
            if len(slots)>1:
                q=Q[letter].copy();q[slots[0]],q[slots[1]]=q[slots[1]],q[slots[0]];alternate['actions'][letter]=inverse(q);changed+=1
        def xphysical(k,pt):
            pos=inverse(k['deck']);inv=[inverse(q) for q in k['actions']];o=[]
            for letter in pt:pos=[inv[letter][v] for v in pos];o.append(pos.index(0))
            return o
        assert [xphysical(alternate,q) for q in ans['plaintext']]==ans['ciphertext']
        heads=[q[0] for q in alternate['actions']];assert len(set(heads))==a and 0 not in heads
        # Prefix-tree bound on the number of possible outputs for this fixed plaintext, independent of key.
        prefixes={tuple(q[:t]) for q in ans['plaintext'] for t in range(1,len(q)+1)};root_letters=len({q[0] for q in ans['plaintext']})
        output_bits=root_letters*math.log2(83)+(len(prefixes)-root_letters)*math.log2(82)
        keybits=math.log2(83)+logfac(82)-logfac(82-a)+a*logfac(82)
        rows.append(dict(id=s['id'],A=a,characters=1027,permutation_entries=a*83,physical_touched=sum(map(len,physical_touched)),numeric_entries_forced_without_slot_gauge=unary_forced,forward_card_domain_updates=domain_steps,reason='Position conjugation fixing output slot0 moves every other numeric position; forward-only unary domains cannot name a numeric entry. No full-key search performed.',oracle_path_entries=sum(path_forced),oracle_path_plus_heads_entries=sum(map(len,forced)),oracle_free_touched_entries=sum(len(physical_touched[i]-forced[i]) for i in range(a)),oracle_conditional_log2_completions=bits,free_entries_per_action=free,completion_certificate_replays=True,changed_actions_in_witness=changed,legal_key_bits_up_to_fixed0_gauge=keybits,distinct_plaintext_prefix_nodes=len(prefixes),output_count_upper_bits=output_bits,prior_counting_bound_log2=keybits-output_bits-math.log2(1e6),prior_counting_failure_probability=1e-6,constraint_bits={str(h):1027*(math.log2(83)-h) for h in (1.5,2.0)},verdict='Certified same-plaintext completion lower bound is not a plaintext ambiguity proof. Prior counting bound is probabilistic under ideal uniform legal keys, not a per-packet certificate; spare keys alone do not establish multiple source-valid plaintexts.'))
    put('STAGE0.json',dict(rows=rows,clock=clock('stage0 checkpoint'),method='No-search literal card paths and residual factorial certificates; unconditional unary-domain forcing separated from answer-aware stronger-oracle diagnostic. H bounds descriptive only.'))
    print(json.dumps([dict(id=q['id'],certified_bits=q['oracle_conditional_log2_completions'],prior_bits=q['prior_counting_bound_log2'],constraint_bits=q['constraint_bits']) for q in rows]))
if __name__=='__main__':
    setup();mode=sys.argv[1]
    if mode=='compile':compile_solver()
    elif mode=='development':development()
    elif mode=='freeze':freeze()
    elif mode=='stage0':stage0()
    elif mode=='run':run_rung(sys.argv[2],len(sys.argv)>3)
    elif mode=='evaluate':evaluate(sys.argv[2],len(sys.argv)>3)
    elif mode=='clock':print(json.dumps(clock('manual checkpoint')))
    else:raise ValueError(mode)
