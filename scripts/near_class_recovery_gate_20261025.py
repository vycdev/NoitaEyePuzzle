"""Isolated synthetic gate controller; no Eye input is opened on a failed gate.

Solver inputs live in generated/solver/, evaluator truth in generated/evaluator/.
The native solver receives only an explicit packet and frozen language table.
"""
from __future__ import annotations
import argparse
import ast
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
import shutil
import subprocess
import sys
import time
import unicodedata
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/near_class_recovery_gate_20261025'
GEN=OUT/'generated'
START='2026-10-25T18:31:00+00:00'
MAX_ACTIVE=18000
LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
SEED=202610251831
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),PIP_CACHE_DIR=str(GEN/'pip-cache'),PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'results/anomaly_scan_20261025/generated/python'))
sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
from anomaly_scan_20261025 import natural_tree,source_packet

def stamp():return datetime.now(timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path):return json.loads(Path(path).read_bytes())
def put(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf8',newline='\n') as f:f.write(json.dumps(obj,separators=(',',':'),ensure_ascii=False)+'\n')
def pin(path):
    path=Path(path);b=path.read_bytes();return dict(path=path.relative_to(ROOT).as_posix(),bytes=len(b),sha256=sha(b))
def awake():
    value=ctypes.c_ulonglong()
    if not ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(value)):raise OSError('awake clock failed')
    return value.value/1e7
def clock(stage):
    # Sleep-excluding Windows interrupt time; no event or power-log access.
    path=OUT/'CLOCK.jsonl';now=time.time();mono=time.perf_counter();unbiased=awake()
    old=[json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []
    if old:
        prev=old[-1];wall=max(0,now-prev['epoch']);active_delta=max(0,unbiased-prev['awake']) if 'awake' in prev else wall
        gap=max(0,wall-active_delta) if wall-active_delta>2 else 0
        active=prev['active_seconds']+wall-gap
        gaps=prev['sleep_gap_seconds']+gap
    else:active=now-datetime.fromisoformat(START).timestamp();gaps=0;gap=0
    row=dict(stage=stage,utc=stamp(),epoch=now,monotonic=mono,awake=unbiased,active_seconds=active,sleep_gap_seconds=gaps,new_gap_seconds=gap,remaining_seconds=MAX_ACTIVE-active)
    with path.open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
    if active>=MAX_ACTIVE:raise TimeoutError('Five-hour measured-time limit')
    return row
def prepare():
    for name in ['tmp','pip-cache','solver','evaluator','sources','development','source_versions']:(GEN/name).mkdir(parents=True,exist_ok=True)
    clock('Stage 1 start: authorization and bounded solver development')
    allow=['AGENTS.md','notes/NEAR_CLASS_HYBRID_20261025.md','notes/NEAR_CLASS_REPLICATION_AND_RECOVERY_PLAN_20261025.md','scripts/near_class_hybrid_20261025.cjs','scripts/related_text_models_20261025.cjs','scripts/anomaly_scan_20261025.py','results/near_class_replication_20261025/generated/CORPUS_en.json','results/near_class_replication_20261025/generated/CORPUS_fi.json','notes/IDEAS.md','data/research-map.json','README.md']
    put(OUT/'SCOPE.json',dict(start_utc=START,first_clock_utc='2026-10-25T18:31:59Z',budget_active_seconds=MAX_ACTIVE,sleep_accounting='Sample UTC and QueryPerformanceCounter/perf_counter at every stage and at <=30-second solver checkpoints. Windows QPC is sleep-excluding; record positive wall-minus-monotonic gaps >2s. No power/event logs.',owner_gate='Exact full plaintext in >=3/4 fresh cases plus no readable matched null; equivalent keys count. New owner section will be committed unchanged.',authorization='Current owner/orchestrator prompt plus AGENTS standing authorization. Full bounded near-class k=1 attempt, optional separately frozen Finnish gate, conditional one Eye run, documentation/commit/push.',owned=['scripts/near_class_recovery_gate_20261025.cpp','scripts/near_class_recovery_gate_20261025.py','results/near_class_recovery_gate_20261025/','notes/NEAR_CLASS_RECOVERY_GATE_20261025.md','notes/IDEAS.md','data/research-map.json','research-map.html','README.md','AGENTS.md'],input_allowlist=allow,conditional_input='data/derived/messages.json, ONLY after a passing gate; no opening or hashing on failure',historical_pins=[pin(ROOT/p) for p in allow if p not in ['AGENTS.md','notes/IDEAS.md','data/research-map.json','README.md']],baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),workers=1,subagents=0,restrictions='All writes/temp/cache repository-local. No private fixture, historical answers, saves, game, login, installation, contact, external posting, other-process intervention, power/event logs or settings changes. Requested git push is authorized closeout.'))
    for p in ['AGENTS.md','notes/IDEAS.md','data/research-map.json','README.md']:
        (GEN/'source_versions'/Path(p).name).write_bytes((ROOT/p).read_bytes())
    print(json.dumps(clock('Stage 1 scope checkpoint')),flush=True)
