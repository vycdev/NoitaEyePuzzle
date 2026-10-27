"""Synthetic-only exact ambiguity audit. All generated writes are repository-local."""
import ast
from collections import Counter, defaultdict
import concurrent.futures
import ctypes
from datetime import datetime, timezone
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import re
import struct
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/ring_plaintext_identifiability_20261027'
GEN=OUT/'generated'
START='2026-10-27T20:23:00+00:00'
SEED=202610272023
LIMIT=10800
LENGTHS=[98,102,117,101,136,123,118,119,113]
CRIBS=[24,24,24,5,9,5,20,20,20]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
sys.dont_write_bytecode=True
for sub in ['tmp','pip-cache','native','inputs','truth','outputs']:(GEN/sub).mkdir(parents=True,exist_ok=True)
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),PIP_CACHE_DIR=str(GEN/'pip-cache'),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')

def read(p):return json.loads(Path(p).read_bytes())
def put(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,separators=(',',':'));f.write('\n')
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def awake():
    v=ctypes.c_ulonglong();assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(v));return v.value/1e7
def clock(stage):
    p=OUT/'CLOCK.jsonl';now=time.time();a=awake()
    if not p.exists():
        put(p,dict(epoch=now,awake=a,initial=now-datetime.fromisoformat(START).timestamp()))
    first=json.loads(p.read_text().splitlines()[0]);active=first['initial']+a-first['awake']
    v=dict(stage=stage,utc=datetime.now(timezone.utc).isoformat(),awake_seconds=active,remaining_seconds=LIMIT-active,wall_minus_awake_seconds=max(0,now-first['epoch']-a+first['awake']))
    with p.open('a') as f:f.write(json.dumps(v)+'\n')
    if active>=LIMIT:raise TimeoutError('Three-hour measured awake cap')
    return v
def borrow(path,names):
    tree=ast.parse((ROOT/path).read_text(encoding='utf8'));nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),globals())
borrow('scripts/ring_coverage_solver_20261027.py',['functions','corpus','ring_key','ring_legal','simulate','encrypt_ring'])
functions()
borrow('scripts/ring_coverage_closeout_20261027.py',['ordinary_key'])

def housekeeping():
    clock('Before housekeeping')
    p=ROOT/'notes/IDEAS.md';text=p.read_text(encoding='utf8');rows=[]
    for n in [3,4]:
        path=ROOT/f'notes/pending/marathon{n}_IDEAS_ROWS.md';raw=path.read_text(encoding='utf8')
        raw=raw.replace('(../IDEA_MARATHON_4_20261027.md)','(IDEA_MARATHON_4_20261027.md)')
        rows.append(dict(path=path.relative_to(ROOT).as_posix(),pin=pin(path),rows=sum(x.startswith('|') for x in raw.splitlines())-2))
        text+='\n\n## Integrated side marathon '+str(n)+' — October 27\n\n'+raw
    summary='The two merged side marathons have now been folded into this ledger: marathon 3 ran twenty screens (one retained as UNCLEAR after dependence checks), and marathon 4 ran twelve screens, all NOTHING. Neither found a readable message or new cipher SIGNAL.\n\n'
    p.write_text(summary+text,encoding='utf8',newline='\n')
    for row in rows:(ROOT/row['path']).unlink()
    put(OUT/'HOUSEKEEPING.json',dict(rows=rows,summary=summary,clock=clock('Housekeeping complete')))

def setup():
    clock('Before scope and protocol')
    paths=['AGENTS.md','data/research-map.json','scripts/ring_coverage_solver_20261027.py','scripts/ring_coverage_closeout_20261027.py','scripts/near_class_recovery_gate_20261025.py','scripts/near_class_cycle_view_20261026.py','scripts/lag83_and_progressive_form_20261027.py','scripts/anomaly_scan_20261025.py','notes/RING_ASSIGNMENT_SOLVER_20261027.md']
    paths += [f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json' for lang in ['en','fi']]
    paths += [f'results/lag83_and_progressive_form_20261027/generated/native/lm_{lang}.f32' for lang in ['en','fi']]
    put(OUT/'SCOPE.json',dict(start_utc=START,cap_awake_seconds=LIMIT,seed=SEED,baseline=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),historical_pins=[pin(ROOT/p) for p in paths],input_allowlist=paths+['notes/IDEAS.md','README.md','scripts/build_research_map.py','scripts/check_artifact_budget.py','tests/test_research_map.cjs','web/research-map.template.html','web/research-map.css','web/research-map.js','notes/pending/marathon3_IDEAS_ROWS.md','notes/pending/marathon4_IDEAS_ROWS.md'],owned=['scripts/ring_plaintext_identifiability_20261027.py','scripts/ring_plaintext_identifiability_20261027.cpp','results/ring_plaintext_identifiability_20261027/','notes/RING_PLAINTEXT_IDENTIFIABILITY_20261027.md','notes/IDEAS.md','research-map.html'],restrictions='Synthetic only; no Eye read/hash/fit, private fixture/historical answers, game/saves/login/download/install/contact/external posts/other-process intervention/settings/power/event logs. No AGENTS changes. One agent; at most four task-owned native workers, single-threaded.',clock=clock('Scope checkpoint')))
    put(OUT/'PROTOCOL.json',dict(seed=SEED,cases='Fresh 4 English/4 Finnish; unchanged nine lengths and exact opening tree; historical all-template char/.12 edited source and books, same-source diagnostic not held-out generalization.',components='True phi and bank supplied; true site-to-letter map additionally supplied ONLY to isolate language ranking from naming; planted swaps used as centres of exact diagnostic fibers, not a recovery claim.',search='Exhaust every identity/unordered legal swap for each action with all others fixed; preserve full nine-body ciphertext and exact opening relationships. Collapse outputs by entire read-site sequence; retain multiplicities and fixed-activity-count witnesses. Attempt exact global chronological DFS separately under fixed awake cap; any timeout supplies no exhaustive global count. No annealing.',symmetry='phi(0)=0; unordered endpoints u<v; unused non-bank actions identity; deduplicate token vectors rather than keys. No removal of output-changing alternatives.',rules='Independent bank; T_r(r+1) outside bank; identity or one fixed swap per letter reused at every occurrence in all nine reset bodies. Historical activity is independent Bernoulli(.5), NOT exactly floor(A/2). Also test equal planted count and equal planted mask, and separate fresh exact-floor(A/2) controls if needed.',language='Frozen ordinary corpus 4gram table plus a higher-order corpus character model trained before draws; argmax log probability on complete named texts, ties fail exact unique selection. No annealing or parameter tuning; same true naming for all alternatives. Strong neural LM unavailable locally unless discovered; do not call a 4gram model a strong neural LM.',interpretation='One legal different plaintext disproves injectivity. Local/exact-fiber counts are lower bounds on the unrestricted class, not exhaustive global counts. Noninjectivity alone does not prove an empirical 3/4 gate impossible; quantify only certified ambiguity. Gate unchanged.',clock=clock('Protocol checkpoint before plants')))

def generate():
    clock('Before fresh plants');rng=random.Random(SEED);rows=[]
    for lang in ['en','fi']:
        c=corpus(lang);a=len(c['alphabet'])
        for j in range(4):
            stem=f'plant_{lang}_{j}';pt=source(c,rng);k=single83(rng,a);ct=physical(k,pt);rk=ring_key(k)
            tok=[[rk['phi'][k['read'][b]] for b in row] for row in pt]
            assert simulate(rk,ct)['tokens']==tok and pairs(ct)==PREFIX
            packet=dict(id=stem,language=lang,alphabet=c['alphabet'],ciphertext=ct,phi=rk['phi'],bank=rk['bank'],x=rk['x'],y=rk['y'],mapping=rk['lambda_'],tokens=tok)
            put(GEN/'inputs'/f'{stem}.json',packet);put(GEN/'truth'/f'{stem}.json',dict(plaintext=pt,key=k,ring=rk))
            path=GEN/'inputs'/f'{stem}.txt'
            with path.open('x') as f:
                f.write(f'83 {a} 9\n');f.write(' '.join(map(str,LENGTHS))+'\n')
                for v in ['phi','bank','x','y','mapping']:f.write(' '.join(map(str,packet[v]))+'\n')
                for row in ct:f.write(' '.join(map(str,row))+'\n')
            rows.append(dict(id=stem,language=lang,input=pin(path),truth=pin(GEN/'truth'/f'{stem}.json'),active=sum(x>=0 for x in rk['x'])))
    put(OUT/'INPUTS.json',dict(rows=rows,clock=clock('Fresh plants checkpoint')))

