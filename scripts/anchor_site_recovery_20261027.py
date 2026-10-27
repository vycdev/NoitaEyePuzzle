"""Synthetic-only reader-anchored ring recovery; owned side/anchor outputs."""
import atexit
import ctypes
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/anchor_site_recovery_20261027'
GEN = OUT / 'generated'
START = '2026-10-27T20:26:00+00:00'
CAP = 14400
for p in [GEN / 'tmp', GEN / 'pip-cache']:
    p.mkdir(parents=True, exist_ok=True)
os.environ.update(TEMP=str(GEN/'tmp'), TMP=str(GEN/'tmp'),
                  PIP_CACHE_DIR=str(GEN/'pip-cache'), PYTHONDONTWRITEBYTECODE='1',
                  OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
                  NODE_OPTIONS='--v8-pool-size=1')

def awake():
    v = ctypes.c_ulonglong()
    assert ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(v))
    return v.value / 1e7

def read(p):
    return json.loads(Path(p).read_bytes())

def put(p, v):
    with Path(p).open('x', encoding='utf8', newline='\n') as f:
        json.dump(v, f, separators=(',', ':'))
        f.write('\n')

def pin(p):
    p = Path(p)
    b = p.read_bytes()
    return dict(path=str(p), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

def clock(stage):
    a = awake()
    p = OUT/'CLOCK.jsonl'
    if p.exists():
        first = json.loads(p.read_text().splitlines()[0])
        used = first['initial_seconds'] + a - first['awake']
    else:
        first = None
        used = time.time()-datetime.fromisoformat(START).timestamp()
    row = dict(stage=stage, utc=datetime.now(timezone.utc).isoformat(), awake=a,
               initial_seconds=used if first is None else first['initial_seconds'],
               used_seconds=used, remaining_seconds=CAP-used)
    with p.open('a') as f:
        f.write(json.dumps(row)+'\n')
    assert used < CAP, 'four-hour measured awake cap'
    return row

def wake():
    assert ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    atexit.register(lambda: ctypes.windll.kernel32.SetThreadExecutionState(0x80000000))

def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    assert p.returncode == 0, (args, p.stdout[-4000:], p.stderr[-4000:])
    return p.stdout

def setup():
    stamp = clock('Initial scope; before stage 1')
    shared = ['AGENTS.md', 'README.md', 'notes/IDEAS.md', 'data/research-map.json', 'research-map.html']
    inputs = ['notes/FAMILY_DISCRIMINATION_20261027.md', 'scripts/family_discrimination_20261027.cjs',
              'scripts/related_text_models_20261025.cjs', 'scripts/near_class_hybrid_20261025.cjs']
    main = Path('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle')
    corpora = [main/f'results/near_class_replication_20261025/generated/CORPUS_{l}.json' for l in ['en','fi']]
    put(OUT/'SCOPE.json', dict(start=START, cap_awake_seconds=CAP,
        branch=run(['git','branch','--show-current']).strip(), baseline=run(['git','rev-parse','HEAD']).strip(),
        owned=['scripts/anchor_site*20261027*', 'notes/ANCHOR_SITE_RECOVERY_20261027.md',
               'notes/pending/anchor_IDEAS_ROWS.md', 'results/anchor_site_recovery_20261027/'],
        inputs=[pin(ROOT/p) for p in inputs]+[pin(p) for p in corpora],
        shared_preservation=[pin(ROOT/p) for p in shared], workers_max=8, subagents=0,
        restrictions='Synthetic only; exact main corpus reads; no Eye input read/hash/fit, private fixture, historical answers, game, saves, login, download, installation, contact, external posting, unrelated process changes, persistent settings or power/event logs. Only this worktree writes; shared files preserved; push only side/anchor.', clock=stamp))
    print(json.dumps(stamp))

def repeat_votes(pt, ct, reads, n=83):
    votes = [Counter() for _ in reads]
    bank = set(reads)
    for plain, cipher in zip(pt, ct):
        last = {}
        for t, (a, c) in enumerate(zip(plain, cipher)):
            if c in last:
                s, b = last[c]
                z = (reads[a]-(t-s-1)) % n
                if z not in bank and z != (reads[b]+1)%n:
                    votes[b][z] += 1
            last[c] = (t, a)
    choices = [sorted((z for z in range(n) if z not in bank and z != (reads[a]+1)%n),
                      key=lambda z: (-votes[a][z], z)) for a in range(len(reads))]
    return choices, votes

def infer_deck(pt, ct, reads, dest, n=83):
    # d contains initial-slot names, never any planted card identity.
    label_at = [-1]*n
    phi = [-1]*n
    good = bad = 0
    for plain, cipher in zip(pt, ct):
        d = list(range(n))
        for a, c in zip(plain, cipher):
            q = d[reads[a]]
            if phi[c] < 0 and label_at[q] < 0:
                phi[c] = q
                label_at[q] = c
            if phi[c] == q:
                good += 1
            else:
                bad += 1
            d = d[-1:]+d[:-1]
            x, z = (reads[a]+1)%n, dest[a]
            d[x], d[z] = d[z], d[x]
    unseen = iter(p for p in range(n) if label_at[p] < 0)
    phi = [next(unseen) if p < 0 else p for p in phi]
    return dict(phi=phi, good=good, bad=bad)

def vote_diagnostic(batch):
    clock('Before stage 2 voting development')
    rows=[]
    for p in read(GEN/f'plants_{batch}.json'):
        k=p['key']; choices,votes=repeat_votes(p['plaintext'],p['ciphertext'],k['read'])
        z=[x[0] for x in choices]
        d=infer_deck(p['plaintext'],p['ciphertext'],k['read'],z)
        rows.append(dict(id=p['id'],language=p['language'],modal_dest_correct=sum(a==b for a,b in zip(z,k['dest'])),
                         letter_count=len(z), bad=d['bad'], true_ranks=[x.index(t) for x,t in zip(choices,k['dest'])],
                         top_votes=[[(v,votes[a][v]) for v in x[:5]] for a,x in enumerate(choices)]))
    put(OUT/f'VOTE_DEVELOPMENT_{batch}.json',dict(rows=rows,clock=clock('Stage 2 development voting checkpoint')))
    print(json.dumps([{k:v for k,v in r.items() if k!='top_votes'} for r in rows]))

def native_input(p, path, reads):
    with path.open('x') as f:
        f.write(f"{len(reads)} 9\n"+' '.join(map(str,reads))+'\n')
        for pt,ct in zip(p['plaintext'],p['ciphertext']):
            f.write(str(len(pt))+'\n'+' '.join(map(str,pt))+'\n'+' '.join(map(str,ct))+'\n')

def build():
    clock('Before native physical repair build')
    r=run(['clang++','-O3','-std=c++17','-Wall','-Wextra',str(ROOT/'scripts/anchor_site_recovery_20261027.cpp'),'-o',str(GEN/'recover.exe')])
    print(r)
    print(json.dumps(clock('Native build checkpoint')))

def repair(batch,seconds,unknown=False,version=1):
    mode='unknown' if unknown else 'known'
    clock(f'Before {mode}-read stage 2 batch {batch}')
    rows=[]
    for p in read(GEN/f'plants_{batch}.json'):
        ip=GEN/f'{mode}_{batch}_{p["id"]}.txt';op=GEN/f'{mode}_{batch}_{p["id"]}.json'
        native_input(p,ip,[-1]*len(p['alphabet']) if unknown else p['key']['read'])
        exe=GEN/('recover.exe' if version==1 else 'recover_v2.exe')
        log=run([str(exe),str(ip),str(op),str(seconds),str(202610272026+batch*1000+p['id'])]+(['unknown'] if unknown else []))
        r=read(op)
        rows.append(dict(id=p['id'],language=p['language'],**r))
        print(json.dumps({k:v for k,v in rows[-1].items() if k not in ['read','dest','phi']}),flush=True)
    put(OUT/f'{mode.upper()}_READS_{batch}.json',dict(rows=rows,clock=clock(f'{mode}-read stage 2 batch {batch} checkpoint')))

def ring_legal(k):
    r,z,phi=k['read'],k['dest'],k['phi']
    return (sorted(phi)==list(range(83)) and len(set(r))==len(r) and
            all((x+1)%83 not in r for x in r) and
            all(v not in r and v!=(x+1)%83 for x,v in zip(r,z)))

def encrypt(k,pt):
    assert ring_legal(k)
    ans=[]
    for row in pt:
        d=[-1]*83
        for c,x in enumerate(k['phi']):d[x]=c
        out=[]
        for a in row:
            out.append(d[k['read'][a]])
            d=d[-1:]+d[:-1]
            x,z=(k['read'][a]+1)%83,k['dest'][a]
            d[x],d[z]=d[z],d[x]
        ans.append(out)
    return ans

def decrypt(k,ct):
    assert ring_legal(k)
    ans=[]
    for row in ct:
        d=[-1]*83
        for c,x in enumerate(k['phi']):d[x]=c
        out=[]
        for c in row:
            x=d.index(c)
            if x not in k['read']:return None
            a=k['read'].index(x);out.append(a)
            d=d[-1:]+d[:-1]
            x,z=(x+1)%83,k['dest'][a]
            d[x],d[z]=d[z],d[x]
        ans.append(out)
    return ans

def declare_stage2():
    assert read(OUT/'STAGE1.json')['characters']==32864
    put(OUT/'STAGE2_PROTOCOL.json',dict(clock=clock('Before fresh stage 2 plants'),batch=3,count=8,
        languages='Alternating 4 EN / 4 FI',source='Unchanged all-template character edits .12 and exact nine lengths/opening tree; fresh source and key seeds in owned JS.',
        model='cycle83_anchor_site; independent read bank; destinations outside bank, not read+1; coincident destinations allowed',
        supplied_reads_seconds=5,nothing_supplied_seconds=120,
        selection='Repeat-gap modal votes then coordinate ascent/random destination restarts using first-sighting initial-slot consistency. Unknown reads: 1000 robust bipartite gap-coordinate starts within5s, legal-bank packing, select by physical consistency, then same physical repair including read moves/swaps. No language score.',
        success='All1027 characters in all9 bodies decrypt to supplied plaintext and exactly re-encrypt; legal key. Key entries need not equal unobserved planted entries.',
        previous_development='Batch2 eight plants, same source law; not counted as fresh validation',
        sources=[pin(ROOT/f'scripts/anchor_site_recovery_20261027{x}') for x in ['.py','.cjs','.cpp']],binary=pin(GEN/'recover.exe')))

def preserve_stage2():
    for r in read(OUT/'STAGE2_PROTOCOL.json')['sources']:
        p=Path(r['path']);b=p.read_bytes()
        if hashlib.sha256(b).hexdigest()!=r['sha256'] and p.suffix=='.py':
            text=b.decode('utf8')
            # Later orchestration-only helpers were added after the freeze.
            text=text[:text.index('\ndef preserve_stage2():')]+text[text.index('\ndef audit_stage2(batch):'):]
            text=text[:text.index('\ndef ident(batch):')]+text[text.index("\nif __name__ == '__main__':"):]
            text=text.replace("    elif sys.argv[1] == 'ident': ident(int(sys.argv[2]))\n",'')
            text=text.replace("    elif sys.argv[1] == 'preserve2': preserve_stage2()\n",'')
            b=text.encode('utf8')
        assert hashlib.sha256(b).hexdigest()==r['sha256'],p
        (GEN/f'stage2_frozen{p.suffix}').write_bytes(b)
    print('Frozen stage2 source bytes preserved')

def declare_revision():
    assert read(OUT/'STAGE2_AUDIT_3.json')['modes']['UNKNOWN']['exact']==7
    files=[]
    for suffix in ['.py','.cpp','.cjs']:
        p=ROOT/f'scripts/anchor_site_recovery_20261027{suffix}'
        q=GEN/f'stage2_revision_frozen{suffix}';q.write_bytes(p.read_bytes());files.append(pin(q))
    put(OUT/'STAGE2_REVISION_PROTOCOL.json',dict(clock=clock('Before revised fresh stage2 plants'),batch=4,count=8,
        supplied_reads_seconds=5,nothing_supplied_seconds=120,previous_batch=3,previous_unknown_success=7,
        change='Unknown-key restarts also relocate1..4 read sites while preserving an independent bank and jointly repairing any destinations made illegal; model, source, consistency score and selection unchanged.',
        success='Legal key reproduces every ciphertext and recovers every supplied plaintext character; no original-key identity requirement.',
        development='Old batch3 case0, post-answer development; its retry is not validation.',
        frozen_sources=files,binary=pin(GEN/'recover_v2.exe')))

def audit_stage2(batch):
    # Seal all selected outputs before answer comparison.
    files=[OUT/f'{m}_READS_{batch}.json' for m in ['KNOWN','UNKNOWN']]
    put(OUT/f'STAGE2_SEAL_{batch}.json',dict(files=[pin(p) for p in files],clock=clock('Stage2 outputs sealed before key/plaintext evaluation')))
    plants=read(GEN/f'plants_{batch}.json');modes={}
    for mode in ['KNOWN','UNKNOWN']:
        rows=[]
        for p,r in zip(plants,read(OUT/f'{mode}_READS_{batch}.json')['rows']):
            sat=r['status']=='SAT'
            if sat:
                assert ring_legal(r)
                assert encrypt(r,p['plaintext'])==p['ciphertext']
                assert decrypt(r,p['ciphertext'])==p['plaintext']
            rows.append(dict(id=p['id'],language=p['language'],exact_plaintext=sat,exact_physical_replay=sat,
                seconds=r['seconds'],evaluations=r['evaluations'],
                destination_entries_equal=sum(a==b for a,b in zip(r['dest'],p['key']['dest'])) if mode=='KNOWN' else None,
                original_key_required=False))
        modes[mode]=dict(exact=sum(r['exact_plaintext'] for r in rows),cases=len(rows),rows=rows)
    put(OUT/f'STAGE2_AUDIT_{batch}.json',dict(modes=modes,clock=clock('Stage2 physical and deterministic decryption checkpoint')))
    print(json.dumps(modes))

def declare_portable():
    paths=['scripts/anchor_site_known_20261027.cjs','scripts/anchor_site_recovery_20261027.cjs',
           'scripts/anchor_site_recovery_20261027.py']
    sources=[]
    for i,p in enumerate(paths):
        q=GEN/f'portable_stage2_frozen_{i}{Path(p).suffix}';q.write_bytes((ROOT/p).read_bytes());sources.append(pin(q))
    put(OUT/'PORTABLE_STAGE2_PROTOCOL.json',dict(clock=clock('Before portable fresh stage2 plants'),batch=5,count=8,
        supplied_reads_seconds=5,nothing_supplied_seconds=180,workers=4,
        success='Legal complete physical replay of all1027 ciphertext characters and deterministic recovery of all supplied plaintext characters.',
        changes='Portable JS version of consistency solver,300 coordinate starts within15wall seconds, read-bank plus destination restarts, same legal model. Wall time caps conservatively bound awake time.',
        old_result='Batch3:8/8 supplied read,7/8 nothing supplied. Old case0 retry used for development only. Batch4 generation interrupted before protocol freeze/native execution and receives no validation credit.',
        security='Windows blocked revised native binary with WinError225 as potentially unwanted software. No security settings, exceptions or logs accessed. Portable script used instead; blocked executable left untouched.',
        sources=sources))

def portable(batch,seconds,unknown):
    mode='unknown' if unknown else 'known';clock(f'Before portable {mode} stage2 batch{batch}');wake()
    plants=read(GEN/f'plants_{batch}.json')
    def one(p):
        ip=GEN/f'portable_{mode}_{batch}_{p["id"]}.json';op=GEN/f'portable_{mode}_{batch}_{p["id"]}_out.json'
        data=dict(A=len(p['alphabet']),plaintext=p['plaintext'],ciphertext=p['ciphertext'])
        if not unknown:data['read']=p['key']['read']
        put(ip,data)
        run(['node',str(ROOT/'scripts/anchor_site_known_20261027.cjs'),str(ip),str(op),str(seconds),
             str(202610272026+batch*1000+p['id'])]+(['unknown'] if unknown else []))
        return dict(id=p['id'],language=p['language'],**read(op))
    rows=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(one,p) for p in plants]):
            r=f.result();rows.append(r);print(json.dumps({k:v for k,v in r.items() if k not in ['read','dest','phi']}),flush=True)
    rows.sort(key=lambda r:r['id'])
    put(OUT/f'{mode.upper()}_READS_{batch}.json',dict(rows=rows,clock=clock(f'Portable {mode} stage2 checkpoint')))

