"""Synthetic cycle3 ladder: freeze, bounded solves, seal, then replay evaluation."""
import sys
sys.dont_write_bytecode=True
import datetime as dt, hashlib, itertools, json, os, random, statistics, subprocess, time
from pathlib import Path
from cycle3_propagation_run_20261029 import canon, actions, physical, decode, legal, packet_file
ROOT=Path(__file__).resolve().parents[1]
DATA=Path(os.environ.get('NOITA_DATA_ROOT','/Users/vycdev/code/NoitaEyePuzzle'))
OUT=ROOT/'results/cycle3_r1r2_ladder_20261029';GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T04:38:20+00:00')
ENV=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT=str(DATA),TMPDIR=str(GEN/'tmp'),TMP=str(GEN/'tmp'),TEMP=str(GEN/'tmp'),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',MKL_NUM_THREADS='1',UV_THREADPOOL_SIZE='1',NODE_OPTIONS='--v8-pool-size=1')
def put(name,x):
    with (OUT/name).open('x') as f:json.dump(x,f,indent=2);f.write('\n')
def pin(p):
    b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);p=OUT/'CLOCK_BASE.json'
    if not p.exists():put(p.name,dict(monotonic=time.monotonic(),initial_charge=(now-START).total_seconds()))
    base=json.loads(p.read_text());elapsed=max((now-START).total_seconds(),time.monotonic()-base['monotonic']+base['initial_charge'])
    q=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,remaining_s=10800-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    assert elapsed<10800,'Hard cap';return q
def setup():
    for d in ['tmp','build','logs','inputs','outputs','evaluator','development']:(GEN/d).mkdir(parents=True,exist_ok=True)
def verify():
    p=json.loads((OUT/'PROTOCOL.json').read_text());assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().split()[0]
    for q in p['code']:assert pin(ROOT/q['path'])==q,q['path']
    return p