def alpha(lang):return 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang=='fi' else '')+' '
def norm(s,a):return ' '.join(''.join(c if c in a else ' ' for c in unicodedata.normalize('NFC',s).upper()).split())
def train(lang):
    clock('Stage 1 train independent development language table '+lang)
    c=read(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json');a=alpha(lang);assert c['alphabet']==a
    s=c['text'];ids=np.array([a.index(ch) for ch in s],dtype=np.int32);n=len(a)
    # A smoothed order-four character model, with explicit 12% uniform edits.
    counts=[]
    for order in range(1,5):
        x=ids[:len(ids)-order+1].copy()
        for j in range(1,order):x=x*n+ids[j:len(ids)-order+j+1]
        counts.append(np.bincount(x,minlength=n**order).reshape((-1,n)).astype(np.float64))
    uni=(counts[0][0]+.5)/(counts[0].sum()+.5*n)
    bi=(counts[1]+4*uni)/(counts[1].sum(axis=1,keepdims=True)+4)
    tri=(counts[2]+12*np.tile(bi,(n,1)))/(counts[2].sum(axis=1,keepdims=True)+12)
    quad=(counts[3]+20*np.tile(tri,(n,1)))/(counts[3].sum(axis=1,keepdims=True)+20)
    table=np.log(.88*quad+.12/n).astype('<f4');p=GEN/'development'/f'lm_{lang}.f32';table.tofile(p)
    # Threshold calibrated on 256 development windows with the same edit noise.
    rng=random.Random(SEED+len(a));ce=[]
    for j in range(256):
        at=rng.randrange(len(s)-136);t=list(s[at:at+136]);
        for i in range(len(t)):
            if rng.random()<.12:t[i]=rng.choice(a)
        ce.append(-language_score([[a.index(ch) for ch in t]],table.reshape(-1),n)/len(t))
    put(OUT/f'LANGUAGE_{lang}.json',dict(language=lang,alphabet=a,training=pin(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json'),table=pin(p),method='Order4 conditional probabilities with Dirichlet interpolation: unigram .5 pseudocount, bigram4, trigram12, fourgram20; observed channel .88*P+.12/A. Space is initial context. Full corrected output is scored; repairs receive -12 each; best-shift template match reward .8, aligned fallback preference .35.',readable_cross_entropy_threshold=float(np.quantile(ce,.95)),calibration_windows=256,calibration_mean=float(np.mean(ce)),development_only=True,created_utc=stamp()))
    print(json.dumps(read(OUT/f'LANGUAGE_{lang}.json')),flush=True)
def language_score(pt,table,a):
    total=0.
    for p in pt:
        h=[a-1]*3
        for v in p:total+=float(table[((h[0]*a+h[1])*a+h[2])*a+v]);h=[h[1],h[2],v]
    return total
def legal(k,n=83):
    s,r,ts=k['S'],k['read'],k['transpositions'];assert sorted(s)==list(range(n)) and len(set(r))==len(r)
    if set(s[p] for p in r)&set(r):return False
    for a,(x,y) in enumerate(ts):
        if (x,y)!=(-1,-1) and not 0<=x<y<n:return False
        for p in r:
            q=y if p==x else x if p==y else p
            if s[q]==r[a]:return False
    return True
def key(rng,a,n=83):
    r=rng.sample(range(n),a);outside=[p for p in range(n) if p not in r];img=rng.sample(outside,a);s=[-1]*n
    for x,y in zip(r,img):s[x]=y
    rem=[p for p in range(n) if p not in img];rng.shuffle(rem);it=iter(rem)
    s=[next(it) if v<0 else v for v in s];k=dict(S=s,read=r,transpositions=[[-1,-1] for _ in range(a)])
    for b in range(a):
        if rng.random()<.5:
            while True:
                k['transpositions'][b]=sorted(rng.sample(range(n),2))
                if legal(k,n):break
    assert legal(k,n);return k
def physical(k,pt,n=83):
    # Independent card-to-slot representation; C++ uses inverse action updates.
    result=[]
    for p in pt:
        deck=list(range(n));ct=[]
        for a in p:
            ct.append(deck[k['read'][a]]);x,y=k['transpositions'][a];s=k['S'];old=deck
            deck=[old[s[y if q==x else x if q==y else q]] for q in range(n)]
        result.append(ct)
    return result
def packet(path,ct,a,n=83):
    with Path(path).open('x',encoding='ascii') as f:
        f.write(f'{n} {a} {len(ct)}\n'+' '.join(map(str,map(len,ct)))+'\n')
        for c in ct:f.write(' '.join(map(str,c))+'\n')
def keyfile(path,k):
    Path(path).write_text(' '.join(map(str,k['S']+k['read']+list(itertools.chain.from_iterable(k['transpositions'])))),encoding='ascii')
def compile_solver():
    clock('Stage 1 compile native solver')
    p=GEN/'solver'/'recovery.exe';cmd=['clang++','-O3','-std=c++17',str(ROOT/'scripts/near_class_recovery_gate_20261025.cpp'),'-o',str(p)]
    r=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True);(GEN/'development'/'compile.txt').write_text(r.stdout+r.stderr,encoding='utf8');assert r.returncode==0,r.stderr
    name='BUILD_v2.json' if (OUT/'BUILD.json').exists() else 'BUILD.json'
    put(OUT/name,dict(command=cmd,source=pin(ROOT/'scripts/near_class_recovery_gate_20261025.cpp'),binary=pin(p),created_utc=stamp()))
    print('Native build complete',flush=True)
def controls():
    clock('Stage 1 small and full-size independent known-key controls')
    lm=np.fromfile(GEN/'development'/'lm_en.f32','<f4');rng=random.Random(SEED+1);rows=[]
    for trial in range(12):
        n=6 if trial<6 else 83;a=3 if trial<6 else 27
        table=np.log(np.full(a**4,1/a)).astype('<f4') if a==3 else lm
        mp=GEN/'development'/f'control_model_{trial}.f32';table.tofile(mp)
        k=key(rng,a,n);pt=[[rng.randrange(a) for _ in range(40)] for _ in range(3)];pt[1][:9]=pt[0][:9];pt[2][:5]=pt[0][:5]
        ct=physical(k,pt,n);p=GEN/'development'/f'control_{trial}.txt';packet(p,ct,a,n);kp=p.with_suffix('.key');keyfile(kp,k);dest=p.with_suffix('.out.json')
        r=subprocess.run([str(GEN/'solver'/'recovery.exe'),str(p),str(mp),'0','19',str(dest),str(kp)],cwd=ROOT,text=True,capture_output=True);assert r.returncode==0,r.stderr
        v=read(dest);assert v['plaintext']==pt and v['repairs']==0
        assert abs(v['language_log_probability']-language_score(pt,table,a))<1e-8
        assert all(all(x!=y for x,y in zip(c,c[1:])) for c in ct)
        rows.append(dict(trial=trial,cards=n,alphabet=a,messages=3,characters=120,repairs=v['repairs'],score_error=abs(v['language_log_probability']-language_score(pt,table,a))))
    put(OUT/'CONTROLS.json',dict(status='PASS',rows=rows,independent_physical_messages=36,characters=1440,gate_credit=0,scope='Supplied-key correctness, not unknown-key recovery; six6-card and six83-card cases, Python card-to-slot encryption versus C++ inverse-position decoding, ngram score agreement, exact no-doubles.',created_utc=stamp()))
    print('12 independent controls pass',flush=True)
def development():
    clock('Stage 1 unknown-key small validation and full-size benchmark')
    c=read(ROOT/'results/near_class_replication_20261025/generated/CORPUS_en.json');rng=random.Random(SEED+81);rows=[]
    for trial in range(3):
        n=6 if trial<2 else 83;a=3 if trial<2 else 27;pt=source(c,rng)
        if a==3:
            vowels=set('AEIOUY');pt=[[2 if c['alphabet'][v]==' ' else 0 if c['alphabet'][v] in vowels else 1 for v in p] for p in pt]
            ids=np.array([2 if ch==' ' else 0 if ch in vowels else 1 for ch in c['text']],dtype=np.int32);counts=[]
            for order in range(1,5):
                x=ids[:len(ids)-order+1].copy()
                for j in range(1,order):x=x*a+ids[j:len(ids)-order+j+1]
                counts.append(np.bincount(x,minlength=a**order).reshape((-1,a)).astype(float))
            un=(counts[0][0]+.5)/(counts[0].sum()+.5*a);bi=(counts[1]+4*un)/(counts[1].sum(axis=1,keepdims=True)+4);tri=(counts[2]+12*np.tile(bi,(a,1)))/(counts[2].sum(axis=1,keepdims=True)+12);quad=(counts[3]+20*np.tile(tri,(a,1)))/(counts[3].sum(axis=1,keepdims=True)+20)
            model=GEN/'development'/f'toy_lm_{trial}.f32';np.log(.88*quad+.12/a).astype('<f4').tofile(model)
        else:model=GEN/'development'/'lm_en.f32'
        k=key(rng,a,n);ct=physical(k,pt,n);p=GEN/'development'/f'free_{trial}.txt';packet(p,ct,a,n);dest=p.with_suffix('.output.json');seconds=20 if a==3 else 40
        with (GEN/'development'/f'free_{trial}.log').open('x',encoding='utf8') as log:
            r=subprocess.run([str(GEN/'solver'/'recovery.exe'),str(p),str(model),str(seconds),str(SEED+trial),str(dest)],cwd=GEN/'solver',stdout=log,stderr=subprocess.STDOUT)
        assert r.returncode==0;v=read(dest);right=sum(x==y for pp,qq in zip(pt,v['plaintext']) for x,y in zip(pp,qq));rows.append(dict(trial=trial,cards=n,alphabet=a,seconds=v['seconds'],evaluations=v['evaluations'],repairs=v['repairs'],exact_plaintext=pt==v['plaintext'],fraction_correct=right/sum(LENGTHS),reencryption=physical(v['key'],v['plaintext'],n)==ct))
        clock('Stage 1 development case '+str(trial)+' checkpoint');print(json.dumps(rows[-1]),flush=True)
    put(OUT/'DEVELOPMENT.json',dict(created_utc=stamp(),rows=rows,gate_credit=0,scope='Development source is the previously used English training book. Tiny alphabet projection can extend openings and is easier than the full gate. No inference of full-size recovery power.'))
    put(OUT/'TIMING_CORRECTION.json',dict(created_utc=stamp(),original_scope_wording_correction='Initial SCOPE clock description incorrectly called QPC/perf_counter sleep-excluding. Before any solver run, all budget clocks were changed to QueryUnbiasedInterruptTime. First two preparation samples conservatively counted all wall time. No sleep gap was observed; no experimental result was affected.',clock='Windows QueryUnbiasedInterruptTime,100nsunits, excludes sleep/hibernate. All awake elapsed time including orchestration counted, not sum of worker CPU seconds. UTC and perf_counter retained for gap diagnostics.',source='https://learn.microsoft.com/en-us/windows/win32/api/realtimeapiset/nf-realtimeapiset-queryunbiasedinterrupttime',preparation_error='prepare completed SCOPE/backups/checkpoint but its final print raised duplicate-stage TypeError; corrected print without rerunning or replacing receipts.'))
def fetch(lang,book):
    clock('Stage 2 fetch unused source before freeze '+lang)
    url=f'https://www.gutenberg.org/cache/epub/{book}/pg{book}.txt';raw=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle public-text research'}),timeout=60).read()
    p=GEN/'sources'/f'pg{book}.txt';p.write_bytes(raw);s=raw.decode('utf-8-sig');st=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',s);en=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s);assert st and en;s=norm(s[st.end():en.start()],alpha(lang));tree,meta=natural_tree(s)
    put(GEN/'evaluator'/f'corpus_{lang}.json',dict(alphabet=alpha(lang),text=s,tree=tree))
    put(OUT/f'SOURCE_{lang}.json',dict(language=lang,book=book,url=url,raw=pin(p),normalized_sha256=sha(s.encode()),normalized_characters=len(s),**meta,created_utc=stamp(),independence='New book, excluded from solver language training and development. Source full text remains in evaluator storage; solver receives no corpus/candidate bank.'))
    assert tree['candidates'],'No complete natural opening root; select another book before freezing'
    print(json.dumps(read(OUT/f'SOURCE_{lang}.json')),flush=True)
def source(c,rng):
    base=source_packet(c['text'],c['alphabet'],c['tree'],rng);s=c['text'];positions=base['positions'];cps=[24,24,24,5,9,5,20,20,20];b=rng.randrange(9);end=lambda p:s.index(' ',p)
    bend=end(positions[b]+cps[b]);out=[]
    for i in range(9):
        p=positions[i];e=end(p+cps[i]);prefix=s[p:e];tail=s[bend:positions[b]+700];leading=' ' if tail.startswith(' ') else '';tail=leading+' '.join(tail.split());text=tail
        # Exactly the historical all/char/.12 Poisson edit channel.
        mu=.12*min(110,len(text.strip()));stop=math.exp(-mu);prod=1.;events=-1
        while prod>stop:prod*=rng.random();events+=1
        leading=' ' if text.startswith(' ') else '';text=text.strip()
        for _ in range(events):
            at=rng.randrange(min(130,len(text)));new=rng.choice(c['alphabet'])
            while new==text[at]:new=rng.choice(c['alphabet'])
            text=text[:at]+new+text[at+1:]
        t=(prefix+leading+text)[:LENGTHS[i]];assert len(t)==LENGTHS[i];out.append([c['alphabet'].index(ch) for ch in t])
    assert pairs(out)==PREFIX;return out
def pairs(ct):
    out=[]
    for a,b in itertools.combinations(ct,2):
        t=0
        while t<min(len(a),len(b)) and a[t]==b[t]:t+=1
        out.append(t)
    return out
def null(rng,n=83):
    ct=[]
    for i,ln in enumerate(LENGTHS):
        row=[]
        for t in range(ln):
            forced=None;banned={row[-1]} if row else set()
            for j in range(i):
                cp=PREFIX[list(itertools.combinations(range(9),2)).index((j,i))]
                if t<cp:forced=ct[j][t]
                elif t==cp:banned.add(ct[j][t])
            row.append(forced if forced is not None else rng.choice([v for v in range(n) if v not in banned]))
        ct.append(row)
    assert pairs(ct)==PREFIX;return ct
def freeze(lang,seconds):
    clock('Stage 2 freeze complete '+lang+' gate BEFORE case generation')
    assert read(OUT/'CONTROLS.json')['status']=='PASS';src=read(OUT/f'SOURCE_{lang}.json');lm=read(OUT/f'LANGUAGE_{lang}.json')
    pins=[pin(ROOT/'scripts/near_class_recovery_gate_20261025.cpp'),pin(ROOT/'scripts/near_class_recovery_gate_20261025.py'),pin(GEN/'solver'/'recovery.exe'),pin(GEN/'development'/f'lm_{lang}.f32')]
    put(OUT/f'FREEZE_{lang}.json',dict(created_utc=stamp(),model='N83; D absorbed into observed-label coordinates, D=id. Uniform legal S mapping all read sites outside read set, ordered distinct read bank. Each fixed T_a independently identity p.5 or a uniformly sampled legal unordered single swap. U_a(p)=S(T_a(p)). Emit before update. Full legal-key checks on every mutation. Endpoints ordered; common-factor ambiguity irrelevant to exact plaintext success.',framing=dict(names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],lengths=LENGTHS,pair_openings=PREFIX,c0='opaque/excluded',reset='Same D=id before each c1; first-eight entire c1 bodies plus entireE5; no special header letter, reading reversal or extra reset',alphabet=alpha(lang)),solver='12-chain parallel tempering at .4,.7,1.2,2,3.5,6,10,18,30,50,85,140. Legal shuffle/read/letter/swap mutations 40/20/12/24/4 percent including3-cycle shuffle move;4 proposals/chain/sweep; replica swaps every8sweeps; one high-chain random restart every512sweeps. Greedy error-correcting decoder projects missing reads by one deck-card swap, penalized12 nats; at mismatch choose best noisy4gram letter with .35 aligned-template preference, subject to exact shared-opening tree. Score=sum noisy4gram logP -12repairs +.8 best-shift[-24,24] template matches above1/A after position32, at least32overlap. Select maximum score, deterministic tie/order. Repairs are diagnostic only and can NEVER count as a valid decode.',language=lm,budget_seconds_per_case=seconds,budget_measure='Native QueryUnbiasedInterruptTime sleep-excluding elapsed time including all search initialization, with UTC/QPC sleep-gap accounting; compilation, packet I/O and evaluation separate. One process per case, same machine and budget. Repeated/restarted gate forbidden.',cases='4 fresh English/Finnish source sets (language of this freeze) from evaluator-only new book, exact lengths/openings, all-template char/.12, new independent keys. 4 matched random no-double output tries with identical lengths/opening tree. Randomized opaque case IDs; solver gets only numeric ciphertext, A,N,lengths and frozen score table, never source text/key/type/answers.',source=src,null='Uniform random outgoing labels excluding previous output and sibling fork labels; common opening trie copied exactly. No preserved target histogram or introduced English.',blind='Generator/evaluator storage separate from solver directory. Native binary cannot discover truth: only explicit packet/table paths, no network or arbitrary file enumeration. Controller launches blind input list, hashes completed outputs immediately, then evaluates only after all8sealed. Agent does not open truth before all8seals. This is input isolation, not OS security against malicious code.',success='>=3/4 plants have all1027 plaintext symbols exactly right; equivalent keys accepted. Also require zero repair, legal model key, independent complete physical re-encryption, and no null with a readable result. Readable uses zero repairs, exact re-encryption and average noisy4gram crossentropy <=development95thpercentile in >=3messages AND aggregate. Review all sealed outputs in full after reveal. Any partial/capped plant fails. No Eye input read/hash before passing.',readability_threshold=lm['readable_cross_entropy_threshold'],prediction='Every zero-repair candidate independently re-encrypted across all1027symbols; all data fit means no new heldout Eye prediction. Known all9length/opening facts conditioned, not independent signal.',actual_run='Only after passing; identical solver and budget, seed=solver_base+8*1031; one run on first-eight entire c1 bodies and entire E5, c0 excluded. No heldout claim.',seeds=dict(generator=SEED+(0 if lang=='en' else 100000),solver_base=SEED+200000+(0 if lang=='en' else 100000)),pins=pins))
    print('Frozen '+lang+' gate',flush=True)
def generate(lang):
    clock('Stage 2 generate fresh blinded '+lang+' plants and nulls')
    protocol=read(OUT/f'FREEZE_{lang}.json');rng=random.Random(protocol['seeds']['generator']);c=read(GEN/'evaluator'/f'corpus_{lang}.json');cases=[]
    records=[]
    for j in range(4):
        pt=source(c,rng);k=key(rng,len(alpha(lang)));ct=physical(k,pt);assert pairs(ct)==PREFIX
        records.append(dict(type='plant',plant=j+1,key=k,plaintext=pt,ciphertext=ct));records.append(dict(type='null',null=j+1,ciphertext=null(rng)))
    rng.shuffle(records)
    truth={}
    for i,row in enumerate(records):
        ident=f'{lang}_{i+1:02d}';p=GEN/'solver'/f'{ident}.txt';packet(p,row['ciphertext'],len(alpha(lang)));truth[ident]=row
        cases.append(dict(id=ident,input=pin(p),solver_seed=protocol['seeds']['solver_base']+i*1031))
    put(GEN/'evaluator'/f'truth_{lang}.json',truth);put(OUT/f'INPUTS_{lang}.json',dict(created_utc=stamp(),freeze_sha256=pin(OUT/f'FREEZE_{lang}.json')['sha256'],cases=cases,truth_commitment=pin(GEN/'evaluator'/f'truth_{lang}.json')))
    clock('Stage 2 '+lang+' all8 input commitments checkpoint');print('Generated 8 opaque '+lang+' packets',flush=True)
def run(lang):
    protocol=read(OUT/f'FREEZE_{lang}.json');inputs=read(OUT/f'INPUTS_{lang}.json');seconds=protocol['budget_seconds_per_case']
    for row in inputs['cases']:
        ident=row['id'];seal=OUT/f'SEAL_{ident}.json'
        if seal.exists():continue
        assert all(pin(ROOT/p['path'])==p for p in protocol['pins']),'Frozen implementation/model changed'
        clk=clock('Stage 2 before blind case '+ident);assert clk['remaining_seconds']>seconds+120
        dest=GEN/'solver'/f'{ident}.output.json';assert not dest.exists(),'Never silently restart an unsealed case'
        cmd=[str(GEN/'solver'/'recovery.exe'),str(ROOT/row['input']['path']),str(GEN/'development'/f'lm_{lang}.f32'),str(seconds),str(row['solver_seed']),str(dest)]
        with (GEN/'solver'/f'{ident}.log').open('x',encoding='utf8') as log:
            env=dict(os.environ,NOITA_GATE_AWAKE_DEADLINE=str(awake()+clk['remaining_seconds']-60))
            child=subprocess.Popen(cmd,cwd=GEN/'solver',stdout=log,stderr=subprocess.STDOUT,env=env)
            # Poll only our child. Periodic samples/checkpoints exclude sleep gaps.
            while child.poll() is None:
                time.sleep(10);clock('blind case '+ident+' timing checkpoint')
        assert child.returncode==0,ident
        v=read(dest);put(seal,dict(id=ident,sealed_utc=stamp(),output=pin(dest),input=row['input'],freeze_sha256=inputs['freeze_sha256'],seconds=v['seconds'],repairs=v['repairs'],score=v['score'],evaluations=v['evaluations'],proposals=v['proposals'],complete_budget=v['complete_budget']))
        clock('Stage 2 sealed '+ident+' case checkpoint');print(json.dumps(dict(stage='SEALED',**read(seal))),flush=True)
    put(OUT/f'ALL_SEALED_{lang}.json',dict(created_utc=stamp(),seals=[pin(OUT/f"SEAL_{r['id']}.json") for r in inputs['cases']],answers_revealed=False))
    print('ALL8 SEALED; evaluation now permitted for '+lang,flush=True)
def evaluate(lang):
    clock('Stage 2 reveal answers ONLY after all8 seals '+lang);assert read(OUT/f'ALL_SEALED_{lang}.json')['answers_revealed'] is False
    inp=read(OUT/f'INPUTS_{lang}.json');assert pin(GEN/'evaluator'/f'truth_{lang}.json')==inp['truth_commitment'];truth=read(GEN/'evaluator'/f'truth_{lang}.json');protocol=read(OUT/f'FREEZE_{lang}.json');rows=[];a=alpha(lang);table=np.fromfile(GEN/'development'/f'lm_{lang}.f32','<f4')
    for spec in inp['cases']:
        ident=spec['id'];seal=read(OUT/f'SEAL_{ident}.json');assert pin(ROOT/seal['output']['path'])==seal['output'];v=read(ROOT/seal['output']['path']);tr=truth[ident];pt=v['plaintext'];ct=tr['ciphertext'];valid=legal(v['key']);reencrypt=physical(v['key'],pt)==ct
        ce=[-language_score([p],table,len(a))/len(p) for p in pt];mean=-language_score(pt,table,len(a))/sum(LENGTHS);readable=valid and reencrypt and v['repairs']==0 and mean<=protocol['readability_threshold'] and sum(x<=protocol['readability_threshold'] for x in ce)>=3
        row=dict(id=ident,type=tr['type'],case_number=tr.get('plant',tr.get('null')),repairs=v['repairs'],language_cross_entropy=mean,per_message_cross_entropy=ce,readable=readable,legal_key=valid,independent_full_reencryption=reencrypt,seconds=v['seconds'],evaluations=v['evaluations'],proposals=v['proposals'],score=v['score'])
        if tr['type']=='plant':
            right=sum(x==y for p,q in zip(pt,tr['plaintext']) for x,y in zip(p,q));row.update(correct_characters=right,total_characters=sum(LENGTHS),fraction_correct=right/sum(LENGTHS),exact_plaintext=pt==tr['plaintext'],success=pt==tr['plaintext'] and reencrypt and v['repairs']==0)
        rows.append(row)
        put(GEN/'evaluator'/f'{ident}_revealed.json',dict(**row,output_text=[''.join(a[x] for x in p) for p in pt],truth_text=[''.join(a[x] for x in p) for p in tr['plaintext']] if tr['type']=='plant' else None))
        clock('Stage 2 revealed '+ident+' checkpoint')
    plants=[r for r in rows if r['type']=='plant'];nulls=[r for r in rows if r['type']=='null'];passed=sum(r['success'] for r in plants)>=3 and not any(r['readable'] for r in nulls)
    put(OUT/f'GATE_{lang}.json',dict(created_utc=stamp(),passed=passed,exact_successes=sum(r['success'] for r in plants),plants=sorted(plants,key=lambda r:r['case_number']),nulls=sorted(nulls,key=lambda r:r['case_number']),null_readable=sum(r['readable'] for r in nulls),eyes_authorized=passed,eyes_run=False,failure_scope='Heuristic budget failure is UNKNOWN for the model, not a family exclusion. Corrected decoder text is not a decrypt unless zero repairs and physical re-encryption passes.'))
    print(json.dumps(read(OUT/f'GATE_{lang}.json')),flush=True)

def actual_run(lang):
    gate=read(OUT/f'GATE_{lang}.json');assert gate['passed'],'Gate failed: Eye input remains unopened'
    protocol=read(OUT/f'FREEZE_{lang}.json');assert not (OUT/'EYE_SEAL.json').exists()
    for p in protocol['pins']:assert pin(ROOT/p['path'])==p
    clk=clock('Stage 3 gate passed; authorize single frozen Eye run')
    raw=(ROOT/'data/derived/messages.json').read_bytes();assert sha(raw)=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    d=json.loads(raw)['messages'];ct=[d[n]['values'][1:] for n in protocol['framing']['names']];assert list(map(len,ct))==LENGTHS and pairs(ct)==PREFIX
    p=GEN/'solver'/'eyes.txt';packet(p,ct,len(alpha(lang)));dest=GEN/'solver'/'eyes.output.json'
    seconds=protocol['budget_seconds_per_case'];assert clk['remaining_seconds']>seconds+120
    env=dict(os.environ,NOITA_GATE_AWAKE_DEADLINE=str(awake()+clk['remaining_seconds']-60))
    with (GEN/'solver'/'eyes.log').open('x',encoding='utf8') as log:
        child=subprocess.Popen([str(GEN/'solver'/'recovery.exe'),str(p),str(GEN/'development'/f'lm_{lang}.f32'),str(seconds),str(protocol['seeds']['solver_base']+8*1031),str(dest)],cwd=GEN/'solver',env=env,stdout=log,stderr=subprocess.STDOUT)
        while child.poll() is None:time.sleep(10);clock('Stage 3 Eye run checkpoint')
    assert child.returncode==0;put(OUT/'EYE_SEAL.json',dict(created_utc=stamp(),output=pin(dest),input_sha256=sha(raw),protocol=pin(OUT/f'FREEZE_{lang}.json')))
    v=read(dest);reencrypt=physical(v['key'],v['plaintext'])==ct;table=np.fromfile(GEN/'development'/f'lm_{lang}.f32','<f4');a=alpha(lang);ce=-language_score(v['plaintext'],table,len(a))/sum(LENGTHS)
    put(OUT/'EYE_RESULT.json',dict(created_utc=stamp(),language=lang,repairs=v['repairs'],legal_key=legal(v['key']),independent_full_reencryption=reencrypt,language_cross_entropy=ce,score_readable=v['repairs']==0 and reencrypt and ce<=protocol['readability_threshold'],output_text=[''.join(a[x] for x in p) for p in v['plaintext']],human_read_required=True))
    clock('Stage 3 sealed and independently replayed Eye output');print(json.dumps(read(OUT/'EYE_RESULT.json'),ensure_ascii=False),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage');ap.add_argument('--lang',default='en',choices=['en','fi']);ap.add_argument('--book',type=int);ap.add_argument('--seconds',type=int,default=600);args=ap.parse_args()
    if args.stage in ['prepare','compile_solver','controls','development']:globals()[args.stage]()
    elif args.stage=='fetch':fetch(args.lang,args.book)
    elif args.stage=='freeze':freeze(args.lang,args.seconds)
    elif args.stage in ['train','generate','run','evaluate','actual_run']:globals()[args.stage](args.lang)
    else:raise ValueError(args.stage)
