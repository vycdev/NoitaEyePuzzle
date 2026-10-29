"""Frozen step123 controller. Synthetic only; answers opened after output seals."""
import argparse
from collections import Counter
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
GEN = OUT/'generated'
START = '2026-10-29T14:00:34+00:00'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
from verify import encrypt, equivalent, legal, permutation, cycle_count


def save(name, x):
    p = OUT/name; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(x, indent=2, allow_nan=False)+'\n')


def read(name):
    return json.loads((OUT/name).read_text())


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def clock(stage):
    now = dt.datetime.now(dt.timezone.utc)
    elapsed = (now-dt.datetime.fromisoformat(START)).total_seconds()
    anchor = OUT/'CLOCK_BASE.json'
    if not anchor.exists(): save('CLOCK_BASE.json', dict(monotonic=time.monotonic(), charge=elapsed))
    base = read('CLOCK_BASE.json')
    elapsed = max(elapsed, time.monotonic()-base['monotonic']+base['charge'])
    r = dict(stage=stage, utc=now.isoformat(), charged_seconds=elapsed,
             remaining_seconds=12600-elapsed, basis='max(UTC elapsed, monotonic elapsed); Mac never sleeps per owner')
    with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(r)+'\n')
    print(json.dumps(r), flush=True)
    if elapsed >= 12600: raise RuntimeError('hard task limit')
    return elapsed


def env():
    e = os.environ.copy()
    for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
        e[v] = '1'
    e.update(TMPDIR=str(GEN/'tmp'), XDG_CACHE_HOME=str(GEN/'cache'),
             PYTHONDONTWRITEBYTECODE='1', NOITA_DATA_ROOT=str(ROOT))
    return e


def balanced(base):
    groups = [[], []]
    while min(map(len, groups)) < 2:
        g = 0 if base % 9 < 3 else 1
        if len(groups[g]) < 2: groups[g].append(base)
        base += 1
    return [x for pair in zip(*groups) for x in pair]


