"""Owner-directed synthetic ring coverage experiment. Never opens Eye input."""
import ast
from collections import Counter, defaultdict
import concurrent.futures
import ctypes
from datetime import datetime, timezone
import hashlib
import itertools
import json
import math
import msvcrt
import os
from pathlib import Path
import random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/ring_coverage_solver_20261027'
GEN = OUT/'generated'
SEED = 202610271706
LENGTHS = [98,102,117,101,136,123,118,119,113]
CRIBS = [24,24,24,5,9,5,20,20,20]
PREFIX = [24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
sys.dont_write_bytecode = True
for sub in ['tmp','pip-cache','native','inputs','truth','outputs','development']:
    (GEN/sub).mkdir(parents=True, exist_ok=True)
os.environ.update(TEMP=str(GEN/'tmp'), TMP=str(GEN/'tmp'), PIP_CACHE_DIR=str(GEN/'pip-cache'),
                  PYTHONDONTWRITEBYTECODE='1', OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')


def read(p): return json.loads(Path(p).read_bytes())


def put(p, obj):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',',':')); f.write('\n')


def pin(p):
    p = Path(p); b = p.read_bytes()
    return dict(path=p.relative_to(ROOT).as_posix(), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def awake():
    v=ctypes.c_ulonglong(); assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(v))
    return v.value/1e7


def clock(stage):
    first=json.loads((OUT/'CLOCK.jsonl').read_text().splitlines()[0]); a=awake(); now=time.time()
    active=first['initial']+a-first['awake']
    v=dict(stage=stage,utc=datetime.now(timezone.utc).isoformat(),epoch=now,awake=a,
           active_seconds=active,remaining_seconds=14400-active,
           wall_minus_awake_seconds=max(0,now-first['epoch']-a+first['awake']))
    # Different controller stages can overlap; serialize append on Windows.
    lock=GEN/'tmp/clock.lock'
    try:
        with lock.open('xb') as f:f.write(b'0')
    except FileExistsError:pass
    with lock.open('r+b') as guard:
        msvcrt.locking(guard.fileno(),msvcrt.LK_LOCK,1)
        try:
            with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v)+'\n')
        finally:
            guard.seek(0);msvcrt.locking(guard.fileno(),msvcrt.LK_UNLCK,1)
    if active>=14400:raise TimeoutError('Four-hour measured awake cap')
    return v


def borrow(path,names):
    tree=ast.parse((ROOT/path).read_text(encoding='utf8'))
    nodes=[x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),globals())


def functions():
    borrow('scripts/anomaly_scan_20261025.py',['lcp','natural_tree','source_packet'])
    borrow('scripts/near_class_recovery_gate_20261025.py',['legal','key','physical','source','pairs','null'])
    borrow('scripts/near_class_cycle_view_20261026.py',['cycle_lengths','single83'])
    borrow('scripts/lag83_and_progressive_form_20261027.py',['coordinates','write_packet'])