def compile_solver():
    clock('before build');q=subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/cycle3_r1r2_solver_20261029.cpp'),'-o',str(GEN/'build/solver')],env=ENV,capture_output=True,text=True)
    (GEN/'logs/build.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    print(clock('build checkpoint'))
def development():
    clock('before development');rng=random.Random(202610290438);n=5;reads=[0,2];candidates=[(0,[0,0,0])]+[(1,[x,y,z]) for x in range(n) for y in range(x+1,n) for z in range(x+1,n) if y!=z];keys=[]
    for desc in itertools.product(candidates,repeat=2):
        k=dict(deck=list(range(n)),read=reads,kind=[q[0] for q in desc],triples=[q[1] for q in desc])
        try:legal(k)
        except AssertionError:continue
        keys.append(k)
    rows=[]
    for i in range(32):
        k=dict(rng.choice(keys));k['deck']=rng.sample(range(n),n)
        pt=[[rng.randrange(2) for _ in range(9)] for _ in range(3)];ct=[physical(k,p) for p in pt]
        if i%3==0:ct[2][rng.randrange(9)]=rng.randrange(n)
        oracle=False
        for key in keys:
            labels={};origins={};ok=True
            for p,c in zip(pt,ct):
                deck=list(range(n));aa=actions(key)
                for a,v in zip(p,c):
                    slot=deck[reads[a]]
                    if (slot in labels and labels[slot]!=v) or (v in origins and origins[v]!=slot):ok=False;break
                    labels[slot]=v;origins[v]=slot;deck=[deck[x] for x in aa[a]]
                if not ok:break
            if ok:oracle=True;break
        for order in ['default','V1']:
            ip=GEN/'development'/f'{i}_{order}.txt';op=ip.with_suffix('.json')
            packet_file(dict(A=2,known=pt,ciphertext=ct),ip,5,reads=reads,n=n)
            cp=subprocess.run([str(GEN/'build/solver'),str(ip),str(op),order],env=ENV,capture_output=True,text=True);assert cp.returncode==0,cp.stderr
            out=json.loads(op.read_text());assert (out['status']=='SAT')==oracle and out['status']!='UNKNOWN',(i,order,out)
            if oracle:legal(out['key']);assert [physical(out['key'],p) for p in pt]==ct
            rows.append(dict(case=i,order=order,oracle_sat=oracle,status=out['status'],nodes=out['nodes']))
    put('DEVELOPMENT.json',dict(rows=rows,all_pass=True,oracle='Exhaustive legal identity/oriented3cycle action pairs, N5, readers0/2; partial deck matching.',clock=clock('development checkpoint')))
    print(dict(development=len(rows),all_pass=True))
def freeze():
    clock('before freeze');base=15000000
    def specs(off,n):
        z=[]
        for lang,book,mod in [('en',1400,0),('fi',11940,3)]:
            ts=[t for t in range(base+off,base+off+100) if t%9==mod][:n]
            for i,t in enumerate(ts):z.append(dict(id=f'{lang}{i}_{off}',trial=t,book=book,mi=3,wrong_trials=[t+90000]))
        return z
    old=json.loads((ROOT/'results/cycle3_propagation_solver_20261029/PROTOCOL.json').read_text());books=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
    files=[q['path'] for q in old['code']]+['scripts/cycle3_r1r2_prepare_20261029.py','scripts/cycle3_r1r2_solver_20261029.cpp','scripts/cycle3_r1r2_run_20261029.py','scripts/cycle3_r1r2_plants_20261029.cjs']
    p=dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),start_utc=START.isoformat(),cap_awake_seconds=10800,workers=4,solver_threads=1,subagents=0,
      owned_paths=['scripts/cycle3_r1r2_*','results/cycle3_r1r2_ladder_20261029/','notes/CYCLE3_R1R2_LADDER_20261029.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research-map build products'],
      checkout=str(ROOT),input_allowlist=['AGENTS.md','notes/IDEAS.md','data/research-map.json','notes/CYCLE3_PROPAGATION_SOLVER_20261029.md','results/cycle3_propagation_solver_20261029/PROTOCOL.json','results/fingerprint_catalogue_20261029/PROTOCOL.json','results/selection_matched_families_20261028/PROTOCOL.json']+[b['path'] for b in books]+files,
      cases=dict(pilot=specs(0,1),main=specs(1000,2),r2=specs(2000,1)),source=dict(method='Unchanged step68 E.eyeVariant, step65 P.makeKey; cycle83_cycle3_50; namespace15000000; no source resampling.',books=books,plant_books=[1400,11940]),
      doses=dict(d200=dict(known_lengths=[98,102],heldout_body=3,heldout_length=117),d400=dict(known_lengths=[98,102,117,83],heldout_body=5,heldout_length=136,rule='Exactly400 characters: bodies1-3 complete, body4 truncated to83; remainder ofbody4 excluded.')),
      definitions=dict(key_consistent='A legal returned key independently re-encrypts every known character exactly.',action_recovery='Over distinct letters used in known text: equal full83-point canonical action, OR replacing only that recovered action by planted action retains all known-text ciphertext exactly (independent physical replay). This is observed-packet functional equivalence, not global key equivalence. Report numerator, denominator and exact/equivalent counts.',determined_position_accuracy='Heldout positions whose emitted ciphertext card initial-deck entry is bound by known text, conditional on returned readers/actions: reconstruct the known initial-slot/card bindings; test heldout card membership in these bound labels. Count only correct predicted letters on that mask. This is conditional deck determination, not proof that the unknown-action model globally entails a numeric entry. Invalid or incomplete decryptions count remaining positions wrong. Also report overall accuracy.',plant_pass='Key-consistent, action recovery>=.90 and determined-position accuracy>=.98; a zero determined-position denominator does not pass.',rung_pass='At least3of4 plants pass at the dose. Pilot:>=1of2 key-consistent with action recovery>=.90 under either ordering; determined accuracy is reported but not pilot gating.'),
      solver=dict(default='Preserved step71 chronological DFS, identity then oriented3cycles in lexicographic order, ascending readers/letters, first witness.',V1='For supplied readers only, propagate every reset known-body prefix until its first unassigned action; among reachable first-use letters enumerate legal identity/oriented3cycles and retain those passing all reachable-prefix bindings. Choose smallest candidate set; tie most bound deck entries after candidate propagation, then ascending letter. Identity then lexicographic candidate order. No lookahead across an unknown action. This exact propagation is required to permit nonchronological variable order.',gauge='S(p)=p+1, phi(card0)=0 for supplied readers; R2 rotation quotient first used reader=0.',packet='Known bodies plus one heldout ciphertext-only body as in step71; alphabet-only continuation; no language scorer in native search. First complete packet key selected and sealed.',time_checks='Default every1024nodes; V1 every node and256candidate tests; external watchdog cap+10seconds.'),
      stages=dict(pilot=dict(caps_s=300,orders=['default','V1'],plants=2,dose=400,stop='If both orderings0of2 meet pilot rule, stop all subsequent study stages; do not generate main orR2 or tiebreak plants.'),main=dict(cap_s=900,plants=4,doses=[200,400],order='Higher pilot qualifying count; tie lower median solve seconds across both plants; tie default.',wrong_controls='One new same-book passage per main plant at400, same ciphertext/readers, cap900; UNSAT and timeout separate.'),tiebreak=dict(R0='Supply readers/actions for the4main plants at both doses,cap10s; compare R0 and any solvedR1.',model='Add-one conditional character trigram, normalized uppercase alphabet, one space, no cross-book trigrams; score=sum log P(c|a,b), include add-one unigram/bigram start terms.',train_en=[1342,5186],train_fi=[b['book'] for b in books if b['language']=='fi' and b['book']!=11940],plants=[1400,11940],completions='Reconstruct known deck bindings. Enumerate every residual permutation ifk!<=1000000. Otherwise beam64, ascending free-slot order; expand all unused labels, rank by mean trigram logscore of longest valid decrypted heldout prefix minus20per invalid remaining character; tie ascending deck tuple. Final rank complete valid heldout decodes by total trigram logscore, tie deck tuple. Fixed readers/actions; if no valid completion report NO_VALID_COMPLETION.',controls='Same scorer on random seeded unseen-deck completion of wrong-plaintext key if a SAT wrong key exists; if no wrong key exists report NOT_AVAILABLE, never fabricate one. Seed202610290438; percentile=sum(true score<=wrong score)/number true scores, same language/dose.'),r2=dict(conditional='Only if R1passes400',plants=2,dose=400,cap_s=900,order='default step71 unknown-reader DFS; V1 is supplied-reader only')),
      budget='Stage checks and checkpoints; stop launching solves after9000elapsed seconds, reserve1800closeout. Maximum4native children plus waiting controller; own children cleaned in finally; numerical pools1; inherit executor background priority; sandbox denied os.nice(10), so no priority change.',
      sealing='Hash and seal all four pilot outputs before evaluator reads fresh answer files. Solver packet excludes planted deck/actions; supplied readers explicit. Evaluator/solver directories separate, not OS permission blinded; Tier1 diagnostic, no owner-gate credit.',code=[pin(ROOT/f) for f in dict.fromkeys(files)],scope='Synthetic only; zero Eye/message/map inputs, no actual-input fit, no owner-gate trial or Tier2 promotion.')
    put('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'  PROTOCOL.json\n')
    put('PRESERVATION.json',dict(baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),files=[pin(ROOT/q['path']) for q in old['code']]+[pin(ROOT/'AGENTS.md')]))
    print(dict(protocol=pin(OUT/'PROTOCOL.json'),clock=clock('freeze checkpoint')))