def freeze():
    clock('stage0_before_freeze')
    assert not (OUT/'protocol.json').exists()
    jobs = []
    for i, trial in enumerate(balanced(123010000)):
        jobs.append(dict(id=f'pilot_{i}', stage='pilot', cell='uniform-m8', m=8,
                         level=0, c=0, trial=trial, null=i < 2))
    for ci, (cell, m, level) in enumerate([('uniform-m8',8,0), ('uniform-m16',16,0), ('TC-m16-L3',16,3)]):
        for i, trial in enumerate(balanced(123100000+ci*1000)):
            jobs.append(dict(id=f'main_{ci}_{i}', stage='main', cell=cell, m=m,
                             level=level, c=.015673386 if level else 0, trial=trial, null=i < 2))
    deps = ['solver.py','generate.cjs','verify.py','run.py']
    lane2 = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029')
    protocol = dict(task='step123 full-size known-plaintext finite-action deck rung',
        start_utc=START, frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        hard_awake_seconds=12600, namespace=123000000, worker_processes=1, worker_threads=1,
        owned=['results/known_text_deck_rung_20261029/', 'notes/KNOWN_TEXT_DECK_RUNG_20261029.md', 'notes/pending/step123_IDEAS_ROWS.md'],
        cells=['uniform-m8','uniform-m16','TC-m16-L3'], N=83,
        lengths=[98,102,117,101,136,123,118,119,113],
        source='Exact step109 Q.source(trial,A), unchanged arm-A: public natural background, manufactured opening tree, 12% substitutions, motif copies. New frozen trial IDs. Held-out tenth body: independent 256-character same-book natural window, SHA-tagged heldout stream.',
        generator='Task-local copy of step109 makeKey, namespace109000000 replaced by123000000; uniform control exactly same level0 branch. TC c=.015673386. Actual fixed key rejection, never state-dependent repair.',
        model='Emit D[r[a]], then D <- D composed S composed T_a; T_a is product of exactly m arbitrary transpositions, repeated endpoints allowed. Uniform S is an83-cycle with independent reader bank S(R) disjoint R. TC S is the step109 two-class draw and readers in latent41-site F. Every U_a(R) excludes r[a]. Reset each body.',
        TC_support='0<c<1 means all endpoint pairs have positive support; every S permutation is representable by within-region permutations followed by disjoint crossing matches. Any reader bank extends to41-site F. Solver enforces support, not a maximum-prior estimate.',
        gauge='D0=id by initial-card coordinate relabeling; r/S/U all unknown. Extracted D0=id key is a valid recovered tuple up to83! coordinate gauge.',
        solver='Z3 QF_AUFBV,7-bit bounded sites; permutation S, exact swap-store arrays, inverse-action card traces deduplicated by full plaintext-prefix trie. Unknown83-cycle orbit for uniform; TC arbitrary S. Universal no-double. One thread; seed123000000. Full three-body pilot, no crib truncation.',
        identifiability='Count raw occurrences, distinct clock positions, distinct plaintext-prefix/letter observations and maximum output bits; also exact distinct T permutation support via unsigned Stirling numbers. Recipe bits are upper parameter counts, not entropy. Only a rigorous behavioral counting obstruction justifies bypassing pilot; nominal recipe shortfall alone cannot prove non-identifiability.',
        pilot=dict(cases=4, N=83, m=8, bodies=3, per_case_cap_seconds=1200, nulls=2,
                   gate='At least3/4 legal exact three-body re-encryptions, and both shuffled-plaintext nulls proved UNSAT. Otherwise STOP before main.'),
        null='Independent Fisher-Yates shuffle of every supplied plaintext body, original ciphertext. No resampling; this may break the shared opening and permits a cheap reset-reader contradiction. Null rejection is limited to this null law.',
        main=dict(cases_per_cell=4, nulls_per_cell=2, per_case_upper_cap_seconds=1500,
                  budget_rule='If pilot passes (or rigorous shortage bypass), share remaining research budget equally among all18 main fits, cap1500s each. Reserve900s closeout. Freeze each allocated cap before opening any main output. No time extension/rerun.'),
        evaluation='Seal every solver output in a stage before evaluator opens any hidden key. Solver sees only known plaintext/ciphertext packet; neither held-out text nor ciphertext nor planted key. Controller/generator have answer access; fixed-component controls run only after primary output sealing. Process-interface separation, not OS sandbox secrecy.',
        success='Legal complete recovered D0,S,T tuple must re-encrypt all supplied bodies and predict heldout ciphertext at>=98%. Any nonexact prediction requires an exact all-word functional-equivalence certificate, not just membership in the training-fit set. All-word equivalence is tested by synchronized-site BFS (<=83^2 pairs); equivalent deterministic predictors necessarily agree exactly. This conservative rule never credits an uncertified residual error.',
        verdicts='RUNG PASS>=3/4 success and0 null witnesses with both nulls UNSAT. PARTIAL for legal exact training fit but heldout<98%; quantify certified training-equivalent key alternatives. FAIL otherwise; timeout means solver UNKNOWN, not family exclusion.',
        residual='After all primary outputs sealed: oracle query-domain coverage of U for every output history; exact generating-layer transposition freedom by replacing a pair only when both endpoints are outside all queried layer sites; retain universal legality. Count independent per-letter alternatives and unused D labels. These are certified lower bounds, not total feasible-set sizes.',
        jobs=jobs,
        code_pins=[dict(path=x,sha256=sha(OUT/x)) for x in deps],
        reference_pins=[dict(path=str(lane2/x),sha256=sha(lane2/x)) for x in ['worker.cjs','PROTOCOL.json']],
        input_policy='No Eye inputs/hash/fit, historical answers, private fixture or scratch. Exact named historical code/protocol/public-book dependencies only. No step118 dependency or directory write.')
    save('protocol.json', protocol)
    (OUT/'protocol.sha256').write_text(sha(OUT/'protocol.json')+'  protocol.json\n')
    save('JOBS.json', jobs)
    clock('stage0_frozen')


