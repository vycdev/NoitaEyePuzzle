"""Frozen first-eight local pair windows; no shared-key or plaintext claim."""
import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCES={'pair':'results/prefix_pair_solver_v1/solver.py',
         'windows':'results/prefix_pair_window_enclosing_v1/harness.py',
         'unary':'scripts/prefix_pair_unary_baseline.py'}
EXPECTED={'pair':'4a2349ec020e1b0a44bfaa686ff530a058ff458447325a5a7d286e0ce20998ae',
          'unary':'8897b73f961dd59fd9593a7980e3747d45a28510f8dfb6d9b34f6121adaf8066',
          'windows':'2b3d160e33ce05e601e8d6dec95a320060c3f55cbc002cff579b4c2ac9fa4a44'}
GATES=['results/prefix_pair_independent_v1/COMPLETION.json',
       'results/prefix_pair_window_enclosing_v1/COMPLETION.json',
       'results/prefix_pair_strictness_v1/result.json',
       'results/prefix_pair_window_strictness_v1/result.json',
       'results/prefix_pair_window_strictness_v1/scope_check.json']
SETTINGS={'menu':['ALL83','ASCII32'],'rank_sets':{'ALL83':list(range(83)),'ASCII32':[0]+list(range(33,59))},
 'model':'Emit D[q], reverse physical positions0..q, rotate deck right1; fixed declared allowed ranks. Unknown starting pair positions independently in each local window.',
 'windows':'All unique enclosing spans <=12 formed by one consecutive-return interval for each of two distinct labels, in one body; nested/disjoint/interleaved included. Sort by body name,start,end,pair. No cross-body joins.',
 'domains':'At body index0 keep the prior. Later, adjacent equal labels require rank1; different labels exclude rank1. No motif or shared-plaintext equalities.',
 'comparison':'For each window independently, reach a fixed point of two exact one-card rank filters. Then compute exact synchronous pair supports on those same final domains. Do not propagate between windows or assume one common initial deck across windows.',
 'transition_cap_each_window':2000000,'process_cap_seconds_each_prior':60,
 'source_data':'Isolated first eight,914body labels; initial markers omitted; no ninth. Extensively reused research data.',
 'decision':'Any uncapped infeasible window is a scoped necessary-condition contradiction requiring independent replay. Nonempty supports supply neither a whole deck nor plaintext. Caps are UNKNOWN; incomplete process cases retain completed records.',
 'randomness':'None; frozen deterministic menu and window order.'}