def corpus(lang):return read(ROOT/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json')


def ring_key(k):
    phi,lam=coordinates(k);x=[-1]*83;y=[-1]*83
    for b,(u,v) in enumerate(k['transpositions']):
        if u>=0:
            z=phi[k['read'][b]];x[z],y[z]=sorted([phi[u],phi[v]])
    return dict(phi=phi,bank=[int(v>=0) for v in lam],x=x,y=y,lambda_=lam)


def ring_legal(k):
    p,b,x,y=(k[z] for z in ['phi','bank','x','y'])
    if sorted(p)!=list(range(83)) or any(b[z] and b[(z+1)%83] for z in range(83)):return False
    for r in range(83):
        if not b[r]:continue
        u,v=x[r],y[r]
        if (u,v)==(-1,-1):continue
        if not 0<=u<v<83:return False
        z=(r+1)%83;z=v if z==u else u if z==v else z
        if b[z]:return False
    return True


def simulate(k,ct):
    """Independent explicit moving ring: rotate, then swap. Miss => identity."""
    assert ring_legal(k)
    sites=[];hits=0
    for row in ct:
        deck=[-1]*83
        for c,z in enumerate(k['phi']):deck[z]=c
        tokens=[]
        for c in row:
            r=deck.index(c);hit=bool(k['bank'][r]);hits+=hit;tokens.append(r if hit else -1)
            deck=deck[-1:]+deck[:-1]
            if hit and k['x'][r]>=0:
                u,v=k['x'][r],k['y'][r];deck[u],deck[v]=deck[v],deck[u]
        sites.append(tokens)
    return dict(covered=hits,coverage=hits/sum(map(len,ct)),tokens=sites)


def encrypt_ring(k,text):
    ct=[]
    for row in text:
        deck=[-1]*83
        for c,z in enumerate(k['phi']):deck[z]=c
        out=[]
        for r in row:
            assert k['bank'][r];out.append(deck[r]);deck=deck[-1:]+deck[:-1]
            if k['x'][r]>=0:
                u,v=k['x'][r],k['y'][r];deck[u],deck[v]=deck[v],deck[u]
        ct.append(out)
    return ct


def setup():
    paths=['scripts/anomaly_scan_20261025.py','scripts/near_class_recovery_gate_20261025.py',
        'scripts/near_class_cycle_view_20261026.py','scripts/lag83_and_progressive_form_20261027.py',
        'scripts/near_class_cycle_screen_20261026.cpp','scripts/progressive_decomposition_20261027.py',
        'scripts/progressive_decomposition_20261027.cpp','scripts/progressive_decomposition_repair_20261027.cpp',
        'notes/PROGRESSIVE_DECOMPOSITION_20261027.md']
    for lang in ['en','fi']:
        paths += [f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json',
            f'results/lag83_and_progressive_form_20261027/generated/native/lm_{lang}.f32']
    put(OUT/'SCOPE.json',dict(start_utc='2026-10-27T17:04:00+00:00',cap_awake_seconds=14400,
        baseline=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        historical_pins=[pin(ROOT/p) for p in paths],model_input_allowlist=paths,
        owned_paths=['scripts/ring_coverage_solver_20261027.py','scripts/ring_coverage_solver_20261027.cpp',
            'scripts/ring_coverage_closeout_20261027.py','notes/RING_COVERAGE_SOLVER_20261027.md',
            'results/ring_coverage_solver_20261027/','notes/IDEAS.md','README.md','AGENTS.md','research-map.html'],
        qa_inputs=['AGENTS.md','README.md','notes/IDEAS.md','data/research-map.json',
            'scripts/build_research_map.py','scripts/check_artifact_budget.py','tests/test_research_map.cjs',
            'web/research-map.template.html','web/research-map.css','web/research-map.js'],
        geometry=dict(lengths=LENGTHS,pair_openings=PREFIX),agents=1,subagents=0,
        restrictions='Synthetic only; all writes/temp/cache repository-local; no Eye read/hash/fit, historical answer/private fixture, game/saves/login/install/download/contact/external research post, other-process intervention/settings/power or event logs. Commit/push requested.',
        gate_credit=0,clock=clock('Scope checkpoint')))


def equivalence():
    functions();clock('Before independent equivalence controls');rng=random.Random(SEED);rows=[]
    for j in range(32):
        lang=['en','fi'][j%2];a=27 if lang=='en' else 30
        k=single83(rng,a);pt=source(corpus(lang),rng);ct=physical(k,pt);rk=ring_key(k)
        v=simulate(rk,ct);rs=[rk['phi'][z] for z in k['read']]
        target=[[rs[b] for b in row] for row in pt]
        assert v['coverage']==1 and v['tokens']==target and encrypt_ring(rk,target)==ct
        # Check that moving the swap before the advance is detectably wrong.
        wrong=0
        for row,out in zip(target,ct):
            deck=[-1]*83
            for c,z in enumerate(rk['phi']):deck[z]=c
            for r,c in zip(row,out):
                wrong+=deck[r]!=c
                if rk['x'][r]>=0:
                    u,w=rk['x'][r],rk['y'][r];deck[u],deck[w]=deck[w],deck[u]
                deck=deck[-1:]+deck[:-1]
        rows.append(dict(id=j,language=lang,characters=sum(LENGTHS),coverage=v['coverage'],
            wrong_order_mismatches=wrong,active=sum(x[0]>=0 for x in k['transpositions'])))
    put(OUT/'EQUIVALENCE.json',dict(status='PASS',cases=len(rows),characters=len(rows)*sum(LENGTHS),rows=rows,
        derivation='Dnew(q)=Dold(S(T_b(q))). Thus old-slot card p moves to T_b(S^-1(p)). Choose phi(S^-1(p))=phi(p)+1 mod83. Ring card advances +1 and then swaps phi(u),phi(v). Read before both updates. Initial label c sits at phi(c); site phi(read_b) owns T_b. Bank independent on ring; additionally T_r(r+1) must stay outside bank. Residual rotation fixed by phi(0)=0.',
        partial_simulation='A miss counts zero and applies no swap; all cards still advance. No inferred letter or LM fallback.',
        clock=clock('Equivalence checkpoint')))
    print('32 full-size independent equivalence controls PASS')


def build():
    clock('Before ring native build');src=ROOT/'scripts/ring_coverage_solver_20261027.cpp';dest=GEN/'native/ring.exe'
    cmd=['clang++','-O3','-std=c++17','-Wall','-Wextra',str(src),'-o',str(dest)]
    r=subprocess.run(cmd,cwd=GEN/'tmp',capture_output=True,text=True)
    (GEN/'native/build.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
    put(OUT/'BUILD.json',dict(command=cmd,source=pin(src),binary=pin(dest),clock=clock('Build checkpoint')))


def generate(group,count=4):
    functions();clock('Before fresh generation '+group)
    rng=random.Random(SEED+dict(dev=100,plant=1000,null=2000,generic=3000)[group]);rows=[]
    for lang in ['en','fi']:
        c=corpus(lang);a=len(c['alphabet'])
        for j in range(count):
            stem=f'{group}_{lang}_{j}';truth=None
            if group=='null':ct=null(rng)
            else:
                pt=source(c,rng);k=key(rng,a) if group=='generic' else single83(rng,a)
                ct=physical(k,pt);rk=None if group=='generic' else ring_key(k)
                truth=dict(plaintext=pt,key=k,ring=rk)
                put(GEN/'truth'/f'{stem}.json',truth)
            assert pairs(ct)==PREFIX and list(map(len,ct))==LENGTHS
            assert all(all(x!=y for x,y in zip(s,s[1:])) for s in ct)
            packet=dict(ciphertext=ct,a=a,language=lang,lengths=LENGTHS)
            put(GEN/'inputs'/f'{stem}.json',packet);write_packet(GEN/'inputs'/f'{stem}.txt',ct)
            if rk:
                supplied(GEN/'inputs'/f'{stem}.full',rk)
                supplied(GEN/'inputs'/f'{stem}.a',dict(rk,x=[-1]*83,y=[-1]*83))
                # phi-only input deliberately omits both bank and swaps.
                (GEN/'inputs'/f'{stem}.phi').write_text(' '.join(map(str,rk['phi'])))
            rows.append(dict(id=stem,language=lang,packet=pin(GEN/'inputs'/f'{stem}.json')))
    put(OUT/f'INPUTS_{group}.json',dict(seed=SEED+dict(dev=100,plant=1000,null=2000,generic=3000)[group],rows=rows,
        clock=clock('Generation checkpoint '+group)))


def supplied(path,k):
    with Path(path).open('x') as f:f.write(' '.join(map(str,k['phi']+k['bank']+k['x']+k['y'])))


def best_bank(phi,ct,a):
    """Exact maximum weight size-A independent set on the 83-cycle; phi fixed."""
    h=[0.]*83
    for row in ct:
        for t,c in enumerate(row):h[(phi[c]+t)%83]+=1+4*math.exp(-t/25.)
    best=(-1,None)
    for first in [0,1]:
        states={(first,first):(h[0]*first,[first])}
        for z in range(1,83):
            nxt={}
            for (used,prev),(score,path) in states.items():
                for bit in [0,1]:
                    if used+bit>a or bit and (prev or z==82 and first):continue
                    key=(used+bit,bit);value=(score+h[z]*bit,path+[bit])
                    if key not in nxt or value[0]>nxt[key][0]:nxt[key]=value
            states=nxt
        for (used,prev),v in states.items():
            if used==a and v[0]>best[0]:best=v
    assert best[1] is not None
    return best[1]


def initialize(stem,mode):
    packet=read(GEN/'inputs'/f'{stem}.json');start=awake();steps=[]
    if mode=='b':
        phi=list(map(int,(GEN/'inputs'/f'{stem}.phi').read_text().split()))
        bank=best_bank(phi,packet['ciphertext'],packet['a']);method='Exact maximum weighted independent bank with supplied phi; weights1+4exp(-t/25).'
    elif mode=='c':
        borrow('scripts/progressive_decomposition_20261027.py',['exact'])
        phi=bank=None
        for horizon in [24,16,12,8,4,2]:
            short=dict(packet,ciphertext=[row[:horizon] for row in packet['ciphertext']])
            remain=max(.1,60-(awake()-start));v=exact(short,min(10.,remain),seed=445)
            steps.append(dict(horizon=horizon,status=v['status'],awake_seconds=v['awake_seconds']))
            if 'phi' in v:phi=v['phi'];bank=v['bank'];break
            if awake()-start>=60:break
        if phi is None:
            phi=list(range(83));bank=best_bank(phi,packet['ciphertext'],packet['a'])
        method='Pure-progressive exact one-hot phi/bank constraints on early reset positions; first feasible horizon24,16,12,8,4,2 at10s each/60s total. Identity phi plus exact weighted bank only if all cap. No truth/LM.'
    else:raise ValueError(mode)
    k=dict(phi=phi,bank=bank,x=[-1]*83,y=[-1]*83)
    supplied(GEN/'inputs'/f'{stem}.{mode}',k)
    return dict(id=stem,mode=mode,method=method,steps=steps,awake_seconds=awake()-start,output=pin(GEN/'inputs'/f'{stem}.{mode}'))


def init_batch(group,mode):
    clock('Before initialization '+group+'/'+mode);rows=[]
    # CP initialization is sequential: its native internal threads never overlap.
    for item in read(OUT/f'INPUTS_{group}.json')['rows']:
        rows.append(initialize(item['id'],mode));clock('Initialization checkpoint '+item['id']+'/'+mode)
    put(OUT/f'INITIALIZATION_{group}_{mode}.json',dict(rows=rows,clock=clock('Initialization batch checkpoint')))


def freeze():
    put(OUT/'PROTOCOL.json',dict(clock=clock('Freeze research methods before main plants'),seed=SEED,
        stage='Tier1 synthetic feasibility, not owner recovery gate; no actual-input command or authorization.',
        model='Single83cycle; half-active legal one-swap law from historical generator. Ring gauge spent on S; phi(0)=0 residual rotation. Emit, advance+1, then site-attached swap. Exactly27/30 pairwise nonadjacent readers; additionally T_r(r+1) outside bank.',
        source='4EN+4FI fresh historical exact opening-tree all-template char/.12 source draws; same two public books and frozen LM are development prior, not independent corpus validation.',
        coverage='Raw fraction of1027 observed labels located on bank under exact simulation. On a miss, count0, advance, and apply identity. No letter/name/language guess. Primary objective hits, tie sum of valid prefixes*1e-5 then -active*1e-8.',
        recovery='First-use greedy exhaustive identity/all legal swap pairs at each reader; up to8 exact coordinate-ascent sweeps until plateau or45% budget; remaining16-replica tempering T=.3*100^(i/15),4moves/replica/sweep, exchange every8sweeps, best/hot reset2048sweeps. All occurrences replayed. Stop early at100% coverage.',
        mutations='a:swaps only; b:20%legal read-bank moves/80%swaps; c:25%phi transpositions/20%read-bank/55%swaps. Swap mutations10%identity,60%one endpoint when active,30%new pair.',
        budgets=dict(a=600,b=600,c=600,initialization_c=60,naming=60,workers=4,measure='Awake elapsed under shared load; initialization separately reported; modest stopping overhead retained. Compilation/evaluation inside global14400awake cap.'),
        initialization_b='Phi fixed; exact size-A independent ring set maximizing sum(1+4exp(-t/25)) at implied no-swap positions. Swaps start identity.',
        initialization_c='Exact clean CP constraints on first24,16,12,8,4,2 positions,10s/horizon/60s total, first feasible; if all fail identity phi/weighted bank fallback. Swaps identity. Then refine all components under exact ring simulation.',
        rungs='All three stage1 supplied-component rungs measured. Stage2 naming only at physically complete coverage; incomplete cases necessarily fail exact text and receive no projected character credit. Stage3 c solver/initialization on8random no-double and8generic-multicycle controls if stage1 supplies a useful coverage score. No adaptation after main answers.',
        equivalence='A complete legal decoder must reencrypt every observed output and admit a bijective correspondence from recovered read sites to planted letters to count exact unnamed output-equivalence; unused swaps may differ. Full owner success still requires actual selected names recover all plaintext exactly.',
        naming='Ordinary bijective read-site substitution annealing on frozen4gram table; no crib/source matching;60s. Only exact physical tokens named; missing tokens never projected.',
        gate_draft='Only if c plus selected naming recovers>=3/4 exact plants separately EN/FI. Freeze draft only; never execute a gate or read/hash/fit Eyes in this run.',
        nulls='8no-double random tries and8generic legal multi-cycle S plants,4EN4FI each, identical lengths/all36opening lengths. Same c init and600s search. No histogram preservation. General nulls are outside the single-cycle model, not a universal family exclusion.',
        sealing='Each rung all8sealed before accuracy reveal. Explicit packet/component paths only; shared OS user, not security isolation. Development2/2 supplied-bank100%coverage but0/2exact unnamed output equivalence (2/3 token errors); coverage alone need not identify true tokens.',
        pins=[pin(ROOT/'scripts/ring_coverage_solver_20261027.cpp'),pin(GEN/'native/ring.exe'),pin(ROOT/'scripts/ring_coverage_solver_20261027.py')]))


def native(stem,mode,seconds,tag=None,initial=None):
    tag=tag or mode;packet=read(GEN/'inputs'/f'{stem}.json');op=GEN/'outputs'/f'{stem}.{tag}.json'
    if initial is None:initial=GEN/'inputs'/f'{stem}.{mode}' if mode in ['a','b','c'] else GEN/'inputs'/f'{stem}.full'
    cmd=[str(GEN/'native/ring.exe'),mode,str(GEN/'inputs'/f'{stem}.txt'),str(packet['a']),str(initial),
         str(seconds),str(SEED+sum(stem.encode())*1031),str(op)]
    assert not op.exists()
    with (GEN/'outputs'/f'{stem}.{tag}.log').open('x') as log:
        r=subprocess.run(cmd,cwd=GEN/'tmp',stdout=log,stderr=subprocess.STDOUT)
    assert r.returncode==0,(GEN/'outputs'/f'{stem}.{tag}.log').read_text()
    return dict(id=stem,output=pin(op))


def batch(group,mode,seconds,tag=None):
    tag=tag or mode;clock('Before batch '+group+'/'+tag);rows=read(OUT/f'INPUTS_{group}.json')['rows'];seals=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        fs={pool.submit(native,r['id'],mode,seconds,tag):r for r in rows}
        for future in concurrent.futures.as_completed(fs):
            v=future.result();v['clock']=clock('Sealed '+v['id']+'/'+tag);seals.append(v)
            put(OUT/'seals'/f"{v['id']}.{tag}.json",v)
            raw=read(ROOT/v['output']['path']);print(json.dumps(dict(id=v['id'],covered=raw['covered'],seconds=raw['awake_seconds'])),flush=True)
    put(OUT/f'SEALED_{group}_{tag}.json',dict(rows=seals,clock=clock('All outputs sealed '+group+'/'+tag)))


def evaluate(group,tag):
    functions();read(OUT/f'SEALED_{group}_{tag}.json');clock('Before evaluation '+group+'/'+tag);rows=[]
    for item in read(OUT/f'INPUTS_{group}.json')['rows']:
        stem=item['id'];v=read(GEN/'outputs'/f'{stem}.{tag}.json');ct=read(GEN/'inputs'/f'{stem}.json')['ciphertext']
        chk=simulate(v,ct);assert chk['covered']==v['covered'] and chk['tokens']==v['tokens']
        row=dict(id=stem,language=item['language'],coverage=chk['coverage'],covered=chk['covered'],
            awake_seconds=v['awake_seconds'],evaluations=v['evaluations'],first_misses=v['first_misses'],
            legal=ring_legal(v),complete_reencryption=chk['covered']==sum(LENGTHS) and encrypt_ring(v,chk['tokens'])==ct)
        if group not in ['null']:
            tr=read(GEN/'truth'/f'{stem}.json');rk=tr['ring']
            if rk:
                # Exact unnamed output equivalence is invariant under a bijection of sites.
                correspondence={};reverse={};equiv=True
                for tokens,pt in zip(chk['tokens'],tr['plaintext']):
                    for z,b in zip(tokens,pt):
                        if z<0 or z in correspondence and correspondence[z]!=b or b in reverse and reverse[b]!=z:equiv=False
                        correspondence[z]=b;reverse[b]=z
                row.update(exact_output_equivalence=equiv and row['complete_reencryption'],
                    true_ring_components=dict(phi=v['phi']==rk['phi'],bank=v['bank']==rk['bank'],
                        used_swaps=sum((v['x'][z],v['y'][z])==(rk['x'][z],rk['y'][z]) for z in range(83) if rk['bank'][z])),
                    oracle_named_correct=sum(z>=0 and rk['lambda_'][z]==b for ts,pt in zip(chk['tokens'],tr['plaintext']) for z,b in zip(ts,pt)))
        rows.append(row)
    put(OUT/f'RESULTS_{group}_{tag}.json',dict(rows=rows,clock=clock('Evaluation checkpoint '+group+'/'+tag)))
    print(json.dumps(rows))


def naming_build():
    clock('Before fixed naming adapter build');src=ROOT/'scripts/ring_coverage_naming_20261027.cpp';dest=GEN/'native/naming.exe'
    combined=GEN/'native/naming_combined.cpp'
    historical=(ROOT/'scripts/progressive_decomposition_20261027.cpp').read_text()
    combined.write_text(historical[:historical.index('int main(')]+src.read_text())
    cmd=['clang++','-O3','-std=c++17','-Wall','-Wextra','-I',str(ROOT/'scripts'),str(combined),'-o',str(dest)]
    v=subprocess.run(cmd,cwd=GEN/'tmp',capture_output=True,text=True)
    (GEN/'native/naming.build.log').write_text(v.stdout+v.stderr);assert v.returncode==0,v.stderr
    put(OUT/'NAMING_PROTOCOL.json',dict(command=cmd,source=pin(src),binary=pin(dest),
        historical_source=pin(ROOT/'scripts/progressive_decomposition_20261027.cpp'),
        method='Frozen historical ordinary bijective4gram substitution search on exact dynamic ring tokens. t=0 for these already decoded sites; no projection/no crib/no source match.60awake seconds;120000proposals/restart,T=max(.08,10*(1-step/120000)^2).',
        scope_addendum='Owned scripts/ring_coverage_naming_20261027.cpp; no additional data inputs. Adapter implements naming method already declared before main plant generation. No main accuracy revealed before this build.',
        clock=clock('Naming build checkpoint')))


def name_one(stem,tag):
    packet=read(GEN/'inputs'/f'{stem}.json');v=read(GEN/'outputs'/f'{stem}.{tag}.json')
    if v['covered']!=sum(LENGTHS):return dict(id=stem,skipped='Incomplete physical decode; exact plaintext impossible for fixed key.')
    functions();ip=GEN/'inputs'/f'{stem}.{tag}.tokens';write_packet(ip,v['tokens'])
    cp=GEN/'inputs'/f'{stem}.{tag}.naming';cp.write_text(' '.join(map(str,list(range(83))+v['bank'])))
    out=GEN/'outputs'/f'{stem}.{tag}.names.json';assert not out.exists()
    cmd=[str(GEN/'native/naming.exe'),str(ip),str(packet['a']),str(ROOT/f"results/lag83_and_progressive_form_20261027/generated/native/lm_{packet['language']}.f32"),str(cp),'60',str(SEED+sum(stem.encode())*1049),str(out)]
    with (GEN/'outputs'/f'{stem}.{tag}.names.log').open('x') as log:
        r=subprocess.run(cmd,cwd=GEN/'tmp',stdout=log,stderr=subprocess.STDOUT)
    assert r.returncode==0,(GEN/'outputs'/f'{stem}.{tag}.names.log').read_text()
    return dict(id=stem,output=pin(out))


def naming(group,tag):
    read(OUT/f'SEALED_{group}_{tag}.json');clock('Before naming '+group+'/'+tag);seals=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        fs=[pool.submit(name_one,row['id'],tag) for row in read(OUT/f'INPUTS_{group}.json')['rows']]
        for future in concurrent.futures.as_completed(fs):
            row=future.result();row['clock']=clock('Naming checkpoint '+row['id']+'/'+tag);seals.append(row)
    put(OUT/f'SEALED_NAMES_{group}_{tag}.json',dict(rows=seals,clock=clock('All names sealed '+group+'/'+tag)))


def naming_evaluate(group,tag):
    functions();seals=read(OUT/f'SEALED_NAMES_{group}_{tag}.json')['rows'];rows=[]
    for row in seals:
        stem=row['id'];r=dict(id=stem,exact_plaintext=False)
        if 'output' in row:
            v=read(ROOT/row['output']['path']);tr=read(GEN/'truth'/f'{stem}.json')
            k=read(GEN/'outputs'/f'{stem}.{tag}.json');packet=read(GEN/'inputs'/f'{stem}.json')
            assert v['missing']==0 and v['raw']==v['projected']
            text=v['raw'];reverse={b:z for z,b in enumerate(v['mapping']) if b>=0}
            assert encrypt_ring(k,[[reverse[b] for b in s] for s in text])==packet['ciphertext']
            r.update(exact_plaintext=text==tr['plaintext'],correct=sum(a==b for p,q in zip(text,tr['plaintext']) for a,b in zip(p,q)),awake_seconds=v['awake_seconds'],language_score=v['score'],valid_reencryption=True)
        else:r.update(skipped=row['skipped'],correct=None)
        rows.append(r)
    put(OUT/f'PLAINTEXT_{group}_{tag}.json',dict(rows=rows,clock=clock('Naming evaluation checkpoint '+group+'/'+tag)))
    print(json.dumps(rows))


def pipeline():
    """Continue only this run's declared sequence; never rerun sealed outputs."""
    clock('Before stage1 continuation')
    last=awake()
    while not (OUT/'SEALED_plant_a.json').exists():
        time.sleep(1)
        if awake()-last>=30:
            print(json.dumps(clock('Awaiting own stage1a seal')),flush=True);last=awake()
    for tag in ['a','b','c']:
        if not (OUT/f'SEALED_plant_{tag}.json').exists():batch('plant',tag,600)
        if not (OUT/f'RESULTS_plant_{tag}.json').exists():evaluate('plant',tag)
    clock('Stage1 checkpoint before stage2')
    for tag in ['a','b','c']:
        naming('plant',tag);naming_evaluate('plant',tag)
    clock('Stage2 checkpoint before matched controls')
    for group in ['null','generic']:
        generate(group);init_batch(group,'c');batch(group,'c',600)
    # Both comparison cohorts finish and are sealed before either reveal.
    for group in ['null','generic']:evaluate(group,'c')
    print(json.dumps(clock('Stage3 checkpoint; frozen gate draft prerequisite audit next')),flush=True)


def generate_controls(group):
    """Correct the null-only uninitialized rk path; preserve any partial packet."""
    assert group in ['null','generic'];functions();clock('Before corrected control generation '+group)
    rng=random.Random(SEED+dict(null=2000,generic=3000)[group]);rows=[]
    for lang in ['en','fi']:
        c=corpus(lang);a=len(c['alphabet'])
        for j in range(4):
            stem=f'{group}_{lang}_{j}'
            if group=='null':ct=null(rng)
            else:
                pt=source(c,rng);k=key(rng,a);ct=physical(k,pt)
                assert max(cycle_lengths(k['S']).values())<83,'Generic control draw must be multi-cycle; do not silently replace it'
                truth=dict(plaintext=pt,key=k,ring=None);tp=GEN/'truth'/f'{stem}.json'
                if tp.exists():assert read(tp)==truth
                else:put(tp,truth)
            assert pairs(ct)==PREFIX and list(map(len,ct))==LENGTHS
            assert all(all(x!=y for x,y in zip(s,s[1:])) for s in ct)
            packet=dict(ciphertext=ct,a=a,language=lang,lengths=LENGTHS);ip=GEN/'inputs'/f'{stem}.json'
            if ip.exists():assert read(ip)==packet
            else:put(ip,packet)
            txt=GEN/'inputs'/f'{stem}.txt'
            if not txt.exists():write_packet(txt,ct)
            else:
                # Validate the preserved partial packet's full native framing.
                words=list(map(int,txt.read_text().split()));assert words[:2]==[83,9];at=2
                for row,cut in zip(ct,CRIBS):
                    assert words[at:at+2]==[len(row),cut+1];at+=2
                    assert words[at:at+len(row)]==row;at+=len(row)
                assert at==len(words)
            rows.append(dict(id=stem,language=lang,packet=pin(ip)))
    put(OUT/f'INPUTS_{group}.json',dict(seed=SEED+dict(null=2000,generic=3000)[group],rows=rows,
        clock=clock('Corrected control generation checkpoint '+group)))


def controls():
    clock('Resume declared stage3 after null-only generator correction')
    for group in ['null','generic']:
        generate_controls(group);init_batch(group,'c');batch(group,'c',600)
    for group in ['null','generic']:evaluate(group,'c')
    print(json.dumps(clock('Stage3 checkpoint after both control cohorts sealed')),flush=True)


if __name__=='__main__':
    mode=sys.argv[1];args=sys.argv[2:]
    if mode in ['setup','equivalence','build','freeze','naming_build','pipeline','controls']:globals()[mode]()
    elif mode=='generate':generate(args[0],int(args[1]) if len(args)>1 else 4)
    elif mode=='native':print(native(args[0],args[1],float(args[2]),args[3] if len(args)>3 else None))
    elif mode=='batch':batch(args[0],args[1],float(args[2]),args[3] if len(args)>3 else None)
    elif mode=='evaluate':evaluate(*args)
    elif mode=='initialize':init_batch(*args)
    elif mode=='naming':naming(*args)
    elif mode=='naming_evaluate':naming_evaluate(*args)
    elif mode=='clock':print(json.dumps(clock(' '.join(args))))
    else:raise ValueError(mode)