def generate():
    clock('stage0_before_generation')
    assert sha(OUT/'protocol.json') == (OUT/'protocol.sha256').read_text().split()[0]
    shutil.copyfile(OUT/'solver.py', GEN/'solver_worktree/solver.py')
    with (GEN/'generator.log').open('w') as log:
        subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(OUT/'generate.cjs'),str(OUT/'JOBS.json')], cwd=ROOT,env=env(),stdout=log,stderr=log,check=True,timeout=120)
    clock('stage0_generated')


def support_bits(n,m):
    # Number of permutations of transposition distance d: unsigned c(n,n-d).
    counts = [1]
    for k in range(1,n+1):
        nxt = [0]*(len(counts)+1)
        for cycles, count in enumerate(counts):
            nxt[cycles] += (k-1)*count
            nxt[cycles+1] += count
        counts = nxt
    return math.log2(sum(counts[n-d] for d in range(m%2,m+1,2)))


def information():
    clock('stage1_before_counts')
    rows=[]
    for job in read('JOBS.json'):
        if job['stage'] != 'main': continue
        p=read('generated/solver_worktree/'+job['id']+'.packet.json')
        events=set(); byletter=[set() for _ in range(p['A'])]
        positions=[set() for _ in range(p['A'])]; occurrences=Counter()
        for b in p['known']:
            for t,a in enumerate(b['pt']):
                prefix=tuple(b['pt'][:t]); events.add((prefix,a)); byletter[a].add(prefix)
                positions[a].add(t); occurrences[a]+=1
        recipe=math.lgamma(84)/math.log(2)+p['A']*12*p['m']
        action=support_bits(83,p['m'])
        readers=math.lgamma(84)/math.log(2)-math.lgamma(84-p['A'])/math.log(2)
        upper=math.log2(83)*len(events)
        rows.append(dict(id=p['id'],cell=p['cell'],language='en' if p['A']==27 else 'fi',
            alphabet=p['alphabet'],raw_observations=1027,unique_prefix_constraints=len(events),
            max_output_bits=upper, requested_recipe_bits=recipe, requested_slack_bits=upper-recipe,
            distinct_action_support_bits=action, reader_injection_bits=readers,
            gauge_fixed_support_upper_bits=math.lgamma(84)/math.log(2)+readers+p['A']*action,
            per_letter=[dict(letter=p['alphabet'][a],occurrences=occurrences[a],distinct_clock_positions=len(positions[a]),distinct_state_constraints=len(byletter[a])) for a in range(p['A'])]))
    save('INFORMATION.json', dict(cases=rows, conclusion='No rigorous key/behavioral entropy lower bound exceeds the observation bound. Recipe deficits alone cannot establish shortage because swap transcripts collide. Proceed to binding m8 pilot; uniqueness UNKNOWN.'))
    clock('stage1_checkpoint')


def child(ident,cap):
    clock('before_solver_'+ident)
    packet=GEN/'solver_worktree'/f'{ident}.packet.json'
    output=GEN/'solver_worktree'/f'{ident}.output.json'
    assert not output.exists()
    start=time.monotonic()
    with (GEN/f'{ident}.log').open('w') as log:
        try:
            proc=subprocess.run(['nice','-n','10',PY,'-B',str(GEN/'solver_worktree/solver.py'),str(packet),str(output),'--cap',str(cap)],
                cwd=GEN/'solver_worktree',env=env(),stdout=log,stderr=log,timeout=cap+2)
            if proc.returncode: result=dict(status='ERROR',returncode=proc.returncode)
            else: result=json.loads(output.read_text())
        except subprocess.TimeoutExpired:
            result=dict(status='HARD_TIMEOUT')
    result['process_seconds']=time.monotonic()-start
    output.write_text(json.dumps(result)+'\n')
    with (OUT/'OUTPUT_SEALS.jsonl').open('a') as f:
        f.write(json.dumps(dict(id=ident,sha256=sha(output),utc=dt.datetime.now(dt.timezone.utc).isoformat()))+'\n')
    clock('after_solver_'+ident)
    return result