def portable_ident(batch):
    assert all(m['exact']==8 for m in read(OUT/f'STAGE2_AUDIT_{batch}.json')['modes'].values())
    clock('Before stage3 portable exact search')
    op=GEN/f'ident_portable_{batch}.json'
    run(['node',str(ROOT/'scripts/anchor_site_identifiability_20261027.cjs'),str(GEN/f'plants_{batch}.json'),str(op)])
    plants=read(GEN/f'plants_{batch}.json');rows=read(op)['rows']
    for p,r in zip(plants,rows):
        if r['witness']:
            w=r['witness'];pt=decrypt(w,p['ciphertext']);assert pt is not None and encrypt(w,pt)==p['ciphertext']
            assert sum(a!=b for x,y in zip(pt,p['plaintext']) for a,b in zip(x,y))==r['max_nonglobal_changed']
        r['witness_sha256']=hashlib.sha256(json.dumps(r.pop('witness'),sort_keys=True).encode()).hexdigest()
    put(OUT/'STAGE3.json',dict(rows=rows,witnesses=pin(op),
        scope='Exhaustive legal single-destination moves, single-read moves, destination exchanges and initial-deck transpositions, plus exact constructive cyclic reindexing of all letter names. No global uniqueness claim from local absence.',
        clock=clock('Stage3 exact search and independent witness replay checkpoint')))
    print(json.dumps(rows))