def run_pilot():
    p=verify();clock('before stage1 pilot');jobs=[];rows=[]
    try:
        for spec in p['cases']['pilot']:
            for order in ['default','V1']:
                name=spec['id']+'_'+order;packet=json.loads((GEN/'inputs'/f"{spec['id']}_400.json").read_text())
                ip=GEN/'inputs'/f'{name}.txt';op=GEN/'outputs'/f'{name}.json'
                packet_file(packet,ip,300,reads=packet['read'])
                log=(GEN/'logs'/f'{name}.log').open('x');begin=time.monotonic()
                child=subprocess.Popen([str(GEN/'build/solver'),str(ip),str(op),order],env=ENV,stdout=log,stderr=log)
                jobs.append((spec,order,child,log,op,begin))
        for spec,order,child,log,op,begin in jobs:
            try:rc=child.wait(timeout=max(1,310-(time.monotonic()-begin)))
            except subprocess.TimeoutExpired:child.terminate();child.wait(timeout=5);rc=child.returncode
            log.close()
            if not op.exists():op.write_text(json.dumps(dict(status='UNKNOWN_outer',seconds=time.monotonic()-begin,exit_code=rc))+'\n')
            out=json.loads(op.read_text());row=dict(id=spec['id'],order=order,output=pin(op),**{k:v for k,v in out.items() if k!='key'});rows.append(row)
            print(json.dumps(row),flush=True)
    finally:
        for _,_,child,log,_,_ in jobs:
            if child.poll() is None:child.terminate();child.wait(timeout=5)
            log.close()
    put('PILOT_SEAL.json',dict(rows=rows,clock=clock('stage1 outputs sealed checkpoint')))
