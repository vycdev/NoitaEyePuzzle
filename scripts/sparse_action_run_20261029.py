"""Frozen synthetic-only orchestration for step 84. No historical modules import."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import statistics
import subprocess
import sys
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/sparse_action_solver_20261029'
GEN = OUT/'generated'
START = '2026-10-29T09:40:38+00:00'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
SOURCE_RECEIPT = ROOT/'results/card_redteam_20261029/PROVENANCE.json'
from sparse_action_verify_20261029 import encrypt, decrypt, equivalent, legal, evaluate, cycle_count


def save(path, value):
    path = OUT/path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checkpoint(stage):
    now = dt.datetime.now(dt.timezone.utc)
    elapsed = (now-dt.datetime.fromisoformat(START)).total_seconds()
    anchor = OUT/'CLOCK_BASE.json'
    if not anchor.exists():
        save('CLOCK_BASE.json', {'start_utc': START, 'monotonic': time.monotonic(),
                                'initial_charge': elapsed})
    base = json.loads(anchor.read_text())
    charged = max(elapsed, time.monotonic()-base['monotonic']+base['initial_charge'])
    record = {'stage': stage, 'utc': now.isoformat(), 'charged_seconds': charged}
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(record)+'\n')
    print(json.dumps(record), flush=True)
    if charged > 10800:
        raise RuntimeError('three-hour total budget exhausted')
    return charged


def env():
    e = os.environ.copy()
    for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS',
              'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
        e[k] = '1'
    for k, sub in [('TMPDIR','tmp'),('XDG_CACHE_HOME','cache')]:
        p = GEN/sub; p.mkdir(parents=True, exist_ok=True); e[k] = str(p)
    e['PYTHONDONTWRITEBYTECODE'] = '1'
    return e


def protocol():
    return json.loads((OUT/'PROTOCOL.json').read_text())


def freeze():
    checkpoint('stage0_before_freeze')
    if (OUT/'PROTOCOL.json').exists():
        raise RuntimeError('immutable protocol already exists')
    pins = json.loads(SOURCE_RECEIPT.read_text())['source_books']
    paths = [f'scripts/sparse_action_{s}_20261029.py' for s in ['solver','verify','run']]
    p = {
        'task': 'step84 sparse-action tiny 100x gate', 'start_utc': START,
        'total_awake_cap_seconds': 10800, 'worker_threads': 1, 'concurrent_solves': 1,
        'cells': [{'N':n,'A':a,'m':math.floor(8*n/83+.5),
                   'doses':[4*n*a,8*n*a]} for n,a in [(11,5),(13,6),(17,7),(23,8)]],
        'rounding': 'm=round-half-up(8N/83); 2m/N approximates 16/83',
        'model': 'Emit D[r[a]], then D <- D composed with U[a]; U[a]=S composed with a product of exactly m independent random transpositions, repeated endpoints allowed. S is one N-cycle. Distinct readers have S(R) disjoint R. Each letter action is redrawn only to enforce U[a](R) excludes r[a]. Same-key reset for each body.',
        'gauge': 'D0=id via relabeling each physical position by its initial ciphertext label. S remains an unknown N-cycle. This quotients the same N! position gauge as canonical S(i)=i+1 with D0 unknown; no component is supplied.',
        'equivalence': 'Identical ciphertext for EVERY finite plaintext over the fixed named alphabet, from reset. Exact synchronized-pair BFS from all (r[a],r2[a]) under (U[b],U2[b]); every reached pair must have equal D labels; <=N^2 pairs. This checks all reversed action words, hence all histories.',
        'success': 'First returned complete legal key re-encrypts all known bodies, decrypts the 256-character held-out reset body exactly, and passes exact all-word key-equivalence BFS. All-word-equivalent deterministic keys with injective reader banks have unique plaintext, so this is stricter than >=98% and implements its trivial-equivalence proviso. No supplied-key or oracle result counts.',
        'heldout_length': 256, 'heldout_access': 'ciphertext and plaintext both withheld from solver; evaluator only',
        'source': 'Contiguous normalized windows from nine hash-pinned public books, 2 equal-length known reset bodies and one independent held-out reset body. NFC uppercase, keep language A-Z [plus ÅÄÖ for FI], collapse other characters to single SPACE; map fixed character index modulo A. No language scorer or corpus lookup in solver.',
        'source_pins': pins,
        'book_schedule': 'Each cohort: four EN indices 0..3 cycle 1400/1342/5186, four FI cycle 11940/13691/13920/36190/7000/45046. Fresh cohort indices 4..7; all nine books occur across paired+fresh. Fixed index, never resample on outcomes.',
        'seed': 202610298400, 'cohorts': ['paired','fresh'],
        'seed_formula': 'seed + 100000*N + 1000*(cohort fresh) + language(EN0/FI100) + local index; separate random.Random(seed+99173) for source offsets',
        'identifiability': 'Before timing, audit all letter use, all observed labels, and oracle-path coverage. Also run exact generic alternative-(r,U) feasibility excluding planted r and U restricted to planted reachable sites, 5s hard cap per dose. UNSAT certifies all-word identification in the larger generic family; UNKNOWN is reported honestly, not called identifiable. No instance replacement or dose changes. Success itself still requires all-word certification, so unresolved uniqueness can never inflate gate credit.',
        'solver': 'CP-SAT one worker seed840029, inverse-card paths ending at last emission; generic arbitrary per-letter permutation/inverse; sparse unknown Hamiltonian-cycle S with shared-domain swaps, reified sparse defect indicators <=2m, and exact m transposition endpoints. No hints, no component supply, first feasible witness only.',
        'per_instance_cap_seconds': 30, 'identifiability_cap_seconds': 5,
        'external_timeout': 'cap+1 seconds including interpreter startup and build; parent kills and joins only its own child. Reported comparison time is child process wall time including imports/build; all timeout comparison times set to cap.',
        'baseline': '8 paired instances per N, 4EN/4FI, at both doses. Stop growing after the first N with zero qualifying successes in both doses. A SAT but wrong held-out or uncertified key is not solved.',
        'sparse': 'Same 8 plus 8 fresh per tested N, both doses; only sizes reached in baseline. Exact same seeds/packets for paired ratios.',
        'speedup': 'Median of paired capped wall-time ratios generic/sparse at each N and dose; failures/UNKNOWN use 30s. Also ratio of marginal medians. Gate primary dose is the larger frozen dose. Report all doses without picking the better one.',
        'gate': 'At larger dose: >=100x median paired speedup at BOTH largest tested N where baseline has >=1/8 success, requiring two such N; OR sparse >=6/8 paired successes at a tested N where generic <=1/8. Fresh >=6/8 is additionally required at any winning cell. All successes satisfy the exact Stage0 rule.',
        'controls': 'At N11 both doses: 4EN/4FI m0 and full-mixing, paired generic/sparse, 30s each. m0 exact common N-cycle; full arbitrary U conditioned no-double. Sparse full mode removes sparse constraints and equals generic to demonstrate no artificial representation gain. Also 16 tiny N5/A2/m1 exact-enumeration SAT/UNSAT controls; m0 hand case; supplied key fixed CP check and physical replay; two legal inequivalent keys with identical short known text and divergent held-out outputs.',
        'scaling': 'Only if gate passes: N29/A8/m3,41/A8/m4,59/A8/m6,83/A8/m8,4 plants2EN2FI per cell; known length1027 across fixed lengths98/102/117/101/136/123/118/119/113; cap120s; holdout256. Last cell m16 secondary only if >=1800s remains. Stop before 9000s to reserve delivery. Main tiny failure means no scaling plants generated.',
        'validation': 'Independently replay first four successful unknown recoveries in deterministic order with physical inverse-position code; if fewer, replay all and explicitly report shortfall. Fixed-key controls earn no recovery credit.',
        'code_sha256': {p:sha(ROOT/p) for p in paths},
        'input_allowlist': ['AGENTS.md','notes/IDEAS.md','notes/KNOWN_PLAINTEXT_LADDER_20261029.md','notes/CYCLE3_PROPAGATION_SOLVER_20261029.md','notes/CYCLE3_R1R2_LADDER_20261029.md','notes/CARD_REDTEAM_20261029.md','results/card_redteam_20261029/REPRODUCE.md','results/card_redteam_20261029/PROVENANCE.json','scripts/card_redteam_20261029.py','scripts/card_redteam_20261029.cjs','scripts/card_redteam_run_20261029.py','scripts/mixing_dial_flatness_20261029.cjs'] + [p['path'] for p in pins],
        'blindness': 'Separate sibling generated packets/answers/output directories; child receives packet path only. No OS-level evaluator isolation claimed. Synthetic feasibility benchmark, NOT an owner ciphertext-only recovery gate.',
    }
    save('PROTOCOL.json', p)
    digest = sha(OUT/'PROTOCOL.json')
    save('FREEZE.json', {'utc':dt.datetime.now(dt.timezone.utc).isoformat(),
                         'sha256':digest,'instances_generated':0})
    (OUT/'PROTOCOL.sha256').write_text(digest+'  PROTOCOL.json\n')
    checkpoint('stage0_frozen')


def sources():
    data = {}; receipts = []
    for p in protocol()['source_pins']:
        found = None
        for root in [ROOT, Path('/Users/vycdev/code/NoitaEyePuzzle'),
                     Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')]:
            candidate = root/p['path']
            if candidate.exists():
                found = candidate; break
        if found is None:
            raise FileNotFoundError('missing pinned public source '+p['path'])
        assert sha(found) == p['sha256']
        alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if p['language']=='fi' else '')+' '
        txt = unicodedata.normalize('NFC',found.read_text(encoding='utf-8-sig')).upper()
        txt = ' '.join(''.join(c if c in alphabet[:-1] else ' ' for c in txt).split())
        data[p['book']] = (alphabet, txt)
        receipts.append({'book':p['book'],'path':str(found),'sha256':sha(found),'characters':len(txt)})
    save('SOURCE_AUDIT.json', {'pins':receipts,'Eye_reads':0,'private_fixture_access':False})
    return data


def canonicalize(key):
    d = key['D']; inv = [d.index(i) for i in range(len(d))]
    result = {'D':list(range(len(d))), 'r':[d[x] for x in key['r']],
              'U':[[d[u[inv[i]]] for i in range(len(d))] for u in key['U']]}
    if 'S' in key:
        result['S'] = [d[key['S'][inv[i]]] for i in range(len(d))]
    return result


def make_key(n,a,m,rng,law):
    # Draw an independent bank in canonical ring coordinates by rejection.
    for attempt in range(100000):
        readers = rng.sample(range(n),a)
        if not any((x+1)%n in readers for x in readers):
            break
    else:
        raise RuntimeError('bank rejection cap')
    shared = [(i+1)%n for i in range(n)]
    u = []
    for letter in range(a):
        for attempt in range(10000):
            row = shared[:]
            if law == 'full':
                rng.shuffle(row)
            else:
                for _ in range(m):
                    x,y = rng.sample(range(n),2)
                    row[x],row[y] = row[y],row[x]
            if all(row[x] != readers[letter] for x in readers):
                break
        else:
            raise RuntimeError('action rejection cap')
        u.append(row)
    deck = list(range(n)); rng.shuffle(deck)
    key = {'D':deck,'r':readers,'U':u}
    if law != 'full': key['S'] = shared
    return canonicalize(key)


def instance(cell, cohort, language, local, law='sparse', data=None):
    n,a,m = cell['N'],cell['A'],cell['m']
    if law == 'm0': m = 0
    idx = local+(4 if cohort=='fresh' else 0)
    book = ([1400,1342,5186] if language=='en' else [11940,13691,13920,36190,7000,45046])[idx % (3 if language=='en' else 6)]
    seed = protocol()['seed']+100000*n+1000*(cohort=='fresh')+(100 if language=='fi' else 0)+local
    # Control keys have separate deterministic namespaces, same source window.
    rng = random.Random(seed+({'sparse':0,'m0':40000000,'full':80000000}[law]))
    key = make_key(n,a,m,rng,law)
    alphabet,txt = data[book]
    sr = random.Random(seed+99173)
    maxdose = max(cell['doses'])
    windows = []
    for length in [maxdose//2,maxdose//2,protocol()['heldout_length']]:
        start = sr.randrange(10000,len(txt)-length-10000)
        pt = [alphabet.index(c)%a for c in txt[start:start+length]]
        windows.append((start,pt,encrypt(key,pt)))
    ident = f'{law}_n{n}_{cohort}_{language}{local}'
    truth = {'key':key,'held_pt':windows[2][1],'held_ct':windows[2][2],
             'book':book,'seed':seed,'source_offsets':[x[0] for x in windows]}
    save(f'generated/answers/{ident}.json',truth)
    packets = []
    for dose in cell['doses']:
        packet = {'id':ident,'N':n,'A':a,'m':m,'law':law,'dose':dose,
                  'known':[{'pt':x[1][:dose//2],'ct':x[2][:dose//2]} for x in windows[:2]]}
        path = f'generated/packets/{ident}_l{dose}.json'
        save(path,packet); packets.append(path)
    return packets


def child(packet_path, mode, name, cap=30, fixed=None, exclude=None):
    output = OUT/f'generated/outputs/{name}.json'
    if output.exists():
        return json.loads(output.read_text())
    checkpoint('before_solver_'+name)
    if checkpoint('budget_guard') > 9200:
        raise RuntimeError('research reserve reached')
    output.parent.mkdir(parents=True, exist_ok=True)
    args = [PY,'-B',str(ROOT/'scripts/sparse_action_solver_20261029.py'),
            str(OUT/packet_path),str(output),'--mode',mode,'--cap',str(cap)]
    if fixed: args += ['--fixed',str(OUT/fixed)]
    if exclude: args += ['--exclude',str(OUT/exclude)]
    start = time.monotonic()
    try:
        result = subprocess.run(args, cwd=ROOT, env=env(), capture_output=True,
                                text=True, timeout=cap+1)
        elapsed = time.monotonic()-start
        if result.returncode:
            log = f'generated/logs/{name}.txt'
            (OUT/log).parent.mkdir(parents=True,exist_ok=True)
            (OUT/log).write_text(result.stdout+result.stderr)
            value = {'status':'ERROR','log':log,'process_seconds':elapsed}
        else:
            value = json.loads(output.read_text())
            value['process_seconds'] = elapsed
    except subprocess.TimeoutExpired:
        value = {'status':'HARD_TIMEOUT','process_seconds':time.monotonic()-start}
    output.write_text(json.dumps(value)+'\n')
    # Seal before any answer access; evaluation never changes the output.
    with (OUT/'OUTPUT_SEALS.jsonl').open('a') as f:
        f.write(json.dumps({'name':name,'sha256':sha(output),
                            'utc':dt.datetime.now(dt.timezone.utc).isoformat()})+'\n')
    return value


def truth_for(packet):
    return json.loads((GEN/'answers'/f"{packet['id']}.json").read_text())


def measured(path, mode, cap=30, prefix=''):
    packet = json.loads((OUT/path).read_text())
    name = prefix+mode+'_'+Path(path).stem
    result = child(path,mode,name,cap)
    truth = truth_for(packet)
    evaluation = evaluate(packet,truth,result)
    return {'id':packet['id'],'N':packet['N'],'A':packet['A'],'m':packet['m'],
            'law':packet['law'],'dose':packet['dose'],'mode':mode,
            'packet':path,'output':f'generated/outputs/{name}.json',
            **{k:v for k,v in result.items() if k!='key'},**evaluation,
            'comparison_seconds':min(cap,result['process_seconds']) if evaluation['success'] else cap}


def audit(path):
    packet = json.loads((OUT/path).read_text()); truth = truth_for(packet)
    key = truth['key']; n=packet['N']; touched=[set() for _ in range(packet['A'])]
    for body in packet['known']:
        last={c:t for t,c in enumerate(body['ct'])}
        for c,end in last.items():
            pos=c
            for a in body['pt'][:end]:
                touched[a].add(pos)
                pos=key['U'][a].index(pos)
    reach=set(key['r'])
    while True:
        expanded=reach|{row[x] for row in key['U'] for x in reach}
        if expanded==reach:break
        reach=expanded
    key={**key,'_reachable':sorted(reach)}
    excl=f"generated/exclude/{Path(path).stem}.json";save(excl,key)
    result=child(path,'generic','identify_'+Path(path).stem,5,exclude=excl)
    return {'packet':path,'letters_used':sorted(set(x for b in packet['known'] for x in b['pt'])),
            'labels_observed':len(set(x for b in packet['known'] for x in b['ct'])),
            'oracle_touched_entries':[len(x) for x in touched],
            'reachable_sites':len(reach),
            'global_identifiability': 'CERTIFIED_GENERIC_SUPERSET' if result['status']=='INFEASIBLE' else 'NONUNIQUE_GENERIC_SUPERSET' if 'key' in result else 'UNKNOWN',
            'alternative_status':result['status'],'alternative_seconds':result['process_seconds']}


def baseline():
    checkpoint('stage1_before'); data=sources(); rows=[]; audits=[]; tested=[]
    for cell in protocol()['cells']:
        tested.append(cell['N']); paths=[]
        for lang in ['en','fi']:
            for i in range(4):
                paths.extend(instance(cell,'paired',lang,i,data=data))
        for path in paths:
            audits.append(audit(path))
        save('IDENTIFIABILITY.json',audits)
        for dose in cell['doses']:
            for path in paths:
                if json.loads((OUT/path).read_text())['dose']==dose:
                    rows.append(measured(path,'generic'))
                    save('BASELINE.json',rows)
        checkpoint('stage1_after_N'+str(cell['N']))
        latest=[r for r in rows if r['N']==cell['N']]
        if not any(r['success'] for r in latest):
            break
    save('TESTED_SIZES.json',tested); checkpoint('stage1_complete')


def sparse():
    checkpoint('stage2_before'); data=sources(); rows=[]
    for cell in protocol()['cells']:
        if cell['N'] not in json.loads((OUT/'TESTED_SIZES.json').read_text()): continue
        paths=[]
        for cohort in ['paired','fresh']:
            for lang in ['en','fi']:
                for i in range(4): paths.extend(instance(cell,cohort,lang,i,data=data))
        for dose in cell['doses']:
            for path in paths:
                if json.loads((OUT/path).read_text())['dose']==dose:
                    rows.append(measured(path,'sparse'))
                    save('SPARSE.json',rows)
        checkpoint('stage2_after_N'+str(cell['N']))
    checkpoint('stage2_complete')


def oracles():
    checkpoint('stage0_oracles_before'); data=sources(); result={}
    # m0 hand case and fixed-key controls; no unknown recovery credit.
    cell={'N':5,'A':2,'m':0,'doses':[20,40]}
    paths=instance(cell,'paired','en',0,law='m0',data=data)
    packet=json.loads((OUT/paths[1]).read_text()); truth=truth_for(packet)
    result['m0_hand']=measured(paths[1],'sparse',10,prefix='oracle_')
    fixed=f"generated/answers/{packet['id']}.json"
    # Explicit fixed file contains key only, separate from the evaluator packet.
    save('generated/fixed/hand.json',truth['key'])
    supplied=child(paths[1],'sparse','oracle_supplied',5,fixed='generated/fixed/hand.json')
    result['supplied_key']={k:v for k,v in supplied.items() if k!='key'}
    result['supplied_key']['evaluation']=evaluate(packet,truth,supplied)
    # Two legal m0 keys agreeing on a one-character known text; holdout catches.
    k={'D':list(range(5)),'r':[0,2],'S':[1,2,3,4,0],
       'U':[[1,2,3,4,0]]*2}
    alt={**k,'D':[0,3,2,1,4]}
    known=[0]; hold=[0,0,0,1,1,0,1]
    common=encrypt(k,known)==encrypt(alt,known)
    pred,valid=decrypt(alt,encrypt(k,hold))
    result['inequivalent_known_alias']={'same_known':common,'equivalence':equivalent(k,alt),
        'held_out_caught':not valid or pred!=hold,'left_legal':legal(k,0,'m0')['legal'],
        'right_legal':legal(alt,0,'m0')['legal']}
    assert common and result['inequivalent_known_alias']['held_out_caught']
    assert not result['inequivalent_known_alias']['equivalence']['equivalent']
    # Exhaustive sparse N5, A2, m1 finite model, complete D0=id gauge.
    keys=[]; n=5
    for tail in itertools.permutations(range(1,n)):
        seq=(0,)+tail;s=[0]*n
        for i,x in enumerate(seq):s[x]=seq[(i+1)%n]
        for r in itertools.permutations(range(n),2):
            if any(s[x] in r for x in r):continue
            choices=[]
            for a in range(2):
                opts=[]
                for x,y in itertools.combinations(range(n),2):
                    row=s[:];row[x],row[y]=row[y],row[x]
                    if all(row[x]!=r[a] for x in r):opts.append(row)
                choices.append(opts)
            for u in itertools.product(*choices):
                keys.append({'D':list(range(n)),'r':list(r),'S':s,'U':list(u)})
    rng=random.Random(202610298401); checks=[]
    for i in range(16):
        k=keys[rng.randrange(len(keys))];pt=[rng.randrange(2) for _ in range(10)]
        ct=encrypt(k,pt)
        if i%2:ct[rng.randrange(len(ct))]=rng.randrange(n)
        sat=any(encrypt(key,pt)==ct for key in keys)
        packet={'id':f'tiny{i}','N':5,'A':2,'m':1,'law':'sparse','dose':10,
                'known':[{'pt':pt,'ct':ct}]}
        path=f'generated/oracles/tiny{i}.json';save(path,packet)
        out=child(path,'sparse',f'oracle_tiny{i}',5)
        agrees=(out['status']=='INFEASIBLE' and not sat) or ('key'in out and sat and encrypt(out['key'],pt)==ct and legal(out['key'],1,'sparse')['legal'])
        checks.append({'i':i,'expected_sat':sat,'status':out['status'],'agrees':agrees})
        assert agrees,checks[-1]
    result['tiny_exhaustive']={'legal_gauged_keys':len(keys),'checks':checks,'all_pass':all(x['agrees'] for x in checks)}
    save('ORACLES.json',result)
    assert result['m0_hand']['success'] and result['supplied_key']['evaluation']['success']
    checkpoint('stage0_oracles_after')


def controls():
    checkpoint('stage2_controls_before'); data=sources(); rows=[]
    cell=protocol()['cells'][0]
    for law in ['m0','full']:
        for lang in ['en','fi']:
            for i in range(4):
                paths=instance(cell,'paired',lang,i,law=law,data=data)
                for path in paths:
                    for mode in ['generic','sparse']:
                        rows.append(measured(path,mode));save('CONTROLS.json',rows)
        checkpoint('stage2_control_'+law+'_after')
    checkpoint('stage2_controls_complete')


def summarize():
    checkpoint('stage2_gate_before')
    base=json.loads((OUT/'BASELINE.json').read_text());sparse=json.loads((OUT/'SPARSE.json').read_text())
    table=[]
    for cell in protocol()['cells']:
        for dose in cell['doses']:
            b=[x for x in base if x['N']==cell['N'] and x['dose']==dose]
            if not b:continue
            s=[x for x in sparse if x['N']==cell['N'] and x['dose']==dose and '_paired_' in x['id']]
            f=[x for x in sparse if x['N']==cell['N'] and x['dose']==dose and '_fresh_' in x['id']]
            sb={x['id']:x for x in s}
            ratios=[x['comparison_seconds']/sb[x['id']]['comparison_seconds'] for x in b]
            table.append({'N':cell['N'],'A':cell['A'],'m':cell['m'],'dose':dose,
                'baseline_solved':sum(x['success'] for x in b),'baseline_total':len(b),
                'sparse_solved':sum(x['success'] for x in s),'sparse_total':len(s),
                'fresh_solved':sum(x['success'] for x in f),'fresh_total':len(f),
                'baseline_capped_median':statistics.median(x['comparison_seconds'] for x in b),
                'sparse_capped_median':statistics.median(x['comparison_seconds'] for x in s),
                'fresh_capped_median':statistics.median(x['comparison_seconds'] for x in f),
                'paired_median_speedup':statistics.median(ratios),
                'ratio_of_medians':statistics.median(x['comparison_seconds'] for x in b)/statistics.median(x['comparison_seconds'] for x in s)})
    primary=[x for x in table if x['dose']==max(c['doses'][1] for c in protocol()['cells'] if c['N']==x['N'])]
    good=[x for x in primary if x['baseline_solved']>0][-2:]
    speed=len(good)==2 and all(x['paired_median_speedup']>=100 and x['fresh_solved']>=6 for x in good)
    solve=any(x['baseline_solved']<=1 and x['sparse_solved']>=6 and x['fresh_solved']>=6 for x in primary)
    gate={'pass':speed or solve,'speedup_arm':speed,'solve_rate_arm':solve,'table':table,
          'scaling':'AUTHORIZED' if speed or solve else 'NOT_RUN: Stage2 100x/solve-rate gate failed'}
    save('SUMMARY.json',gate);checkpoint('stage2_gate_after')


def validation():
    checkpoint('stage4_before')
    rows=json.loads((OUT/'BASELINE.json').read_text())+json.loads((OUT/'SPARSE.json').read_text())
    successes=[x for x in rows if x['success']][:4]; checks=[]
    for row in successes:
        p=json.loads((OUT/row['packet']).read_text());t=truth_for(p)
        result=json.loads((OUT/row['output']).read_text());key=result['key']
        replay=[]
        for b in p['known']:
            # Independent physical forward positions: emit card at the reader.
            pos=[key['D'].index(c) for c in range(p['N'])];ct=[]
            for a in b['pt']:
                ct.append(pos.index(key['r'][a]))
                inv=[key['U'][a].index(i) for i in range(p['N'])]
                pos=[inv[x] for x in pos]
            replay.append(ct==b['ct'])
        held,valid=decrypt(key,t['held_ct'])
        checks.append({'id':row['id'],'mode':row['mode'],'dose':row['dose'],
                       'known_physical_replay':all(replay),'held_exact':valid and held==t['held_pt'],
                       'equivalence':equivalent(key,t['key'])})
        assert checks[-1]['known_physical_replay'] and checks[-1]['held_exact']
    save('VALIDATION.json',{'successful_recoveries_available':sum(x['success'] for x in rows),
        'independently_rechecked':len(checks),'required_four_met':len(checks)==4,'checks':checks,
        'shortfall':'none' if len(checks)==4 else 'fewer than four successful unknown recoveries; no supplied-key substitution'})
    manifest=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file() and '/cache/' not in str(p) and '/tmp/' not in str(p):
            manifest.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha(p)})
    save('GENERATED_MANIFEST.json',manifest)
    checkpoint('stage4_validation_after')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','oracles','baseline','sparse','controls','summary','validation','clock'])
    args=p.parse_args()
    {'freeze':freeze,'oracles':oracles,'baseline':baseline,'sparse':sparse,'controls':controls,
     'summary':summarize,'validation':validation,'clock':lambda:checkpoint('manual')}[args.stage]()