def cipher_controls():
    assert (OUT/'STAGE3.json').exists()
    clock('Before stage4 physical and naming development controls');wake()
    plants=read(GEN/'plants_2.json');rows=[]
    for p in plants:
        ip=GEN/f'cipher_check_{p["id"]}.json';op=GEN/f'cipher_check_{p["id"]}_out.json'
        put(ip,dict(A=len(p['alphabet']),ciphertext=p['ciphertext'],key=p['key']))
        run(['node',str(ROOT/'scripts/anchor_site_cipher_20261027.cjs'),str(ip),str(op),'0',str(202610272026+p['id']),'check'])
        r=read(op);assert r['covered']==1027
        expected=[[p['key']['read'][a] for a in row] for row in p['plaintext']]
        assert r['tokens']==expected
        rows.append(dict(id=p['id'],language=p['language'],covered=r['covered'],clean_gap_checks=r['clean']))
    put(OUT/'CIPHER_PHYSICAL_CONTROLS.json',dict(rows=rows,clock=clock('Cipher physical controls checkpoint')))
    def one(p):
        ip=GEN/f'cipher_dev_{p["id"]}.json';op=GEN/f'cipher_dev_{p["id"]}_out.json'
        put(ip,dict(A=len(p['alphabet']),ciphertext=p['ciphertext']))
        run(['node',str(ROOT/'scripts/anchor_site_cipher_20261027.cjs'),str(ip),str(op),'30',str(202610272026+p['id'])])
        r=read(op);return dict(id=p['id'],language=p['language'],covered=r['covered'],seconds=r['seconds'],evaluations=r['evaluations'])
    rows=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(one,p) for p in plants[:4]]):
            r=f.result();rows.append(r);print(json.dumps(r),flush=True)
    put(OUT/'CIPHER_DEVELOPMENT.json',dict(rows=rows,clock=clock('Cipher development checkpoint')))