def eval_pilot():
    p=verify();clock('before stage1 evaluation');seal=json.loads((OUT/'PILOT_SEAL.json').read_text());rows=[]
    for row in seal['rows']:
        assert pin(ROOT/row['output']['path'])==row['output'];out=json.loads((ROOT/row['output']['path']).read_text())
        ans=json.loads((GEN/'evaluator'/f"{row['id']}.json").read_text());packet=json.loads((GEN/'inputs'/f"{row['id']}_400.json").read_text())
        fixed=canon(ans['key']);legal(fixed);assert [physical(fixed,p) for p in ans['plaintext']]==ans['ciphertext']
        r={k:v for k,v in row.items() if k not in ['output','first_use_nodes','first_use_candidates']};used=sorted(set(sum(packet['known'][:-1],[])))
        r.update(used_letters=len(used),key_consistent=False,action_recovery=None,action_exact=None,action_equivalent=None,determined_accuracy=None,overall_accuracy=None,pilot_pass=False)
        if 'key' in out:
            k=out['key'];legal(k);r['key_consistent']=[physical(k,t) for t in packet['known'][:-1]]==packet['ciphertext'][:-1];assert r['key_consistent']
            aa=actions(k);bb=actions(fixed);exact=[];equiv=[]
            for a in used:
                if aa[a]==bb[a]:exact.append(a);continue
                q={**k,'kind':k['kind'][:],'triples':[v[:] for v in k['triples']]};q['kind'][a]=fixed['kind'][a];q['triples'][a]=fixed['triples'][a][:]
                if [physical(q,t) for t in packet['known'][:-1]]==packet['ciphertext'][:-1]:equiv.append(a)
            r.update(action_exact=len(exact),action_equivalent=len(equiv),action_recovered=len(exact)+len(equiv),action_recovery=(len(exact)+len(equiv))/len(used))
            recovered=decode(k,packet['ciphertext'][-1]);held=ans['plaintext'][4];recovered=recovered or []
            labels=set(sum(packet['ciphertext'][:-1],[]));mask=[c in labels for c in packet['ciphertext'][-1]]
            r.update(heldout_valid=len(recovered)==len(held),determined_positions=sum(mask),determined_correct=sum(i<len(recovered) and recovered[i]==a and mask[i] for i,a in enumerate(held)),overall_correct=sum(i<len(recovered) and recovered[i]==a for i,a in enumerate(held)),heldout_characters=len(held),unseen_deck_entries=83-len(labels))
            r['determined_accuracy']=r['determined_correct']/sum(mask) if sum(mask) else None;r['overall_accuracy']=r['overall_correct']/len(held);r['pilot_pass']=r['key_consistent'] and r['action_recovery']>=.9
        branch=[]
        for a,(n,c) in enumerate(zip(out.get('first_use_nodes',[]),out.get('first_use_candidates',[]))):
            if n:branch.append(dict(letter=a,first_use_evaluations=n,attempted_legal_or_surviving_candidates=c,mean=c/n))
        r['branching']=branch;rows.append(r)
    counts={o:sum(r['pilot_pass'] for r in rows if r['order']==o) for o in ['default','V1']}
    res=dict(rows=rows,qualifying=counts,pilot_pass=max(counts.values())>=1,median_seconds={o:statistics.median(r['seconds'] for r in rows if r['order']==o) for o in counts},clock=clock('stage1 evaluated checkpoint'))
    put('PILOT_RESULTS.json',res);print(json.dumps({k:v for k,v in res.items() if k!='rows'}))
    if not res['pilot_pass']:
        put('NOT_RUN.json',dict(reason='Both pilot orderings0of2; explicit all-subsequent-stage STOP.',main='NOT_RUN',main_plants_generated=0,tiebreak='NOT_RUN',tiebreak_accuracy_before=None,tiebreak_accuracy_after=None,R0='NOT_RUN',R2='NOT_RUN',wrong_main='NOT_RUN',clock=clock('pilot stop checkpoint')))
if __name__=='__main__':
    setup()
    {'compile':compile_solver,'development':development,'freeze':freeze,'pilot':run_pilot,'evaluate':eval_pilot}[sys.argv[1]]()