def sha(blob):return hashlib.sha256(blob).hexdigest()
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def save(path,data):
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(data,f,indent=2);f.write('\n')
def load(name,relative):
    spec=importlib.util.spec_from_file_location(name,ROOT/relative)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def worker(out,prior):
    marker=read(out/'STARTED.json')
    if marker['settings']!=SETTINGS:raise ValueError('settings changed')
    for path,h in marker['sources'].items():
        if sha((ROOT/path).read_bytes())!=h:raise ValueError('source changed: '+path)
    raw=(ROOT/'scratch/luna_first_eight_input_v1.json').read_bytes()
    if sha(raw)!=marker['input_expected_sha256']:raise ValueError('isolated input identity')
    rows=json.loads(raw)['body_rows']
    if len(rows)!=8 or sum(len(c) for _,c in rows)!=914:raise ValueError('input shape')
    if any(type(c)!=int or not 0<=c<83 for _,body in rows for c in body):raise ValueError('input labels')
    bodies=dict(rows)
    win=load('window_harness',SOURCES['windows']);base=load('one_card_baseline',SOURCES['unary']);pairmod=load('pair_solver',SOURCES['pair'])
    windows=win.select_windows(bodies,max_span=12)
    if any(not 0<=s<e<=len(bodies[name]) or e-s>12 for name,s,e,_ in windows):raise ValueError('enclosing span')
    case=out/prior;case.mkdir(exist_ok=False)
    save(case/'window_menu.json',{'windows':windows,'input_sha256':sha(raw)})
    completed=[]
    for index,(name,start,end,pair) in enumerate(windows):
        cipher=bodies[name][start:end]
        initial=win.domains_for_body(bodies[name],prior)[start:end]
        unary=base.unary_fixedpoint(83,cipher,pair,initial)
        began=time.perf_counter()
        result=pairmod.solve_pair(83,cipher,pair,unary['domains'],transition_cap=2000000)
        cuts=[]
        if result['status']!='UNKNOWN_CAP':
            if len(result['rank_supports'])!=len(cipher):raise ValueError('pair support length')
            for i,(old,new) in enumerate(zip(unary['domains'],result['rank_supports'])):
                if not set(new)<=set(old):raise ValueError('pair expanded domains')
                if unary['status']=='NONEMPTY_UNARY_FIXEDPOINT' and set(old)-set(new):
                    cuts.append({'body_position':start+i,'removed':sorted(set(old)-set(new))})
        elif result['initial_pairs_supported'] or result['rank_supports'] or result['partial_support_discarded'] is not True:
            raise ValueError('cap with partial supports')
        row={'index':index,'window':[name,start,end,list(pair)],'ciphertext':cipher,'initial_rank_domains':initial,
             'unary':unary,'pair':result,'additional_pair_cuts':cuts,'pair_seconds':time.perf_counter()-began}
        # A killed write remains visibly partial; never mistake it for a complete record.
        partial=case/f'{index:05d}.partial'
        save(partial,row);partial.rename(case/f'{index:05d}.json')
        completed.append({'index':index,'status':result['status'],'unary_status':unary['status'],
                          'removed_rank_values':sum(len(c['removed']) for c in cuts)})
        print(json.dumps({'prior':prior,**completed[-1]}),flush=True)
    unary_contradictions=sum(x['unary_status']=='INFEASIBLE_UNARY' for x in completed)
    pair_contradictions=sum(x['status']=='INFEASIBLE_PAIR' and x['unary_status']=='NONEMPTY_UNARY_FIXEDPOINT' for x in completed)
    caps=sum(x['status']=='UNKNOWN_CAP' for x in completed)
    summary={'prior':prior,'windows':len(windows),'completed':len(completed),
             'unary_contradictions':unary_contradictions,'new_pair_contradictions':pair_contradictions,
             'unknown_windows':caps,'windows_with_extra_pair_cuts':sum(x['removed_rank_values']>0 for x in completed),
             'extra_rank_values_removed':sum(x['removed_rank_values'] for x in completed),'records':completed,
             'status':('SCOPED_PAIR_CONTRADICTION' if pair_contradictions else ('SCOPED_UNARY_CONTRADICTION' if unary_contradictions else ('COMPLETE_WITH_UNKNOWN_WINDOWS' if caps else 'COMPLETE_NONEMPTY_RELAXATION')))}
    save(case/'result.json',summary)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);ap.add_argument('--worker',choices=SETTINGS['menu']);args=ap.parse_args()
    if sys.flags.optimize:raise ValueError('optimized mode')
    out=(ROOT/args.output).resolve();out.relative_to(ROOT)
    if args.worker:worker(out,args.worker);return
    for key,h in EXPECTED.items():
        if sha((ROOT/SOURCES[key]).read_bytes())!=h:raise ValueError('expected source mismatch')
    audit=read(ROOT/GATES[0]);calibration=read(ROOT/GATES[1])
    if audit['status']!='PASS' or audit['candidate_solver_sha256']!=EXPECTED['pair']:raise ValueError('audit gate')
    if (calibration['status']!='SYNTHETIC_CALIBRATION_COMPLETE' or
        calibration['source_sha256']!=EXPECTED['windows'] or
        calibration['solver_sha256']!=EXPECTED['pair']):raise ValueError('scale gate')
    for prior in SETTINGS['menu']:
        row=calibration['results'][prior]
        if row['selected']!=12 or row['cap_count'] or row['uncapped_retention_failures']:raise ValueError('scale calibration incomplete')
    for path in GATES[2:4]:
        if read(ROOT/path)['status']!='PASS':raise ValueError('baseline control gate')
    short=read(ROOT/GATES[2]);long=read(ROOT/GATES[3]);scope=read(ROOT/GATES[4])
    if (short['one_card_literal_cases'],short['comparison_cases'],short['strict_cases'],short['pair_caps'])!=(80,1332,162,0):
        raise ValueError('short control coverage')
    if (long['cases'],long['strict_cases'],long['caps'])!=(10508,4384,0):
        raise ValueError('repeated-label control coverage')
    if scope['strict_cases_qualifying_as_whole_selected_windows']!=1336 or not scope['first_qualifying']:
        raise ValueError('selected-window strictness missing')
    brief=(ROOT/'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
    expected=re.search(r'^SHA256: ([0-9a-f]{64})$',brief,re.M).group(1)
    files=[*SOURCES.values(),*GATES,Path(__file__).relative_to(ROOT).as_posix()]
    sources={p:sha((ROOT/p).read_bytes()) for p in files}
    out.mkdir(parents=True,exist_ok=False)
    save(out/'STARTED.json',{'settings':SETTINGS,'sources':sources,'input_expected_sha256':expected})
    summaries=[]
    for prior in SETTINGS['menu']:
        began=time.perf_counter()
        with (out/(prior+'.log')).open('xb') as log:
            try:
                child=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--output',str(out.relative_to(ROOT)),'--worker',prior],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=60)
                status='FINISHED' if child.returncode==0 else 'ERROR'
            except subprocess.TimeoutExpired:status='UNKNOWN_PROCESS_CAP'
        result=out/prior/'result.json'
        record={'prior':prior,'process_status':status,'elapsed_seconds':time.perf_counter()-began,
                'summary':read(result) if result.exists() else None}
        summaries.append(record)
        print(json.dumps({k:v for k,v in record.items() if k!='summary'}),flush=True)
    save(out/'COMPLETION.json',{'cases':summaries,'goal':'ACTIVE_UNSOLVED'})

if __name__=='__main__':main()