def naming_controls():
    clock('Before source-only ngram tables and supplied-key naming controls');wake()
    main=Path('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle')
    for lang in ['en','fi']:
        corpus=main/f'results/near_class_replication_20261025/generated/CORPUS_{lang}.json'
        run(['node',str(ROOT/'scripts/anchor_site_naming_20261027.cjs'),'table',str(corpus),str(GEN/f'lm_{lang}.f32'),str(GEN/f'lm_{lang}.json')])
    plants=read(GEN/'plants_2.json')
    def one(p):
        lang=p['language'];ip=GEN/f'cipher_check_{p["id"]}_out.json';op=GEN/f'naming_control_{p["id"]}.json'
        run(['node',str(ROOT/'scripts/anchor_site_naming_20261027.cjs'),str(ip),str(GEN/f'lm_{lang}.json'),str(GEN/f'lm_{lang}.f32'),str(op),'10',str(202610272026+p['id'])])
        return dict(id=p['id'],language=lang,output=pin(op))
    outputs=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(one,p) for p in plants]):outputs.append(f.result())
    put(OUT/'NAMING_CONTROL_SEAL.json',dict(outputs=outputs,clock=clock('Supplied-key naming outputs sealed')))
    rows=[]
    for p in plants:
        r=read(GEN/f'naming_control_{p["id"]}.json')
        correct=sum(a==b for x,y in zip(r['plaintext'],p['plaintext']) for a,b in zip(x,y))
        rows.append(dict(id=p['id'],language=p['language'],exact=correct==1027,correct=correct,characters=1027,seconds=r['seconds']))
    put(OUT/'NAMING_CONTROLS.json',dict(rows=rows,tables=[pin(GEN/f'lm_{l}.f32') for l in ['en','fi']],clock=clock('Supplied-key naming evaluation checkpoint')))
    print(json.dumps(rows))