def build():
    clock('Before exact native build');src=ROOT/'scripts/ring_plaintext_identifiability_20261027.cpp';exe=GEN/'native/exact.exe'
    cmd=['clang++','-O3','-std=c++17','-Wall','-Wextra',str(src),'-o',str(exe)]
    r=subprocess.run(cmd,cwd=GEN/'tmp',capture_output=True,text=True);(GEN/'native/build.log').write_text(r.stdout+r.stderr,encoding='utf8');assert r.returncode==0,r.stderr
    put(OUT/'BUILD.json',dict(command=cmd,source=pin(src),binary=pin(exe),clock=clock('Build checkpoint')))

def search():
    clock('Before exact search stage')
    def one(row):
        stem=row['id'];paths={}
        for mode,seconds in [('single',0),('pairs',180),('global',120)]:
            p=GEN/'outputs'/f'{stem}.{mode}.json'
            if not p.exists():
                cmd=[str(GEN/'native/exact.exe'),mode,str(GEN/'inputs'/f'{stem}.txt'),str(seconds),str(p)]
                r=subprocess.run(cmd,cwd=GEN/'tmp',capture_output=True,text=True);assert r.returncode==0,r.stderr
            paths[mode]=pin(p)
        print(json.dumps(dict(id=stem,completed=True)),flush=True);return dict(id=stem,outputs=paths)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,read(OUT/'INPUTS.json')['rows']))
    put(OUT/'SEARCH.json',dict(rows=rows,clock=clock('Exact search checkpoint')))

def analyze():
    clock('Before independent replay and ambiguity accounting');rows=[]
    for item in read(OUT/'INPUTS.json')['rows']:
        stem=item['id'];q=read(GEN/'inputs'/f'{stem}.json');truth=read(GEN/'truth'/f'{stem}.json');base=list(itertools.chain.from_iterable(q['tokens']));a=len(q['alphabet'])
        v=read(GEN/'outputs'/f'{stem}.pairs.json');single=read(GEN/'outputs'/f'{stem}.single.json');summary=[];changed=Counter();mask_changed=Counter();count_changed=Counter()
        witness_file=GEN/'inputs'/f'{stem}.witnesses.txt'
        wf=witness_file.open('x');wf.write(str(sum(sum(name in rec for name in ['witness','same_mask_witness','same_count_witness']) for rec in v['sequences']))+'\n')
        for z,rec in enumerate(v['sequences']):
            tok=rec['tokens'];diff=[i for i,(u,w) in enumerate(zip(base,tok)) if u!=w]
            for i in diff:changed[i]+=1
            if rec['same_mask_keys']:
                for i in diff:mask_changed[i]+=1
            if rec['same_count_keys']:
                for i in diff:count_changed[i]+=1
            # Independent ordinary deck reencryption; audits ALL output witnesses.
            chunks=[];at=0
            for ln in LENGTHS:chunks.append(tok[at:at+ln]);at+=ln
            for name in ['witness','same_mask_witness','same_count_witness']:
                if name not in rec:continue
                k=dict(phi=q['phi'],bank=q['bank'],**rec[name]);assert ring_legal(k)
                wf.write(' '.join(map(str,tok+k['x']+k['y']))+'\n')
                if z<3:
                    named=[[q['mapping'][r] for r in row] for row in chunks]
                    ok=ordinary_key(k,q['mapping']);assert legal(ok)
                    assert physical(ok,named)==q['ciphertext']
                    assert simulate(k,q['ciphertext'])['tokens']==chunks
                if name=='same_mask_witness':assert [x>=0 for x in k['x']]==[x>=0 for x in q['x']]
                if name=='same_count_witness':assert sum(x>=0 for x in k['x'])==sum(x>=0 for x in q['x'])
            # Equal length ciphertext imposes equal length decoded plaintext;
            # Hamming/substitution distance is exact, Levenshtein separately below.
            summary.append(dict(index=z,hamming=len(diff),different_positions=diff,same_count=bool(rec['same_count_keys']),same_mask=bool(rec['same_mask_keys']),changed_actions=rec['minimum_changed_actions']))
        wf.close()
        audit_path=GEN/'outputs'/f'{stem}.physical_audit.json'
        process=subprocess.run([str(GEN/'native/audit.exe'),'audit',str(GEN/'inputs'/f'{stem}.txt'),str(witness_file),str(audit_path)],cwd=GEN/'tmp',capture_output=True,text=True);assert process.returncode==0,process.stderr
        def loc(i):
            at=0
            for b,ln in enumerate(LENGTHS):
                if i<at+ln:return dict(body=b,time=i-at)
                at+=ln
        row=dict(id=stem,language=q['language'],characters=sum(LENGTHS),planted_active=sum(x>=0 for x in q['x']),single_sequences=len(single['sequences']),single_same_count=sum(x['same_count_keys']>0 for x in single['sequences']),single_same_mask=sum(x['same_mask_keys']>0 for x in single['sequences']),sampled_sequences=len(summary),same_count_sequences=sum(x['same_count'] for x in summary),same_mask_sequences=sum(x['same_mask'] for x in summary),hamming_histogram=dict(sorted(Counter(x['hamming'] for x in summary).items())),count_hamming_histogram=dict(sorted(Counter(x['hamming'] for x in summary if x['same_count']).items())),mask_hamming_histogram=dict(sorted(Counter(x['hamming'] for x in summary if x['same_mask']).items())),different_positions=[dict(index=i,**loc(i),sequences=n) for i,n in sorted(changed.items())],same_count_positions=[dict(index=i,**loc(i),sequences=n) for i,n in sorted(count_changed.items())],same_mask_positions=[dict(index=i,**loc(i),sequences=n) for i,n in sorted(mask_changed.items())],pair_complete=v['pair_complete'],pair_tried=v['pair_tried'],pair_valid=v['pair_valid'],global_search=read(GEN/'outputs'/f'{stem}.global.json'),global_class_complete=False,independent_physical_audit=read(audit_path))
        put(GEN/'outputs'/f'{stem}.analysis.json',dict(summary=row,sequences=summary))
        rows.append(row);print(json.dumps(dict(id=stem,sequences=len(summary),same_count=row['same_count_sequences'],same_mask=row['same_mask_sequences'])),flush=True)
    put(OUT/'AMBIGUITY.json',dict(rows=rows,counts='All counts include planted sequence. Single fiber counts exact; global class counts are certified lower bounds. Radius-two domain includes only actions individually surviving full single fibers.',independent_reencryption='Every reported unique sequence has ordinary physical-deck re-encryption witnesses, including its count/mask witnesses; all nine bodies and all repeated actions checked.',clock=clock('Independent replay checkpoint')))