def key_legal(k,p):
    if p['cell'].startswith('uniform'): return legal(k,p['m'],'sparse')
    basic=(permutation(k['D']) and permutation(k['S']) and len(set(k['r']))==p['A']
           and all(permutation(u) for u in k['U'])
           and all(u[r]!=k['r'][a] for a,u in enumerate(k['U']) for r in k['r']))
    inv=[k['S'].index(i) for i in range(p['N'])]
    distances=[p['N']-cycle_count([inv[y] for y in u]) for u in k['U']]
    return dict(legal=basic and all(d<=p['m'] and (p['m']-d)%2==0 for d in distances),distances=distances,
                reason='TC positive-support permutation/transposition-distance certificate')


def grade(ident):
    p=read('generated/solver_worktree/'+ident+'.packet.json')
    out=read('generated/solver_worktree/'+ident+'.output.json')
    row=dict(id=ident,cell=p['cell'],status=out['status'],process_seconds=out['process_seconds'],
             success=False,witness=False,held_accuracy=None)
    if 'key' in out:
        k=out['key']; law=key_legal(k,p)
        row.update(legality=law,witness=law['legal'] and all(encrypt(k,b['pt'])==b['ct'] for b in p['known']))
        if not ident.endswith('.null'):
            truth=read('generated/evaluator/'+ident+'.json')
            pred=encrypt(k,truth['held_pt']); correct=sum(x==y for x,y in zip(pred,truth['held_ct']))
            eq=equivalent(k,truth['key'])
            row.update(held_accuracy=correct/len(pred),held_correct=correct,held_total=len(pred),equivalence=eq)
            row['success']=bool(row['witness'] and correct/len(pred)>=.98 and (correct==len(pred) or eq['equivalent']))
    return row


def run():
    clock('stage2_before_pilot')
    ids=[f'pilot_{i}' for i in range(4)]+[f'pilot_{i}.null' for i in range(2)]
    # All outputs sealed before the first hidden key is opened.
    for ident in ids: child(ident,1200)
    grades=[grade(x) for x in ids]
    passed=sum(r['witness'] for r in grades[:4])>=3 and all(r['status']=='unsat' for r in grades[4:])
    save('PILOT.json',dict(cases=grades,exact_training_witnesses=sum(r['witness'] for r in grades[:4]),
        null_witnesses=sum(r['witness'] for r in grades[4:]),null_unsat=sum(r['status']=='unsat' for r in grades[4:]),passed=passed))
    clock('stage2_checkpoint')
    if not passed:
        save('MAIN.json',dict(status='NOT_RUN_BINDING_PILOT_FAILURE',planned_per_cell=4,planned_nulls_per_cell=2,
                             cells=[dict(cell=x,attempted=0,successes=0,nulls_attempted=0) for x in read('protocol.json')['cells']]))
        clock('stage3_skipped_checkpoint')
        return
    clock('stage3_before_main')
    cap=min(1500,max(1,(12600-clock('main_budget_allocation')-900)/18))
    save('MAIN_ALLOCATION.json',dict(per_fit_seconds=cap,fit_count=18))
    ids=[]
    for ci in range(3):
        ids += [f'main_{ci}_{i}' for i in range(4)]+[f'main_{ci}_{i}.null' for i in range(2)]
    for ident in ids: child(ident,cap)
    grades=[grade(x) for x in ids]
    save('MAIN.json',dict(status='COMPLETE',cases=grades))
    clock('stage3_checkpoint')


if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('stage',choices=['freeze','generate','information','run','clock']); ap.add_argument('--label',default='manual')
    args=ap.parse_args()
    if args.stage=='clock': clock(args.label)
    else: globals()[args.stage]()