def partial_replay(k,ct):
    assert ring_legal(k)
    tokens=[];covered=0
    for row in ct:
        d=[-1]*83
        for c,x in enumerate(k['phi']):d[x]=c
        text=[]
        for c in row:
            r=d.index(c)
            a=k['read'].index(r) if r in k['read'] else -1
            text.append(r if a>=0 else -1);covered+=a>=0
            d=d[-1:]+d[:-1]
            if a>=0:
                x,z=(r+1)%83,k['dest'][a];d[x],d[z]=d[z],d[x]
        tokens.append(text)
    return dict(covered=covered,tokens=tokens)

def declare_cipher():
    assert all(m['exact']==8 for m in read(OUT/'STAGE2_AUDIT_5.json')['modes'].values())
    assert len(read(OUT/'STAGE3.json')['rows'])==8
    paths=['scripts/anchor_site_cipher_20261027.cjs','scripts/anchor_site_naming_20261027.cjs',
           'scripts/anchor_site_recovery_20261027.cjs','scripts/anchor_site_recovery_20261027.py']
    frozen=[]
    for i,p in enumerate(paths):
        q=GEN/f'cipher_frozen_{i}{Path(p).suffix}';q.write_bytes((ROOT/p).read_bytes());frozen.append(pin(q))
    put(OUT/'CIPHER_PROTOCOL.json',dict(clock=clock('Stage4 source/settings frozen before all fresh ciphertexts'),batch=6,
        cases_per_family=8,languages='4EN+4FI, alternating',families=['anchor','no_double','generic_anchor','free_cycle'],
        source='Same fixed familyfit cell25 source law, nine body lengths and exact36-pair opening tree. Source paired by case across encoded families. Independent fresh keys; random no-double null conditioned on openings only.',
        controls='generic_anchor uses generic legal common shuffle with same fixed reader-anchored destinations; free_cycle uses single83-cycle plus a free all-active per-letter swap (cycle83_swap1_100). Both same legal read/source priors as familyfit.',
        solver='Unknown ring label permutation, independent A-site read bank and fixed per-read destinations outside bank and unequal to read+1. Exact emit/rotate/swap trajectories; an uncovered output gets no invented token and identity auxiliary action. Raw coverage primary, reset-prefix and clean-gap counts tiny tie breaks. Eight temperature replicas .4..20, greedy destination initialization, phi swaps/destination moves/legal bank relocation, replica exchange, bounded greedy refinements.',
        physical_wall_seconds=180,naming_wall_seconds=10,workers=4,
        naming='Only after1027/1027 physical coverage. Ordinary substitution via corpus fourgram log(count+.05), frequency start and annealed letter swaps. Source tables fixed before generation; language known from cohort, no planted letters/openings given.',
        selection='Maximum fixed physical score; full trajectories then fixed ngram naming. No answer-driven choice. Incomplete trajectories abstain; no projected language text.',
        success='Exact all1027 planted plaintext characters and exact re-encryption using one legal key across9 resets. Unnamed equivalence reported separately. Every selected key/trajectory independently replayed in explicit moving-deck Python.',
        null_success='Report complete physical outputs, named outputs and any readable text among all such outputs. No posthoc coverage or language threshold; an abstaining plant pipeline does not establish useful null separation.',
        seal='Hash all32selected outputs before evaluation. Solver inputs expose only A and ciphertext. Evaluator/solver have no OS permission isolation, so this is automated answer-sealed evaluation, not a formal blind recovery gate.',
        gate_readiness='Only if >=3/4 exact in each language with clean controls; write/freeze protocol only, never run it in this task.',
        frozen_sources=frozen,tables=[pin(GEN/f'lm_{l}.{x}') for l in ['en','fi'] for x in ['f32','json']]))