def exact_half():
    clock('Before separately declared exact-half control cohort')
    put(OUT/'EXACT_HALF_PROTOCOL.json',dict(seed=SEED+100000,model='Same single-cycle law and source; replace Bernoulli activity with a uniformly chosen mask of exactly floor(A/2) active letters. Resample legal unordered pairs uniformly for those letters. No selection for ambiguity.',search='Exhaust all one-action fibers and same surviving-domain two-action slice,60awake seconds/case. Count-filter uses exactly floor(A/2), also test unchanged activity mask. Four workers. No global recovery/gate claim.',clock=clock('Exact-half protocol before draws')))
    rng=random.Random(SEED+100000);rows=[]
    for lang in ['en','fi']:
        c=corpus(lang);a=len(c['alphabet'])
        for j in range(4):
            stem=f'half_{lang}_{j}';pt=source(c,rng);k=single83(rng,a);k['transpositions']=[[-1,-1] for _ in range(a)]
            for b in rng.sample(range(a),a//2):
                while True:
                    k['transpositions'][b]=sorted(rng.sample(range(83),2))
                    if legal(k):break
            ct=physical(k,pt);rk=ring_key(k);assert sum(x>=0 for x in rk['x'])==a//2
            packet=dict(id=stem,language=lang,alphabet=c['alphabet'],ciphertext=ct,phi=rk['phi'],bank=rk['bank'],x=rk['x'],y=rk['y'],mapping=rk['lambda_'],tokens=[[rk['phi'][k['read'][b]] for b in row] for row in pt])
            put(GEN/'inputs'/f'{stem}.json',packet);put(GEN/'truth'/f'{stem}.json',dict(plaintext=pt,key=k,ring=rk))
            path=GEN/'inputs'/f'{stem}.txt'
            with path.open('x') as f:
                f.write(f'83 {a} 9\n');f.write(' '.join(map(str,LENGTHS))+'\n')
                for v in ['phi','bank','x','y','mapping']:f.write(' '.join(map(str,packet[v]))+'\n')
                for row in ct:f.write(' '.join(map(str,row))+'\n')
            rows.append(dict(id=stem,language=lang,input=pin(path),truth=pin(GEN/'truth'/f'{stem}.json')))
    put(OUT/'INPUTS_HALF.json',dict(rows=rows,clock=clock('Exact-half fresh generation checkpoint')))
    def one(row):
        stem=row['id'];op=GEN/'outputs'/f'{stem}.pairs.json'
        r=subprocess.run([str(GEN/'native/exact.exe'),'pairs',str(GEN/'inputs'/f'{stem}.txt'),'60',str(op)],cwd=GEN/'tmp',capture_output=True,text=True);assert r.returncode==0,r.stderr
        v=read(op);summary=dict(id=stem,sequences=len(v['sequences']),same_count_sequences=sum(s['same_count_keys']>0 for s in v['sequences']),same_mask_sequences=sum(s['same_mask_keys']>0 for s in v['sequences']),pair_complete=v['pair_complete'],output=pin(op))
        print(json.dumps(summary),flush=True);return summary
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(one,rows))
    put(OUT/'EXACT_HALF.json',dict(rows=results,clock=clock('Exact-half search checkpoint')))

def source_origins():
    """Replay exact fresh generators, recording their unedited source templates."""
    clock('Before source-support replay');original=globals()['source_packet'];origin=[]
    def traced(s,alpha,tree,rng):
        base=original(s,alpha,tree,rng);clone=random.Random();clone.setstate(rng.getstate());b=clone.randrange(9)
        positions=base['positions'];bend=s.index(' ',positions[b]+CRIBS[b]);row=[]
        for i,p in enumerate(positions):
            e=s.index(' ',p+CRIBS[i]);tail=s[bend:positions[b]+700];leading=' ' if tail.startswith(' ') else '';tail=leading+' '.join(tail.split());text=tail.strip()
            row.append(dict(edit_start=e-p+int(bool(leading)),editable_positions=min(130,len(text)),mu=.12*min(110,len(text)),base=(s[p:e]+leading+text)[:LENGTHS[i]]))
        origin.append(row);return base
    globals()['source_packet']=traced
    for group,offset in [('plant',0),('half',100000)]:
        rng=random.Random(SEED+offset)
        for lang in ['en','fi']:
            c=corpus(lang);a=len(c['alphabet'])
            for j in range(4):
                stem=f'{group}_{lang}_{j}';pt=source(c,rng);k=single83(rng,a)
                if group=='half':
                    k['transpositions']=[[-1,-1] for _ in range(a)]
                    for b in rng.sample(range(a),a//2):
                        while True:
                            k['transpositions'][b]=sorted(rng.sample(range(83),2))
                            if legal(k):break
                truth=read(GEN/'truth'/f'{stem}.json');assert pt==truth['plaintext'] and k==truth['key']
                put(GEN/'truth'/f'{stem}.origin.json',dict(rows=origin[-1],conditioning='Actual sampled public-corpus root positions and shared tail choice; this is a stronger evaluator-only source oracle. Exact positive support and conditional Poisson-channel likelihood, not unconditional source probability.'))
    globals()['source_packet']=original
    put(OUT/'SOURCE_REPLAY.json',dict(cases=16,seed_replay='PASS',formula='Poisson thinning: rate=mu/number_editable_positions; symmetric A-symbol no-self jumps give P(same)=1/A+(1-1/A)*exp(-rate*A/(A-1)); P(each different)=(1-exp(-rate*A/(A-1)))/A. Fixed prefix chars outside channel have probability one or zero.',clock=clock('Source-support replay checkpoint')))

def language():
    clock('Before language ranking; no decoded texts inspected')
    put(OUT/'LANGUAGE_PROTOCOL.json',dict(timing='Methods fixed in initial protocol; detailed smoothing frozen now after numeric draws/search, before decoded-text inspection. Correction: corpus higher-order training occurs now, not before plant generation as the initial protocol aspirational wording said. No outcome-based tuning.',max_order=8,smoothing='Natural corpus counts; unigram .5 pseudocount, each longer context (count+20*shorter_prob)/(context_total+20). Final channel probability .88*P+.12/A. Space-padded initial history. Exact complete-text argmax, ties fail unique exact.',ordinary='Unchanged frozen historical 4gram tables; full named text, true naming supplied as diagnostic.',key_prior='Bernoulli .5 identity or .5/(C(83,2)-A) per legal swap independently. Relative log prior = -active*log(C(83,2)-A). Compare maximum over retained keys, and equal-count/equal-mask restrictions separately. Not marginalizing full key class.',source_oracle='Actual root positions/shared tail choice supplied to evaluator; exact conditional Poisson symmetric substitution channel. Show support counts and likelihood maxima; no plaintext fitted or generated from model.',neural_judge='Current Codex model as a blinded in-context semantic judge; shortlist union planted, ordinary4gram maximum, order8 maximum and equal-count/order8 maximum. Randomize options, conceal planted identities and all scores, show common text plus edits. Seal choice before revealing answer mapping. Restricted candidate-set experiment, no neural likelihood claims.',clock=clock('Language parameters checkpoint')))
    results=[];blind=[];answers={}
    for lang in ['en','fi']:
        c=corpus(lang);a=len(c['alphabet']);raw=bytes(c['alphabet'].index(ch) for ch in c['text']);tables=[None];denoms=[None]
        for n in range(1,9):
            tab=Counter(raw[i:i+n] for i in range(len(raw)-n+1));tables.append(tab)
            den=Counter()
            if n>1:
                for key,num in tab.items():den[key[:-1]]+=num
            denoms.append(den)
        cache={};lm=(ROOT/f'results/lag83_and_progressive_form_20261027/generated/native/lm_{lang}.f32').read_bytes()
        def prob(window):
            if window in cache:return cache[window]
            p=(tables[1][window[-1:]]+.5)/(len(raw)+.5*a)
            for n in range(2,len(window)+1):
                key=window[-n:];p=(tables[n][key]+20*p)/(denoms[n][key[:-1]]+20)
            value=math.log(.88*p+.12/a);cache[window]=value;return value
        for j in range(4):
            stem=f'plant_{lang}_{j}';q=read(GEN/'inputs'/f'{stem}.json');v=read(GEN/'outputs'/f'{stem}.pairs.json');origin=read(GEN/'truth'/f'{stem}.origin.json')['rows'];base=bytes(q['mapping'][r] for row in q['tokens'] for r in row)
            scores=[];named=[]
            for z,s in enumerate(v['sequences']):
                text=bytes(q['mapping'][r] for r in s['tokens']);named.append(text);score4=0.;score8=0.;source_score=0.;supported=True;at=0
                for b,ln in enumerate(LENGTHS):
                    row=text[at:at+ln];padded=bytes([a-1])*7+row
                    for t in range(ln):
                        w=padded[t:t+8];score8+=prob(w);h=w[-4:];idx=((h[0]*a+h[1])*a+h[2])*a+h[3];score4+=struct.unpack_from('<f',lm,4*idx)[0]
                    org=origin[b];uned=bytes(c['alphabet'].index(ch) for ch in org['base']);rate=org['mu']/org['editable_positions'];decay=math.exp(-rate*a/(a-1));ps=1/a+(1-1/a)*decay;pd=(1-decay)/a
                    for t,ch in enumerate(row):
                        if org['edit_start']<=t<org['edit_start']+org['editable_positions']:source_score+=math.log(ps if ch==uned[t] else pd)
                        elif ch!=uned[t]:supported=False
                    at+=ln
                active=sum(x>=0 for x in s['witness']['x']);prior=-active*math.log(3403-a)
                # Other stored witnesses may have a different active count.
                for key in ['same_count_witness','same_mask_witness']:
                    if key in s:prior=max(prior,-sum(x>=0 for x in s[key]['x'])*math.log(3403-a))
                scores.append(dict(index=z,score4=score4,score8=score8,source=source_score if supported else None,source_supported=supported,log_key_prior=prior,joint4=score4+prior,joint8=score8+prior,same_count=bool(s['same_count_keys']),same_mask=bool(s['same_mask_keys'])))
            true=named.index(base);report=dict(id=stem,sequences=len(scores),planted_index=true,source_supported=sum(s['source_supported'] for s in scores),same_count_source_supported=sum(s['same_count'] and s['source_supported'] for s in scores),rules={})
            for restriction in ['all','same_count','same_mask']:
                subset=[s for s in scores if restriction=='all' or s[restriction]];rr={}
                for method in ['score4','score8','joint4','joint8','source']:
                    ss=[s for s in subset if s[method] is not None];best=max(s[method] for s in ss);top=[s['index'] for s in ss if abs(s[method]-best)<1e-8]
                    rr[method]=dict(exact_unique=top==[true],top_count=len(top),selected_index=top[0],planted_rank=1+sum(s[method]>scores[true][method]+1e-8 for s in ss),best_minus_true=best-scores[true][method])
                report['rules'][restriction]=rr
            shortlist={true,report['rules']['all']['score4']['selected_index'],report['rules']['all']['score8']['selected_index'],report['rules']['same_count']['score8']['selected_index']}
            shuffled=sorted(shortlist);random.Random(SEED+500000+len(results)).shuffle(shuffled);ref=shuffled[0];reftext=named[ref];options=[]
            at=0;bodytext=[]
            for ln in LENGTHS:bodytext.append(''.join(q['alphabet'][b] for b in reftext[at:at+ln]));at+=ln
            for k,idx in enumerate(shuffled):
                edits=[];at=0
                for b,ln in enumerate(LENGTHS):
                    for t in range(ln):
                        if named[idx][at+t]!=reftext[at+t]:edits.append(dict(body=b,time=t,from_char=q['alphabet'][reftext[at+t]],to_char=q['alphabet'][named[idx][at+t]]))
                    at+=ln
                options.append(dict(option=chr(65+k),edits=edits))
            blind.append(dict(case=stem,reference_text=bodytext,options=options));answers[stem]=dict(planted_option=chr(65+shuffled.index(true)),option_indices=dict(zip([chr(65+k) for k in range(len(shuffled))],shuffled)))
            put(GEN/'outputs'/f'{stem}.language.json',dict(summary=report,scores=scores));results.append(report);print(json.dumps(dict(id=stem,language_ranked=True)),flush=True)
    put(OUT/'LANGUAGE.json',dict(rows=results,clock=clock('Language likelihood ranking checkpoint')))
    put(GEN/'truth/NEURAL_ANSWERS.json',answers);put(GEN/'outputs/NEURAL_BLIND.json',blind)

def edit_distance(a,b):
    if not a:return len(b)
    masks={}
    for i,ch in enumerate(a):masks[ch]=masks.get(ch,0)|(1<<i)
    bits=(1<<len(a))-1;pv=bits;mv=0;score=len(a);top=1<<(len(a)-1)
    for ch in b:
        eq=masks.get(ch,0);xv=eq|mv;xh=(((eq&pv)+pv)^pv)|eq;ph=mv|~(xh|pv);mh=pv&xh
        score+=bool(ph&top)-bool(mh&top);ph=(ph<<1)|1;mh<<=1;pv=(mh|~(xv|ph))&bits;mv=(ph&xv)&bits
    return score

def distances():
    clock('Before exact edit distances and half-cohort audit');rows=[]
    for group in ['plant','half']:
        for lang in ['en','fi']:
            for j in range(4):
                stem=f'{group}_{lang}_{j}';q=read(GEN/'inputs'/f'{stem}.json');v=read(GEN/'outputs'/f'{stem}.pairs.json');base=q['tokens'];cache={};hist=Counter();count_hist=Counter();mask_hist=Counter();changed=set();count_changed=set();mask_changed=set();nearest=1028;nearest_count=1028;nearest_mask=1028;first_witness={}
                if group=='half':
                    wf=(GEN/'inputs'/f'{stem}.witnesses.txt').open('x');wf.write(str(sum(sum(name in rec for name in ['witness','same_count_witness','same_mask_witness']) for rec in v['sequences']))+'\n')
                for rec in v['sequences']:
                    tok=rec['tokens'];at=0;distance=0;hamming=0;diff=[]
                    for b,ln in enumerate(LENGTHS):
                        row=tuple(tok[at:at+ln]);key=(b,row)
                        if key not in cache:cache[key]=edit_distance(base[b],row)
                        distance+=cache[key]
                        for t,(u,w) in enumerate(zip(base[b],row)):
                            if u!=w:diff.append((b,t));hamming+=1
                        at+=ln
                    hist[distance]+=1;changed.update(diff)
                    if hamming:
                        nearest=min(nearest,hamming)
                        if 'all' not in first_witness:first_witness['all']=dict(tokens=tok,action=rec['witness'],different_positions=diff,hamming=hamming,levenshtein=distance)
                    for kind in ['count','mask']:
                        if rec[f'same_{kind}_keys']:
                            (count_hist if kind=='count' else mask_hist)[distance]+=1
                            (count_changed if kind=='count' else mask_changed).update(diff)
                            if hamming:
                                if kind=='count':nearest_count=min(nearest_count,hamming)
                                else:nearest_mask=min(nearest_mask,hamming)
                                if kind not in first_witness:first_witness[kind]=dict(tokens=tok,action=rec[f'same_{kind}_witness'],different_positions=diff,hamming=hamming,levenshtein=distance)
                    if group=='half':
                        for name in ['witness','same_count_witness','same_mask_witness']:
                            if name in rec:wf.write(' '.join(map(str,tok+rec[name]['x']+rec[name]['y']))+'\n')
                audit=None
                if group=='half':
                    wf.close();path=GEN/'outputs'/f'{stem}.physical_audit.json'
                    process=subprocess.run([str(GEN/'native/audit.exe'),'audit',str(GEN/'inputs'/f'{stem}.txt'),str(GEN/'inputs'/f'{stem}.witnesses.txt'),str(path)],cwd=GEN/'tmp',capture_output=True,text=True);assert process.returncode==0,process.stderr;audit=read(path)
                def locations(s):return [dict(body=b,time=t) for b,t in sorted(s)]
                rows.append(dict(id=stem,sequences=len(v['sequences']),levenshtein_histogram=dict(sorted(hist.items())),count_levenshtein_histogram=dict(sorted(count_hist.items())),mask_levenshtein_histogram=dict(sorted(mask_hist.items())),union_changed_positions=locations(changed),count_union_positions=locations(count_changed),mask_union_positions=locations(mask_changed),nearest_nonplanted_hamming=nearest if nearest<1028 else None,nearest_count_hamming=nearest_count if nearest_count<1028 else None,nearest_mask_hamming=nearest_mask if nearest_mask<1028 else None,physical_audit=audit))
                put(GEN/'outputs'/f'{stem}.counterexamples.json',first_witness)
                print(json.dumps(dict(id=stem,edit_audit=True)),flush=True)
    put(OUT/'DISTANCES.json',dict(rows=rows,clock=clock('Exact edit and half-audit checkpoint')))

def finite_checks():
    clock('Before finite edit oracle')
    words=[bytes(v) for n in range(5) for v in itertools.product(range(3),repeat=n)];pairs_checked=0
    for a in words:
        for b in words:
            row=list(range(len(b)+1))
            for i,x in enumerate(a):
                nxt=[i+1]
                for j,y in enumerate(b):nxt.append(min(nxt[-1]+1,row[j+1]+1,row[j]+(x!=y)))
                row=nxt
            assert edit_distance(a,b)==row[-1];pairs_checked+=1
    put(OUT/'EDIT_ORACLE.json',dict(status='PASS',pairs=pairs_checked,alphabet=3,lengths='0..4',independent='Ordinary dynamic-programming edit matrix vs bit-parallel Myers implementation.',clock=clock('Finite edit oracle checkpoint')))

def compact():
    clock('Before compact counterexamples and source support audit');rows=[];half_support=[]
    langrows={x['id']:x for x in read(OUT/'LANGUAGE.json')['rows']}
    for group in ['plant','half']:
        for lang in ['en','fi']:
            for j in range(4):
                stem=f'{group}_{lang}_{j}';q=read(GEN/'inputs'/f'{stem}.json');v=read(GEN/'outputs'/f'{stem}.pairs.json');base=[t for row in q['tokens'] for t in row];origin=read(GEN/'truth'/f'{stem}.origin.json')['rows'];supported=[]
                for idx,s in enumerate(v['sequences']):
                    at=0;valid=True
                    for b,ln in enumerate(LENGTHS):
                        text=bytes(q['mapping'][r] for r in s['tokens'][at:at+ln]);org=origin[b];uned=bytes(q['alphabet'].index(ch) for ch in org['base']);start=org['edit_start'];end=start+org['editable_positions']
                        if text[:start]!=uned[:start] or text[end:]!=uned[end:]:valid=False;break
                        at+=ln
                    if valid:supported.append(idx)
                if group=='half':half_support.append(dict(id=stem,sequences=len(v['sequences']),source_supported=len(supported),same_count_supported=sum(v['sequences'][i]['same_count_keys']>0 for i in supported),same_mask_supported=sum(v['sequences'][i]['same_mask_keys']>0 for i in supported)))
                candidates=[]
                for idx in supported:
                    s=v['sequences'][idx];diff=[i for i,(a,b) in enumerate(zip(base,s['tokens'])) if a!=b]
                    if diff:candidates.append((not bool(s['same_count_keys']),not bool(s['same_mask_keys']),len(diff),idx,diff))
                _,_,_,idx,diff=min(candidates);s=v['sequences'][idx];keyname='same_mask_witness' if s['same_mask_keys'] else 'same_count_witness' if s['same_count_keys'] else 'witness';w=s[keyname]
                changes=[dict(site=r,planted=[q['x'][r],q['y'][r]],alternative=[w['x'][r],w['y'][r]]) for r in range(83) if (q['x'][r],q['y'][r])!=(w['x'][r],w['y'][r])]
                positions=[]
                for i in diff:
                    at=0
                    for b,ln in enumerate(LENGTHS):
                        if i<at+ln:positions.append(dict(body=b,time=i-at,planted_site=base[i],alternative_site=s['tokens'][i],planted_char=q['alphabet'][q['mapping'][base[i]]],alternative_char=q['alphabet'][q['mapping'][s['tokens'][i]]]));break
                        at+=ln
                rows.append(dict(id=stem,input=pin(GEN/'inputs'/f'{stem}.json'),sequence_index=idx,same_count=bool(s['same_count_keys']),same_mask=bool(s['same_mask_keys']),source_supported=True,planted_active=sum(x>=0 for x in q['x']),alternative_active=sum(x>=0 for x in w['x']),changed_actions=changes,changed_outputs=positions))
    put(OUT/'COUNTEREXAMPLES.json',dict(rows=rows,method='Each entry reconstructs from its new synthetic input and only the listed action replacements; unlisted actions, coordinates, bank and letter names remain fixed. Full ordinary physical reencryption already audited.',clock=clock('Compact counterexamples checkpoint')))
    put(OUT/'HALF_SOURCE_SUPPORT.json',dict(rows=half_support,clock=clock('Half-source support checkpoint')))

def report():
    checkpoint=clock('Before report and ledger');amb=read(OUT/'AMBIGUITY.json')['rows'];dist={x['id']:x for x in read(OUT/'DISTANCES.json')['rows']};lm=read(OUT/'LANGUAGE.json')['rows'];half=read(OUT/'EXACT_HALF.json')['rows'];neural=read(OUT/'NEURAL_RESULTS.json');support=read(OUT/'HALF_SOURCE_SUPPORT.json')['rows']
    rates={restriction:{method:sum(x['rules'][restriction][method]['exact_unique'] for x in lm) for method in ['score4','score8','joint4','joint8','source']} for restriction in ['all','same_count','same_mask']}
    summary=dict(main_cases=8,characters_per_case=1027,unique_sequence_lower_bounds=[x['sampled_sequences'] for x in amb],total_sequences=sum(x['sampled_sequences'] for x in amb),same_count_ambiguous=sum(x['same_count_sequences']>1 for x in amb),same_mask_ambiguous=sum(x['same_mask_sequences']>1 for x in amb),half_count_ambiguous=sum(x['same_count_sequences']>1 for x in half),half_mask_ambiguous=sum(x['same_mask_sequences']>1 for x in half),language_unique_rates=rates,neural_shortlist=dict(correct=neural['correct'],total=neural['total']),global_enumeration_complete=False,verdict='Not exactly identifiable. Sparse alternatives but broadly distributed ambiguity; no proven near-uniqueness or <75% Bayes ceiling.',owner_gate_changed=False,gate_credit=0,eye_access=False,clock=checkpoint)
    put(OUT/'SUMMARY.json',summary)
    def line(x):
        dd=dist[x['id']];mx=max(map(int,x['hamming_histogram']));positions=x['different_positions']
        return f"| {x['id']} | {x['single_sequences']:,} | {x['sampled_sequences']:,} | {x['same_count_sequences']:,} | {x['same_mask_sequences']:,} | 1–{mx} | {len(positions)} | {min(p['time'] for p in positions)}–{max(p['time'] for p in positions)} |"
    table='\n'.join(line(x) for x in amb)
    halftable='\n'.join(f"| {x['id']} | {x['sequences']:,} | {x['same_count_sequences']:,} | {x['same_mask_sequences']:,} |" for x in half)
    lmtable='\n'.join(f"| {name} | {rates[r]['score4']}/8 | {rates[r]['score8']}/8 | {rates[r]['joint4']}/8 | {rates[r]['joint8']}/8 | {rates[r]['source']}/8 |" for r,name in [('all','All sampled legal keys'),('same_count','Planted active count fixed'),('same_mask','Planted activity mask fixed')])
    main_witness=sum(x['independent_physical_audit']['witnesses'] for x in amb);half_witness=sum((x['physical_audit'] or {}).get('witnesses',0) for x in dist.values())
    text=f'''# Ring plaintext identifiability — October 27, 2026

**Exact plaintext is not identifiable in this model.** Eight fresh plants have at least **1,443–20,198 distinct legal plaintext token sequences each** for exactly the same complete ciphertext, even with the true coordinates, bank and letter names supplied. Across the eight packets the certified set contains **98,014 sequences**, including the eight planted sequences. This is distinct from unused-key or slot-naming ambiguity: actual emitted read sites and named characters change. Every sampled alternative also has positive probability under the actual planted source's edit channel.

These are **lower bounds, not exhaustive counts of the unrestricted equivalence classes**. The unrestricted exact searches all cap before any leaf. This run settles failure of injectivity; it does not complete global class enumeration, prove a small global diameter, or establish that a 3-of-4 statistical recovery gate is impossible. No Eye input is read, hashed or fitted. No gate passes, protocol for an Eye run, Tier2 promotion, or new cipher SIGNAL follows. AGENTS.md and its owner decision are unchanged.

## Scope and clock

Owner/orchestrator Tier1 direction; conservative start **{START}**, cap **10,800 measured awake seconds**, including housekeeping and closeout. This report checkpoint is **{checkpoint['utc']}**, **{checkpoint['awake_seconds']:.3f} awake seconds**. Windows QueryUnbiasedInterruptTime measures awake elapsed time; the interval before the first sample is fully charged. [CLOCK.jsonl](../results/ring_plaintext_identifiability_20261027/CLOCK.jsonl) records stage starts/checkpoints. At most eight single-threaded task-owned native processes overlap (four main, four exact-half controls), below the owner's twelve-worker ceiling. Wake requests use ES_CONTINUOUS|ES_SYSTEM_REQUIRED and reset on normal or exception exit. No other process, worktree, system/tool/power setting or event log is touched.

Housekeeping finished at20:26:20UTC, about200 charged seconds from start. Twenty marathon3 rows and twelve marathon4 rows were incorporated into notes/IDEAS.md; both pending files were then deleted. Their wording and narrow verdicts remain: one retained UNCLEAR in marathon3, all12marathon4 screens NOTHING, no readable text/new SIGNAL. The relative marathon4 report link was corrected for its new ledger location. [Receipt](../results/ring_plaintext_identifiability_20261027/HOUSEKEEPING.json).

All bulk data, executables and temporary/cache/build files stay repository-local under this task's ignored generated directory; compact receipts and manifests stay in its results directory. No installs, downloads, game/saves/login, private fixture, historical answers, external posting/contact or sibling-worktree access. Only the requested commit/push closes out the run. Exact inputs and preserved historical pins: [scope](../results/ring_plaintext_identifiability_20261027/SCOPE.json).

## Exact finite searches and their limits

The frozen single83-cycle law emits, advances every card one site, then applies the emitted site's identity or single unordered swap. The27English/30Finnish read sites form an independent bank, and each action must also keep T_r(r+1) outside the bank. Exactly the historical nine lengths total1,027characters, with all36 opening relationships. Fresh seeds are fixed before generation; same public books and historical all-template char/.12 source, so this is same-source diagnosis rather than independent-corpus validation. True site-to-letter naming is additionally supplied to isolate swap ambiguity from ordinary substitution ambiguity. This is an evaluator-aided component experiment, not unknown-key recovery.

Each one-action fiber exhausts **every identity and legal unordered swap at one site**, with all other planted actions fixed. There are3,377 choices/site for English and3,374for Finnish. Endpoint order, the ring rotation phi(0)=0, and non-bank unused actions are canonical. Keys collapse only by the **entire decoded token vector** for reporting. Same-output actions are retained separately before combination because their unseen states can interact.

The second slice exhausts or deterministically samples pairs of actions from those individually surviving domains, with every other action planted. Every combination replays every use in all nine reset bodies. This is not all radius-two assignments: two changes that fail separately but succeed together are outside that slice. Its180awake-second/roughly20,000sequence cap is checked every1,024combinations; it can slightly exceed20,000. The pair slice completes only for plant_en_1 and plant_en_2. No annealing, language-guided search or approximate coverage is used. [Search receipts](../results/ring_plaintext_identifiability_20261027/SEARCH.json).

An independent unrestricted chronological DFS branches over every legal action at first use, replays all known prefixes across resets, prunes only a proved uncovered read, and ignores unused actions at leaves. It has a120awake-second/case cap. **All8cap with0leaves**: no exhaustive global count or forced-action claim. The broad finite key upper bounds with coordinates/bank fixed are3,377^27 and3,374^30; names are fixed for the plaintext comparison. Exact-count and exact-mask subsets have respectively binomial(A,H)*(3403−A)^H and(3403−A)^H possible action tables before ciphertext constraints. These upper bounds do not close the large gap to the certified counts.

## Counts, distances and locations

All counts include the planted sequence. Single-fiber counts are exact within that declared slice; combined counts are lower bounds for the unrestricted class. Distances are character substitutions to the planted text. Independent per-body Levenshtein distances agree with these maxima here; complete histograms and every changed body/time location are in [ambiguity](../results/ring_plaintext_identifiability_20261027/AMBIGUITY.json) and [distances](../results/ring_plaintext_identifiability_20261027/DISTANCES.json). Times and body indices are zero-based.

| Case | Exact one-action sequences | Combined lower bound | Same active count | Same activity mask | Non-planted differences | Union of changed positions | Reset-time range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{table}

Each individual sampled alternative changes at most17/1,027characters (at least98.34%agreement), but their differences span **86–265positions per packet**. The same-count subsets span0–159positions. Therefore “a few fixed ambiguous characters” is not established: many different sparse forks exist, and larger unseen alternatives remain possible. Some forks appear as early as time18; most changed positions are after time83. The exact position lists, not only these extrema, are retained.

## Which model rules remove them

The independent legal bank, extra T_r(r+1) condition, identity/single-swap action, and one fixed action reused for the same letter across **all** its occurrences in **all nine** bodies are enforced before retention. None removes the retained alternatives. Every candidate physically re-encrypts every ciphertext character; no missing-output projection or language repair occurs.

Historical “half-active” means **independent Bernoulli(.5) activity**, not exactly half the letters. Thus every retained main alternative has positive key prior. Fixing the *observed planted count* removes many sequences but leaves non-planted alternatives in **7/8**cases; fixing the entire activity mask leaves alternatives in **6/8**. The main planted counts15/12/16/14EN and15/17/21/16FI are not an exact-floor-half draw. Applying a hard floor-half rule to those plants would reject seven planted keys and would be an invalid comparison.

A separately declared fresh4EN4FI cohort draws a uniform mask of exactlyfloor(A/2)active letters, then uniform legal swaps. It uses60awake seconds for the same exact fibers/pair slice, without selecting plants for ambiguity. Exact-count ambiguity survives **7/8**; exact-mask ambiguity survives **6/8**. One unique sampled class is no proof of global uniqueness. [Protocol](../results/ring_plaintext_identifiability_20261027/EXACT_HALF_PROTOCOL.json), [counts](../results/ring_plaintext_identifiability_20261027/EXACT_HALF.json).

| Exact-half case | Sampled sequences before count rule | Sequences retaining exactly half | Also same mask |
| --- | ---: | ---: | ---: |
{halftable}

Of{sum(x['sequences'] for x in support):,}sampled exact-half sequences, **{sum(x['source_supported'] for x in support):,}** have positive support under their actual source roots/edit channel. Twenty-one half_en_2 sequences fail that supplied-root prefix check; no claim of zero probability under every other corpus root follows. Supported alternatives still leave7/8count-fixed and6/8mask-fixed plants ambiguous. [Support audit](../results/ring_plaintext_identifiability_20261027/HALF_SOURCE_SUPPORT.json).

[Compact counterexamples](../results/ring_plaintext_identifiability_20261027/COUNTEREXAMPLES.json) specify action replacements and every changed output for all16plants, with same-count/mask witnesses where found. They reconstruct from the pinned new input and preserve all unlisted components. Their complete bulk token vectors remain ignored and manifest-pinned.

## Language and exact source-prior selection

All scoring uses the true names of the read sites. The ordinary historical4gram table is unchanged. The second model is an interpolated8gram corpus character model, strength20at longer contexts, unigram pseudocount.5, followed by a.88natural/.12uniform channel. Training occurs after numeric draws/search but before decoded-text inspection; this corrects the initial protocol's aspirational “before draws” wording. Parameters are recorded before scoring, without tuning to these outcomes. These are corpus models, **not neural language models**.

The key-prior diagnostic adds−H*log(3403−A), the exact relative Bernoulli/swap prior for a stored key witness. It takes the best *stored witness* per token vector (ordinary, same-count or same-mask), not a sum over its full key class and not a global posterior. The “source oracle” additionally reveals the actual sampled corpus roots and shared unedited tail, then scores the exact conditional Poisson substitution channel. This is stronger source information than any ordinary LM receives, and is diagnostic only.

Unique planted-text argmax rates (ties fail):

| Candidate restriction | 4gram | 8gram | 4gram+stored-key prior | 8gram+stored-key prior | Conditional source oracle |
| --- | ---: | ---: | ---: | ---: | ---: |
{lmtable}

Across all sampled candidates, wrong texts beat the planted4gram score by6.20–15.15nats and8gram by6.22–15.47nats. Even the actual-source oracle does not uniquely select any planted text: three cases tie at the maximum; five have strictly better alternatives. The observed edit channel gives **positive probability to all98,014main sequences**, including every same-count/mask witness. Poisson thinning yields P(same)=1/A+(1−1/A)*exp(−mu*A/(K*(A−1))) and P(each different)=(1−exp(−mu*A/(K*(A−1))))/A at each ofKeditable positions; unchanged prefixes are checked exactly. Nonzero source support, rather than grammatical appearance, is the relevant identifiability condition. [Seed/source replay](../results/ring_plaintext_identifiability_20261027/SOURCE_REPLAY.json), [scores](../results/ring_plaintext_identifiability_20261027/LANGUAGE.json).

The current Codex model also made **blinded in-context semantic choices** on2–4candidate shortlists: planted text plus ordinary4gram,8gram and count-fixed8gram winners, deduplicated and shuffled. All nine bodies and the exact option edits were shown; scores and answer mapping were concealed until English and Finnish choices were separately sealed. Result **3/8exact (EN3/4, FI0/4)**. This is a strong neural model's **restricted semantic-choice experiment**, not neural log-likelihood maximization over all98,014sequences. No locally available full-class neural likelihood run was made. The single agent did not inspect the new answers before sealing; this is an auditable workflow, not OS security isolation or an independent judge. An initial Finnish console display used replacement glyphs; all Finnish text was re-displayed unambiguously with Unicode escapes before sealing. Stored UTF8artifacts were unaffected. [Choices and result](../results/ring_plaintext_identifiability_20261027/NEURAL_RESULTS.json).

## Verdict and gate proposal for the owner

**Not exactly identifiable.** Explicit different named plaintexts satisfy the same ciphertext, all required key rules and a positive-probability source realization. This disproves an injective inverse even with extra components supplied. The observed alternatives are individually sparse, but their union is broad; the full class is not enumerated, so “almost identifiable with only a few globally ambiguous positions” is unproved.

**Non-injectivity does not imply that no solver can pass a3-of-4random planted gate.** A non-injective model can still assign most posterior mass to one answer and exceed75%average success. This run proves failure of a universal exact guarantee and failure of these tested selectors; it does not give a solver-independent upper bound below75%. The orchestrator should tell the owner that exact uniqueness fails, without asserting the stronger unsupported gate-impossibility claim. The original owner's gate remains active and unchanged.

For consideration only, a precise amendment is: **in at least3/4fresh cases per language, under a completely frozen unknown-key pipeline, recover the coordinates, read bank and site-to-letter map up to the declared cycle gauge; return a legal plaintext with at least98%character agreement (at most20/1,027errors), and independently certify that every residual difference belongs to the legal swap-induced ciphertext-equivalence class with those same recovered components and the frozen activity rule. Every output must exactly re-encrypt all nine bodies. Matched nulls under identical settings must produce no valid readable text. Seal all outputs and certificates before revealing answers.** Component equality and the numerical accuracy requirement prevent success from degenerating into “any ciphertext-consistent text.” The98%choice is a proposed owner tolerance, not a validated cutoff; it requires a new freeze and fresh plants/nulls, and gives this run zero gate credit. This is a proposal, not a gate protocol or authorization to run on the eyes.

## Verification and reproduction

Independent ordinary slot-to-card physical replay checks **{main_witness:,}main and{half_witness:,}exact-half witnesses**, including every reported token vector and its stored activity-count/mask witnesses, across all1,027characters each: **{(main_witness+half_witness)*1027:,}characters**, zero mismatches. A separate16,000full-size randomized1/2/all-action perturbation oracle compares coverage, rejection and full token prefixes in the production card-position decoder against ordinary physical decks; all agree, including incomplete cases. Three first witnesses/case also pass Python ordinary-key conversion/physical replay. Bit-parallel edit distances agree with a separate dynamic-programming oracle on14,641exhaustive ternary word pairs. Historical pins, including AGENTS.md, remain unchanged. [Oracle](../results/ring_plaintext_identifiability_20261027/ORACLES.json), [edit oracle](../results/ring_plaintext_identifiability_20261027/EDIT_ORACLE.json).

The compact receipts include the [summary](../results/ring_plaintext_identifiability_20261027/SUMMARY.json), [generated manifest](../results/ring_plaintext_identifiability_20261027/GENERATED_MANIFEST.json), [reproduction commands](../results/ring_plaintext_identifiability_20261027/REPRODUCE.md) and closeout checks. Native exact search was frozen before its runs; later C++ additions only add independent physical audits/oracles. The original build source is reconstructed and hash-checked in ignored storage. No result is regraded or search rerun under changed scientific functions.

**NEXT:** Derive a Bayes-optimal exact-recovery bound from disjoint equivalent-plaintext pairs on fresh synthetic plants. New direction required; not started here. The suppression-counter task remains retired.
'''
    (ROOT/'notes/RING_PLAINTEXT_IDENTIFIABILITY_20261027.md').write_text(text,encoding='utf8',newline='\n')
    ledger=ROOT/'notes/IDEAS.md';previous=ledger.read_text(encoding='utf8')
    daily='''On October27, fresh synthetic ring plants admitted98,014certified ciphertext-equivalent plaintext sequences in total; global class counts remain lower bounds.
Seven of eight retain ambiguity at the planted active count, and fresh exact-half controls also retain it in seven of eight; differences are sparse but spread across many positions.
Fourgram/eightgram selection recovered0/8exact texts; a blinded neural semantic shortlist judge recovered3/8, with no full-class neural likelihood claim.
We folded marathon3's20rows and marathon4's12rows into this ledger; neither side run produced readable text or a new cipher SIGNAL.
Exact uniqueness fails, but a75%recovery ceiling is unproved; the owner gate is unchanged and the next task would bound optimal recovery from equivalent pairs.

## Ring plaintext identifiability — October27

Owner/orchestrator Tier1; conservative start20:23UTC, three-hour measured awake cap. Synthetic only; no Eye read/hash/fit, owner-gate change/credit, new cipher SIGNAL or Tier2promotion. [Report](RING_PLAINTEXT_IDENTIFIABILITY_20261027.md), [summary](../results/ring_plaintext_identifiability_20261027/SUMMARY.json), [counterexamples](../results/ring_plaintext_identifiability_20261027/COUNTEREXAMPLES.json).

| Tier1 hypothesis | Expected observation / test | Verdict / numerical line |
| --- | --- | --- |
| Full-coverage alternatives differ only by unused keys. | Exhaust all single-action legal fibers; exact deterministic paired slice; explicit nine-body physical re-encryption with coordinates/bank/names supplied. | **NOTHING for uniqueness / CERTIFIED AMBIGUITY:**1,443–20,198distinct token sequences/case;98,014total;1–17changed characters each; unrestricted120ssearches cap0leaves, so counts are lower bounds. |
| Fixing half activity removes the plaintext alternatives. | Historical Bernoulli.5, conditioned planted count/mask, plus separately frozen4EN4FIexact-floor-half controls. | **NOTHING for uniqueness:**main7/8same-count and6/8same-mask ambiguous; exact-half7/8count and6/8mask ambiguous. Independent bank/single swap/repeated-action consistency all enforced. |
| Language or source priors uniquely identify the planted text. | Unchanged4gram, fixed8gram, stored-key prior and actual-root Poisson-channel oracle; full sampled classes. | **NOTHING for reliable exact selection:**4gram0/8,8gram0/8; source oracle0/8unique, three ties/five strictly worse plants. All98,014main alternatives have positive source support. |
| A strong neural reader selects the correct text. | Current Codex semantic judge; shuffled2–4option oracle shortlists; choices sealed before mapping reveal. | **LIMITED CALIBRATION:**3/8exact (EN3/4,FI0/4); no neural likelihood ranking of full class or recovery-gate credit. |
| Sparse differences prove only a few globally ambiguous positions. | Exact Hamming/Levenshtein and union of changed body/time sites. | **NOTHING for global near-uniqueness:**1–17changes/alternative but86–265positions across each sampled class; full class unenumerated. |
| Noninjectivity proves the3-of-4gate impossible for any solver. | Separate strict inverse uniqueness from prior-weighted statistical recovery probability. | **UNCLEAR / NOT PROVED:**legal different positive-probability texts prove no universal exact inverse, not a Bayes success ceiling below75%. Owner proposal:98%plus certified same-component swap-equivalence, exact re-encryption and matched unreadable nulls, requiring a new freeze/owner decision. |

All historical pins/AGENTS.mdpreserved; compact results and ignored generated manifests retained. The two pending marathon files were removed after integration. **NEXT:** Derive a Bayes-optimal exact-recovery bound from disjoint equivalent-plaintext pairs on fresh synthetic plants. Requires new direction; not started here.

## Previous daily summary: ring assignment and merged side runs

'''
    ledger.write_text(daily+previous,encoding='utf8',newline='\n')
    print(json.dumps(summary),flush=True)

def preserve_builds():
    clock('Before frozen source reconstruction')
    current=(ROOT/'scripts/ring_plaintext_identifiability_20261027.cpp').read_text(encoding='utf8')
    oldmain='int main(int argc,char**argv){try{if(argc!=5)throw runtime_error("mode input seconds output");Wake wake;string mode=argv[1];if(mode=="global"){Global g(argv[2],stod(argv[3]));g.dfs();g.output(argv[4]);}else{Audit a(argv[2],stod(argv[3]));a.single();if(mode=="pairs")a.pair();a.output(argv[4]);}return 0;}catch(exception&e){cerr<<e.what()<<"\\n";return 2;}}\n'
    original=current[:current.index('void physical_audit(')].replace('#include <random>\n','')+oldmain
    dest=GEN/'native/search_source.cpp';dest.write_text(original,encoding='utf8',newline='\n');assert pin(dest)['sha256']==read(OUT/'BUILD.json')['source']['sha256']
    auditmain='int main(int argc,char**argv){try{if(argc!=5)throw runtime_error("mode input seconds output");Wake wake;string mode=argv[1];if(mode=="audit"){physical_audit(argv[2],argv[3],argv[4]);}else if(mode=="global"){Global g(argv[2],stod(argv[3]));g.dfs();g.output(argv[4]);}else{Audit a(argv[2],stod(argv[3]));a.single();if(mode=="pairs")a.pair();a.output(argv[4]);}return 0;}catch(exception&e){cerr<<e.what()<<"\\n";return 2;}}\n'
    ad=GEN/'native/audit_source.cpp';ad.write_text(current[:current.index('void oracle(')].replace('#include <random>\n','')+auditmain,encoding='utf8',newline='\n')
    # Search definitions (everything before the independent audit) are byte-identical.
    assert current[:current.index('void physical_audit(')].replace('#include <random>\n','')==original[:original.index('int main(')]
    put(OUT/'SOURCE_PRESERVATION.json',dict(original_frozen_source=pin(dest),independent_audit_source=pin(ad),current_source=pin(ROOT/'scripts/ring_plaintext_identifiability_20261027.cpp'),search_definitions_unchanged=True,search_binary=pin(GEN/'native/exact.exe'),audit_binary=pin(GEN/'native/audit.exe'),oracle_binary=pin(GEN/'native/oracle.exe'),changes='After frozen search, add independent physical audit and randomized oracle commands; no search definition changed or search result regraded.',clock=clock('Source reconstruction checkpoint')))

def final_artifacts():
    clock('Before dependency/pin/manifest closeout');checks=[]
    for old in read(OUT/'SCOPE.json')['historical_pins']:
        now=pin(ROOT/old['path']);assert now==old;checks.append(now)
    put(OUT/'PRESERVATION.json',dict(historical_pins_unchanged=True,pins=checks,clock=clock('Historical preservation checkpoint')))
    deps=dict(python=sys.version,clang=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],node=subprocess.check_output(['node','--version'],text=True).strip(),packages='Python standard library only; no new packages/installations.',threads='At most8single-threaded native workers overlapped; parent Python analyses single-threaded; within owner12worker cap.')
    put(OUT/'DEPENDENCIES.json',deps)
    put(OUT/'CORRECTIONS.json',dict(rows=[dict(item='Worker scope',correction='Initial SCOPE anticipated at most4native workers. The separately declared exact-half supplement overlapped4main+4supplement workers, max8, within the owner12cap. Awake elapsed caps ran under shared load, so throughput/count lower bounds depend on that load; this was not a recovery gate.'),dict(item='Language training timing',correction='Higher-order corpus model trained after numeric draws/search, before decoded-text inspection; detailed method fixed before scoring. No outcomes used to tune it.'),dict(item='Key prior',correction='Maximum over stored key witnesses only, not all retained/enumerated keys and not marginal probability over a complete equivalence class.'),dict(item='Unicode display',correction='Finnish console output initially used replacement glyphs; re-displayed Unicode escapes before choices. Stored UTF8texts unchanged.')],clock=clock('Limit/correction checkpoint')))
    manifest=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]
    put(OUT/'GENERATED_MANIFEST.json',dict(owned_directory=GEN.relative_to(ROOT).as_posix(),files=manifest,total_bytes=sum(x['bytes'] for x in manifest),discovery='Only this newly owned generated directory; no historical truth, raw, results or scratch enumeration.',clock=clock('Generated manifest checkpoint')))
    commands='''# Reproduction

Python3.12, clang++17-compatible C++ and Windows kernel32 suffice; no third-party packages. Historical public corpus JSONs and pinned fourgram tables must be present at the exact paths in SCOPE.json. Never open Eye data or historical truth. SEED=202610272023; exact-half seed adds100000.

The original search build source is manifest-pinned in generated/native/search_source.cpp and matches BUILD.json. Current C++ adds audit/oracle commands without changing any search definition. Compile with clang++ -O3 -std=c++17 -Wall -Wextra; outputs and TEMP/TMP must remain in a new repository-local ignored generated directory. Native workers request/reset the permitted system-awake flag. Search inputs are plaintext .txt packets with83,A,9, lengths, phi, bank, x, y, site names, then ciphertext; they deliberately contain the planted center for exact local fibers. These are not blind recovery packets.

The immutable original outputs are not overwritten on replay. The following Python entry sequence creates a fresh ignored replay folder, reuses the same seeds and models, and omits all shared documentation/housekeeping writes. Set TAG to a fresh folder name and invoke with python -c or save the snippet as a repository-local generated .py file. Set PYTHONDONTWRITEBYTECODE=1 before importing.

```python
import os, sys, shutil
sys.dont_write_bytecode = True
sys.path.insert(0, 'scripts')
import ring_plaintext_identifiability_20261027 as r
from datetime import datetime, timezone
TAG = 'replay_fresh'
r.OUT = r.ROOT / 'results/ring_plaintext_identifiability_20261027/generated' / TAG
assert not r.OUT.exists()
r.GEN = r.OUT / 'generated'
for sub in ['tmp','pip-cache','native','inputs','truth','outputs']:
    (r.GEN/sub).mkdir(parents=True, exist_ok=True)
os.environ.update(TEMP=str(r.GEN/'tmp'), TMP=str(r.GEN/'tmp'),
                  PIP_CACHE_DIR=str(r.GEN/'pip-cache'), PYTHONDONTWRITEBYTECODE='1')
r.START = datetime.now(timezone.utc).isoformat()
r.setup(); r.generate(); r.build()
shutil.copyfile(r.GEN/'native/exact.exe', r.GEN/'native/audit.exe')
r.search(); r.exact_half(); r.source_origins()
r.analyze(); r.distances(); r.language(); r.finite_checks(); r.compact()
```

Original execution order: housekeeping, setup, generate, build, search; exact_half overlaps the main search, bringing the combined native maximum to8. source_origins replays16fresh generators. analyze and distances independently audit every retained witness. language trains fixed8gram models and scores all sampled sequences; a separate single-agent semantic judge reads only NEURAL_BLIND.json and seals choices before opening NEURAL_ANSWERS.json. Those forced judgments are not executable neural likelihoods; choice receipts and their timestamps are retained. report, preserve_builds and final_artifacts are documentation/manifest stages, not replay commands for shared files.

Complete one-action counts, seeds and fresh input packets should replay exactly. Awake-capped pair slices and global node counts depend on CPU load; compare legality, reencryption, noninjectivity and declared lower bounds rather than requiring identical capped output counts. The global DFS caps without a leaf; this does not enumerate the full class. Replaying the frozen evidence is not a new blind validation.

Closeout checks: python scripts/build_research_map.py; node tests/test_research_map.cjs; stage only the named new scripts/report/compact receipts, ledger and the two authorized pending-file deletions; python scripts/check_artifact_budget.py; git diff --check. No AGENTS.md edit or research-map data node is part of this Tier1run.
'''
    (OUT/'REPRODUCE.md').write_text(commands,encoding='utf8',newline='\n')

if __name__=='__main__':
    globals()[sys.argv[1]]()