def cipher_queue():
    protocol=read(OUT/'CIPHER_PROTOCOL.json');batch=protocol['batch'];clock('Before fresh ciphertext-only queue');wake()
    inputs=read(OUT/f'CIPHER_INPUTS_{batch}.json')
    def one(p):
        ip=Path(p['path']);op=GEN/f'{p["stem"]}_selected.json'
        run(['node',str(ROOT/'scripts/anchor_site_cipher_20261027.cjs'),str(ip),str(op),str(protocol['physical_wall_seconds']),str(202610272026+600000+p['id']*109)])
        r=read(op);named=None
        if r['covered']==1027:
            lang=p['language'];np=GEN/f'{p["stem"]}_named.json'
            run(['node',str(ROOT/'scripts/anchor_site_naming_20261027.cjs'),str(op),str(GEN/f'lm_{lang}.json'),str(GEN/f'lm_{lang}.f32'),str(np),str(protocol['naming_wall_seconds']),str(202610272026+700000+p['id']*113)])
            named=pin(np)
        return dict(**p,output=pin(op),named=named,covered=r['covered'],seconds=r['seconds'],evaluations=r['evaluations'])
    rows=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(one,p) for p in inputs]):
            r=f.result();rows.append(r);print(json.dumps({k:v for k,v in r.items() if k not in ['path','output','named']}),flush=True)
            clock('Cipher case checkpoint '+r['stem'])
    put(OUT/'CIPHER_SEAL.json',dict(rows=rows,clock=clock('All32ciphertext-only outputs sealed before answer evaluation')))

def cipher_audit():
    clock('Before sealed ciphertext-only evaluation')
    seal=read(OUT/'CIPHER_SEAL.json');truth={p['stem']:p for p in read(GEN/'cipher_truth_6.json')};rows=[]
    assert len(seal['rows'])==32 and len({r['stem'] for r in seal['rows']})==32
    for s in sorted(seal['rows'],key=lambda r:(r['family'],r['id'])):
        output=Path(s['output']['path']);assert pin(output)==s['output']
        r=read(output);data=read(s['path']);p=truth[s['stem']]
        replay=partial_replay(r,data['ciphertext'])
        assert replay['covered']==r['covered'] and replay['tokens']==r['tokens']
        full=r['covered']==1027;exact=False;unnamed=False;correct=None;named=False
        if full:
            assert s['named'] is not None
            nr=read(s['named']['path']);assert pin(s['named']['path'])==s['named'];named=True
            nk=dict(read=[-1]*data['A'],dest=[-1]*data['A'],phi=r['phi'])
            for i,site in enumerate(nr['sites']):
                a=nr['map'][i];nk['read'][a]=site;nk['dest'][a]=r['dest'][r['read'].index(site)]
            assert encrypt(nk,nr['plaintext'])==data['ciphertext']
            assert decrypt(nk,data['ciphertext'])==nr['plaintext']
            if p['plaintext'] is not None:
                correct=sum(a==b for x,y in zip(nr['plaintext'],p['plaintext']) for a,b in zip(x,y));exact=correct==1027
                forward={};back={};unnamed=True
                for expected,tokens in zip(p['plaintext'],r['tokens']):
                    for a,b in zip(expected,tokens):
                        if (a in forward and forward[a]!=b) or (b in back and back[b]!=a):unnamed=False
                        forward[a]=b;back[b]=a
        rows.append(dict(stem=s['stem'],id=s['id'],family=s['family'],language=s['language'],
            physical_full=full,exact_unnamed=unnamed,exact_plaintext=exact,named_output=named,correct_if_valid=correct,
            covered=r['covered'],characters=1027,coverage=r['covered']/1027,seconds=r['seconds'],evaluations=r['evaluations'],
            first_misses=r['first_misses'],independent_replay=True))
    families={}
    for f in ['anchor','no_double','generic_anchor','free_cycle']:
        rr=[r for r in rows if r['family']==f]
        families[f]=dict(cases=len(rr),full=sum(r['physical_full'] for r in rr),exact=sum(r['exact_plaintext'] for r in rr),
            exact_unnamed=sum(r['exact_unnamed'] for r in rr),named_outputs=sum(r['named_output'] for r in rr),
            min_coverage=min(r['coverage'] for r in rr),max_coverage=max(r['coverage'] for r in rr),
            languages={l:dict(cases=4,exact=sum(r['exact_plaintext'] for r in rr if r['language']==l)) for l in ['en','fi']})
    plant=[r['coverage'] for r in rows if r['family']=='anchor'];nulls=[r['coverage'] for r in rows if r['family']!='anchor']
    ready=all(families['anchor']['languages'][l]['exact']>=3 for l in ['en','fi']) and not any(r['named_output'] for r in rows if r['family']!='anchor')
    put(OUT/'CIPHER_AUDIT.json',dict(rows=rows,families=families,all_characters_replayed=32*1027,
        descriptive_range_separation=min(plant)>max(nulls),gate_ready=ready,
        null_readability='No complete null text exists to inspect.' if not any(r['named_output'] for r in rows if r['family']!='anchor') else 'Complete null outputs require explicit language review before any gate protocol.',
        exclusion='A bounded heuristic miss remains UNKNOWN for family exclusion; these planted results supply no Eye SIGNAL or gate credit.',
        clock=clock('Stage4 independent replay and answer evaluation checkpoint')))
    print(json.dumps(families))

if __name__ == '__main__':
    if sys.argv[1] == 'setup': setup()
    elif sys.argv[1] == 'clock': print(json.dumps(clock(' '.join(sys.argv[2:]))))
    elif sys.argv[1] == 'votes': vote_diagnostic(int(sys.argv[2]))
    elif sys.argv[1] == 'build': build()
    elif sys.argv[1] == 'repair': repair(int(sys.argv[2]),float(sys.argv[3]),len(sys.argv)>4 and sys.argv[4]=='unknown',int(sys.argv[5]) if len(sys.argv)>5 else 1)
    elif sys.argv[1] == 'declare2': declare_stage2()
    elif sys.argv[1] == 'audit2': audit_stage2(int(sys.argv[2]))
    elif sys.argv[1] == 'preserve2': preserve_stage2()
    elif sys.argv[1] == 'declare_revision': declare_revision()
    elif sys.argv[1] == 'declare_portable': declare_portable()
    elif sys.argv[1] == 'portable': portable(int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]=='unknown')
    elif sys.argv[1] == 'portable_ident': portable_ident(int(sys.argv[2]))
    elif sys.argv[1] == 'cipher_controls': cipher_controls()
    elif sys.argv[1] == 'naming_controls': naming_controls()
    elif sys.argv[1] == 'declare_cipher': declare_cipher()
    elif sys.argv[1] == 'cipher_queue': cipher_queue()
    elif sys.argv[1] == 'cipher_audit': cipher_audit()
