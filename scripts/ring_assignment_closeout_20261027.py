"""Independent physical replay, scientific diagnostics, and compact closeout."""
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import statistics
import subprocess
import sys

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ring_assignment_solver_20261027 as r
ROOT,OUT,GEN=r.ROOT,r.OUT,r.GEN
r.borrow('scripts/ring_coverage_closeout_20261027.py',['ordinary_key'])
ordinary_key=r.ordinary_key

def differential(a,b,ct):
    """Explicit physical cards, independently of optimized native offsets."""
    rows=[]
    for j,row in enumerate(ct):
        decks=[]
        for k in [a,b]:
            d=[0]*83
            for c,z in enumerate(k['phi']):d[z]=c
            decks.append(d)
        mismatches=[];supports=[];rejoins=0;old=0;actions=0
        for t,c in enumerate(row):
            positions=[d.index(c) for d in decks]
            if positions[0]!=positions[1]:mismatches.append(dict(time=t,planted_site=positions[0],selected_site=positions[1]))
            actions+= (a['x'][positions[0]],a['y'][positions[0]])!=(b['x'][positions[1]],b['y'][positions[1]])
            for i,k in enumerate([a,b]):
                d=decks[i][-1:]+decks[i][:-1];z=positions[i]
                if k['bank'][z] and k['x'][z]>=0:
                    u,v=k['x'][z],k['y'][z];d[u],d[v]=d[v],d[u]
                decks[i]=d
            support=sum(x!=y for x,y in zip(*decks));supports.append(support);rejoins+=old>0 and support==0;old=support
        rows.append(dict(body=j,token_mismatches=mismatches,first_state_divergence=next((t for t,v in enumerate(supports) if v),None),maximum_state_difference=max(supports),state_rejoins=rejoins,differing_action_steps=actions))
    return rows

def assignment_certificate(ct,bank):
    """Independent reduced82x82 primal/dual certificate, with phi(0)=0."""
    obs=[[] for _ in range(83)]
    for row in ct:
        for t,c in enumerate(row):obs[c].append((t,r.math.exp(-t/25)))
    w=[[sum(v for t,v in obs[c] if bank[(y+t)%83]) for y in range(83)] for c in range(83)]
    cost=[[-w[c][y] for y in range(1,83)] for c in range(1,83)];n=82
    u=[0.]*(n+1);v=[0.]*(n+1);p=[0]*(n+1);way=[0]*(n+1)
    for i in range(1,n+1):
        p[0]=i;j=0;mn=[float('inf')]*(n+1);used=[False]*(n+1)
        while True:
            used[j]=True;ii=p[j];delta=float('inf');jj=0
            for k in range(1,n+1):
                if used[k]:continue
                x=cost[ii-1][k-1]-u[ii]-v[k]
                if x<mn[k]:mn[k]=x;way[k]=j
                if mn[k]<delta:delta=mn[k];jj=k
            for k in range(n+1):
                if used[k]:u[p[k]]+=delta;v[k]-=delta
                else:mn[k]-=delta
            j=jj
            if p[j]==0:break
        while j:
            prev=way[j];p[j]=p[prev];j=prev
    primal=sum(cost[p[j]-1][j-1] for j in range(1,n+1));dual=sum(u[1:])+sum(v[1:]);slack=min(cost[i][j]-u[i+1]-v[j+1] for i in range(n) for j in range(n));assert abs(primal-dual)<1e-7 and slack>=-1e-7
    return dict(optimal_weight=w[0][0]-primal,dual_gap=abs(primal-dual),minimum_dual_slack=slack)

def independent_value(h,a):
    # Dictionary path recurrence independently checks the cardinality/wrap boundary.
    best=-float('inf')
    for first in [0,1]:
        states={(first,first):h[0]*first}
        for z in range(1,len(h)):
            nxt={}
            for (k,last),v in states.items():
                for bit in [0,1]:
                    if k+bit>a or bit and (last or z==len(h)-1 and first):continue
                    key=(k+bit,bit);nxt[key]=max(nxt.get(key,-float('inf')),v+bit*h[z])
            states=nxt
        best=max(best,max(v for (k,last),v in states.items() if k==a))
    return best

def certify_x():
    r.read(OUT/'SEALED_ASSIGN_plant_x.json');r.clock('Before fixed-bank primal-dual audit');rows=[]
    for item in r.read(OUT/'INPUTS_plant.json')['rows']:
        stem=item['id'];op=GEN/'outputs'/f'{stem}.x.assign.json';v=r.read(op);ct=r.read(GEN/'inputs'/f'{stem}.json')['ciphertext'];certificate=assignment_certificate(ct,v['bank']);assert abs(certificate['optimal_weight']-v['weighted_hits'])<1e-7
        rows.append(dict(id=stem,output=r.pin(op),certificate=certificate))
    r.put(OUT/'FIXED_BANK_CERTIFICATES.json',dict(status='PASS',rows=rows,method='Independent Python82x82reduced assignment; native83x83gauge result checked by feasible dual potentials and primal/dual equality. No search result or setting changed.',clock=r.clock('Fixed-bank primal-dual checkpoint')))
    print('Eight fixed-bank primal/dual certificates PASS',flush=True)

def characterize():
    r.read(OUT/'SEALED_STAGE1.json');r.clock('Before full-coverage differential characterization');rows=[]
    for item in r.read(OUT/'INPUTS_plant.json')['rows']:
        stem=item['id'];q=r.read(GEN/'inputs'/f'{stem}.json');tr=r.read(GEN/'truth'/f'{stem}.json');rk=tr['ring'];counts=Counter(b for row in tr['plaintext'] for b in row)
        for mode in ['a','b']:
            v=r.read(GEN/'outputs'/f'{stem}.{mode}.json');fin=r.read(GEN/'outputs'/f'{stem}.{mode}.joint.json');dif=differential(rk,v,q['ciphertext']);changed=[(j,z['time']) for j,row in enumerate(dif) for z in row['token_mismatches']]
            mismatch_freq=Counter(counts[tr['plaintext'][j][t]] for j,t in changed)
            rows.append(dict(id=stem,mode=mode,baseline_coverage=v['coverage'],different_tokens=len(changed),changed_token_global_letter_frequency=dict(sorted(mismatch_freq.items())),body_diagnostics=dif,final_minus_true_language=fin['language_score']-r.scoretext(tr['plaintext'],item['language'],q['a']),final_exact_plaintext=fin['raw']==tr['plaintext'],complete_selected_outranks_planted=fin['coverage']==1 and fin['language_score']>r.scoretext(tr['plaintext'],item['language'],q['a'])))
    r.put(OUT/'IDENTIFIABILITY.json',dict(rows=rows,interpretation='Different site sequences with full legal replay demonstrate that coverage does not identify the plaintext; this is stronger than unused-action or original-key gauge ambiguity. Differences can remain on the bank while action differences move unseen cards. Higher LM scores of wrong outputs diagnose the selected language objective under edited-source plants, not impossibility for every plaintext prior.',clock=r.clock('Full-coverage differential checkpoint')))

def audit():
    r.read(OUT/'CONTROLS_CHECKPOINT.json');r.clock('Before final independent audit');scope=r.read(OUT/'SCOPE.json')
    for p in scope['historical_pins']:assert r.pin(ROOT/p['path'])==p,p['path']
    for protocol in ['PROTOCOL_STAGE1.json','PROTOCOL_STAGE2.json']:
        for p in r.read(OUT/protocol)['pins']:assert r.pin(ROOT/p['path'])==p,p['path']
    inputs=[];outputs=[];names=[];assignments=[]
    for group,offset in [('plant',1000),('null',2000),('generic',3000)]:
        rng=random.Random(r.SEED+offset)
        for item in r.read(OUT/f'INPUTS_{group}.json')['rows']:
            stem=item['id'];lang=item['language'];c=r.corpus(lang);a=len(c['alphabet'])
            if group=='null':ct=r.null(rng)
            else:
                pt=r.source(c,rng);key=r.key(rng,a) if group=='generic' else r.single83(rng,a);ct=r.physical(key,pt);rk=r.ring_key(key) if group=='plant' else None
                assert r.read(GEN/'truth'/f'{stem}.json')==dict(plaintext=pt,key=key,ring=rk)
                if group=='generic':assert max(r.cycle_lengths(key['S']).values())<83
                else:
                    assert r.simulate(rk,ct)['coverage']==1
                    # Fresh supplied full-key native witness; no fitted names enter.
                    op=GEN/'outputs'/f'{stem}.full_check.json'
                    if not op.exists():r.coverage(stem,'full_check','check',GEN/'inputs'/f'{stem}.full',0)
                    assert r.read(op)['tokens']==r.simulate(rk,ct)['tokens']
            q=r.read(GEN/'inputs'/f'{stem}.json');assert q['ciphertext']==ct and r.pin(GEN/'inputs'/f'{stem}.json')==item['packet']
            assert r.pairs(ct)==r.PREFIX and list(map(len,ct))==r.LENGTHS;inputs.append(dict(id=stem,replayed=True,characters=sum(r.LENGTHS)))
            tags=['a','b','x','u'] if group=='plant' else ['u']
            for tag in tags:
                if tag in ['x','u']:
                    v=r.read(GEN/'outputs'/f'{stem}.{tag}.assign.json');r.verify(stem,v);assert v['phi'][0]==0
                    h=[0.]*83;total=0
                    for row in ct:
                        for t,cipher in enumerate(row):
                            w=r.math.exp(-t/25);h[(v['phi'][cipher]+t)%83]+=w;total+=w
                    value=sum(x*b for x,b in zip(h,v['bank']));assert abs(value-v['weighted_hits'])<1e-7 and abs(total-v['weighted_total'])<1e-7
                    if tag=='x':
                        fixed=next(row for row in r.read(OUT/'FIXED_BANK_CERTIFICATES.json')['rows'] if row['id']==stem);assert fixed['output']==r.pin(GEN/'outputs'/f'{stem}.x.assign.json');certificate=fixed['certificate'];assert abs(certificate['optimal_weight']-value)<1e-7
                    else:
                        optimum=independent_value(h,a);assert abs(optimum-value)<1e-7;certificate=dict(conditional_cycle_DP_gap=abs(optimum-value))
                    assignments.append(dict(id=stem,tag=tag,weighted_score_replayed=True,certificate=certificate))
                for suffix in ['', '.joint']:
                    v=r.read(GEN/'outputs'/f'{stem}.{tag}{suffix}.json');chk=r.verify(stem,v)
                    if tag in ['a','b']:
                        assert v['phi']==rk['phi']
                        if tag=='a':assert v['bank']==rk['bank']
                    if tag=='x':
                        assigned=r.read(GEN/'outputs'/f'{stem}.x.assign.json');assert v['phi']==assigned['phi'] and v['bank']==assigned['bank']
                    seal=r.read(OUT/'seals'/f'{stem}.{tag}.json' if tag in ['a','b'] else OUT/'seals'/f'{stem}.{tag}.pipeline.json');expected=seal['output'] if suffix else seal['baseline'];assert r.pin(GEN/'outputs'/f'{stem}.{tag}{suffix}.json')==expected
                    namepath=GEN/'outputs'/f'{stem}.{tag}.names.json'
                    if not suffix and namepath.exists():
                        nv=r.read(namepath);assert nv['missing']==0 and nv['raw']==nv['projected']
                        text=[[nv['mapping'][z] for z in row] for row in chk['tokens']];assert text==nv['raw']
                        assert sorted(nv['mapping'][z] for z in range(83) if v['bank'][z])==list(range(a))
                        assert abs(r.scoretext(text,lang,a)-nv['score'])<1e-7
                        ordinary=ordinary_key(v,nv['mapping']);assert r.legal(ordinary) and r.physical(ordinary,text)==ct
                        names.append(dict(id=stem,tag=tag,kind='baseline_names',ordinary_physical_reencryption=True))
                    if suffix and v['covered']==sum(r.LENGTHS):
                        ordinary=ordinary_key(v,v['mapping']);assert r.legal(ordinary) and r.physical(ordinary,v['raw'])==ct
                        names.append(dict(id=stem,tag=tag,kind='selected_joint',ordinary_physical_reencryption=True))
                    outputs.append(dict(id=stem,tag=tag,suffix=suffix,covered=chk['covered'],legal=True,independent_simulation=True))
    journal=[json.loads(s) for s in (OUT/'CLOCK.jsonl').read_text().splitlines()];assert journal[0]['initial']>=0 and max(v.get('active_seconds',0) for v in journal)<14400
    stage1=[v for v in journal if v.get('stage')=='Stage1 characterization and plaintext reveal checkpoint'];assert len(stage1)==1 and stage1[0]['active_seconds']<3600
    r.put(OUT/'AUDIT.json',dict(status='PASS',regenerated_packets=len(inputs),characters=len(inputs)*sum(r.LENGTHS),ring_outputs=len(outputs),complete_named_physical_reencryptions=len(names),supplied_full_key_controls=8,assignment_scores=len(assignments),inputs=inputs,outputs=outputs,named=names,assignment_checks=assignments,historical_pins_unchanged=True,frozen_sources_binaries_unchanged=True,clock_rows_valid=len(journal),clock=r.clock('Final independent audit checkpoint')))
    print('Audit PASS',len(inputs),'packets',len(outputs),'outputs',len(names),'physical plaintexts',flush=True)

def summary():
    r.clock('Before compact summary');s=r.read(OUT/'SUMMARY.json');stage1=r.read(OUT/'RESULTS_STAGE1.json')['rows'];diagnosis=r.read(OUT/'IDENTIFIABILITY.json')['rows'];stats={}
    def rng(rows,key):return [min(v[key] for v in rows),max(v[key] for v in rows)]
    for mode in ['a','b']:
        rows=[v for v in stage1 if v['mode']==mode]
        stats[mode]=dict(full=sum(v['coverage']==1 for v in rows),baseline_full=sum(v['baseline_coverage']==1 for v in rows),baseline_exact_output=sum(v['baseline_exact_tokens'] for v in rows),baseline_exact_plaintext=sum(v.get('baseline_exact_plaintext',False) for v in rows),exact_output=sum(v['exact_output'] for v in rows),exact_plaintext=sum(v['exact_plaintext'] for v in rows),correct=sum(v['correct'] for v in rows),baseline_mismatch_range=rng(rows,'baseline_different_sites'),coverage_range=rng(rows,'coverage'),baseline_seconds=rng(rows,'baseline_seconds'),wrong_complete_outranks_true=sum(v['complete_selected_outranks_planted'] and not v['final_exact_plaintext'] for v in diagnosis if v['mode']==mode))
    for tag in ['x','u']:
        rows=s['rows']['plant_'+tag];final_counts=[]
        for row in rows:
            v=r.read(GEN/'outputs'/f"{row['id']}.{tag}.joint.json");truth=r.read(GEN/'truth'/f"{row['id']}.json")['ring']['phi'];final_counts.append(max(sum((x-k)%83==y for x,y in zip(v['phi'],truth)) for k in range(83)))
        stats[tag]=dict(exact_phi=sum(v['exact_phi'] for v in rows),phi_correct_range=rng(rows,'correct_phi'),final_exact_phi=sum(n==83 for n in final_counts),final_phi_correct_range=[min(final_counts),max(final_counts)],full=sum(v['physical_complete'] for v in rows),exact_output=sum(v['exact_output'] for v in rows),exact_plaintext=sum(v['exact_plaintext'] for v in rows),coverage_range=rng(rows,'coverage'),assignment_seconds=rng(rows,'assignment_seconds'),weighted_range=rng(rows,'weighted_coverage'),selected_outscores_true=sum(v['weighted_coverage']>v['true_assignment_weighted']+1e-8 for v in rows),per_language={lang:sum(v['exact_plaintext'] for v in rows if v['language']==lang) for lang in ['en','fi']})
    comparisons={}
    for lang in ['en','fi']:
        comparisons[lang]={}
        for group in ['plant','null','generic']:
            rows=[v for v in s['rows'][group+'_u'] if v['language']==lang];comparisons[lang][group]=dict(coverage_range=rng(rows,'coverage'),coverage_mean=statistics.mean(v['coverage'] for v in rows),lm_range=rng(rows,'language_per_character'),lm_mean=statistics.mean(v['language_per_character'] for v in rows),full=sum(v['physical_complete'] for v in rows))
    assert not s['gate_plaintext_prerequisite'],'If this assertion fires, inspect null separation and write the requested frozen draft; do not declare not-ready automatically.'
    r.put(OUT/'COMPACT_SUMMARY.json',dict(stages=stats,distributions=comparisons,gate_ready=False,gate_drafted=False,exact_plaintext_by_language=stats['u']['per_language'],clock=r.clock('Compact summary checkpoint')))
    print(json.dumps(dict(stages=stats,distributions=comparisons)),flush=True)

def report():
    s=r.read(OUT/'COMPACT_SUMMARY.json');a=s['stages'];raw=r.read(OUT/'SUMMARY.json');cl=r.clock('Report checkpoint');diag=r.read(OUT/'IDENTIFIABILITY.json')['rows'];stage1=r.read(OUT/'RESULTS_STAGE1.json')['rows'];audit=r.read(OUT/'AUDIT.json')
    pct=lambda x:f'{100*x:.2f}%'
    span=lambda p,fn=lambda x:f'{x:.3f}':'–'.join(fn(x) for x in p)
    text=f'''# Ring assignment solver — October 27, 2026

**Not gate-ready.** The nothing-supplied pipeline recovers {a['u']['exact_plaintext']}/8 exact plaintexts (English {a['u']['per_language']['en']}/4, Finnish {a['u']['per_language']['fi']}/4). No recovery-gate protocol is drafted or run. No Eye input is read, hashed or fitted; no new cipher SIGNAL, Tier2 promotion or family exclusion follows.

## Scope, clock and preservation

Owner/orchestrator Tier1 direction, conservative start **2026-10-27 18:31:00 UTC**, cap **14,400 measured awake seconds**, including closeout. Stage1 has a separate **3,600-second maximum from that start**. This report checkpoint is **{cl['utc']}**, **{cl['active_seconds']:.3f} awake seconds**, wall-minus-awake **{cl['wall_minus_awake_seconds']:.6f} seconds**. Windows QueryUnbiasedInterruptTime measures later intervals; the initial conservative interval is fully charged. Four task-owned workers per physical batch; per-case times are elapsed awake under shared load, not CPU time. Assignment/CP initialization is sequential, CP uses two own threads. Native workers request ES_CONTINUOUS|ES_SYSTEM_REQUIRED and reset on exit. No power/event logs or cause audit.

All task/temp/cache/build/new truth writes are repository-local and bulk stays ignored. One agent, no subagents. No install/download, historical answer/private fixture, game/saves/login, contact/external post, other-process intervention or persistent settings change. Historical sources/receipts and the owner's exact-plaintext gate remain unchanged. Commit/push is the requested closeout. Exact inputs and owned paths are in [SCOPE.json](../results/ring_assignment_solver_20261027/SCOPE.json); checkpoints are in [CLOCK.jsonl](../results/ring_assignment_solver_20261027/CLOCK.jsonl).

## Model and synthetic source

The verified ring emits first, advances every card by+1 on83sites, then applies the read site's fixed identity/single swap. Exactly27English/30Finnish sites form an independent bank; each action must also keep T_r(r+1) outside the bank. Phi is a bijection with phi(0)=0. Every proposal replays all occurrences of every action. A miss counts zero and applies identity; it is a heuristic partial trajectory, never a physical plaintext or a language-filled token.

Eight new plants (4EN/4FI),1,027characters each, retain all nine lengths and all36 exact opening relationships. Seeds are frozen before the draws. The historical all-template char/.12 Poisson-edit law and two public books/frozen4gram tables are reused. This is a same-source development prior, not independent-corpus validation. New answers are separate from explicit worker inputs under the same OS user; this is not security isolation. Both supplied cohorts seal before any truth reveal; later rungs reuse the same plants for component diagnosis. Both null cohorts seal before final pipeline comparisons. [Stage1 protocol](../results/ring_assignment_solver_20261027/PROTOCOL_STAGE1.json), [stage2/null protocol](../results/ring_assignment_solver_20261027/PROTOCOL_STAGE2.json).

## 1. Why full coverage does not identify the text

Coverage tests whether a moving observed card lands somewhere in the read bank. It does not distinguish which occupied site it reaches. Different legal swap tables can move unseen cards differently, then send occasional observed cards to different occupied sites while retaining100%coverage. Those are different token sequences, beyond unused-key or slot-name gauge ambiguity. Swaps may diverge before the first changed output because they initially affect unobserved cards. Exact differential card-state histories and every changed baseline read position are recorded in [IDENTIFIABILITY.json](../results/ring_assignment_solver_20261027/IDENTIFIABILITY.json); no claim of impossibility for every language/source prior follows.

The baseline uses the unchanged language-free solver with300awake seconds/case, early100%stop. Complete baseline tokens receive ordinary30s4gram substitution naming. Joint refinement continues180s even at full coverage, with12tempered replicas and objective **50×covered +4gram log probability**. Missing tokens contribute−12 and reset the LM history; they are never projected. It proposes both name transpositions and legal swap changes (plus bank changes when phi alone is supplied). Selection is maximum coverage, then language score. The whole comparison is fixed before plants; truth does not guide any selected output.

The phi-only baseline initializes its bank with the historical exact independent-set objective weighted by1+4exp(−t/25). The new assignment rungs below use the orchestrator's pure exp(−t/25) objective. These are declared component methods, not a post-answer weight change.

| Supplied components | Baseline full / exact unnamed | Baseline changed site positions | Joint full / exact unnamed | Exact selected plaintext | Correct characters |
| --- | ---: | ---: | ---: | ---: | ---: |
'''
    for tag,label in [('a','phi and bank'),('b','phi only')]:
        z=a[tag];text+=f"| {label} | {z['baseline_full']}/8 / {z['baseline_exact_output']}/8 | {span(z['baseline_mismatch_range'],str)} | {z['full']}/8 / {z['exact_output']}/8 | {z['exact_plaintext']}/8 | {z['correct']}/8,216 ({100*z['correct']/8216:.2f}%) |\n"
    for tag in ['a','b']:
        positions=[v['time'] for row in diag if row['mode']==tag for body in row['body_diagnostics'] for v in body['token_mismatches']]
        if positions:text+=f"\nIn rung{tag}, the baseline differs at **{len(positions)}read positions across8,216characters**, reset times **{min(positions)}–{max(positions)}** (zero-based); **{sum(t>=83 for t in positions)}** occur at t≥83 and **{sum(t<20 for t in positions)}** in the first20. These are late sparse token forks, while earlier swaps can already differ on unobserved cards.\n"
    text+='\nThe target was at least6/8 exact plaintexts. '+('It was not reached.' if max(a['a']['exact_plaintext'],a['b']['exact_plaintext'])<6 else 'See the individual rungs above.')+f" Joint search chooses wrong complete texts with higher4gram scores than the planted text in **{a['a']['wrong_complete_outranks_true']}/8** phi/bank cases and **{a['b']['wrong_complete_outranks_true']}/8** phi-only cases. Baseline naming had **{a['a']['baseline_exact_plaintext']}/8** and **{a['b']['baseline_exact_plaintext']}/8** exact texts respectively; joint optimization loses the single exact phi-only baseline (plant_en_2), selecting a higher-scoring one-character error. Thus language search does not remove the edited-source/rare-name ambiguity, and stronger maximization of this score can reduce exact recovery. Higher wrong scores are evaluator-only diagnostics, not permission to retune these cases. [Per-case results](../results/ring_assignment_solver_20261027/RESULTS_STAGE1.json).\n"
    text+='\n| Case | Rung | Baseline site differences | Final coverage | Exact output | Exact text | Correct /1,027 | Selected−true4gram score |\n| --- | --- | ---: | ---: | --- | --- | ---: | ---: |\n'
    for v in stage1:text+=f"| {v['id']} | {v['mode']} | {v['baseline_different_sites']} | {pct(v['coverage'])} | {v['exact_output']} | {v['exact_plaintext']} | {v['correct']} | {v['language_score']-v['planted_language_score']:.3f} |\n"
    text+='''
## 2. Alternating exact assignment and independent-bank DP

For a label c and proposed initial coordinate y, use **sum over its observed times t of exp(−t/25)·1[(y+t)mod83∈X]**. Time is the full time since each body reset; only the coordinate arithmetic is modulo83. Fixed X gives an83×83maximum-weight assignment, solved exactly by Hungarian with phi(0)=0. Fixed phi gives site hit weights and an exact cardinality27/30independent-set DP on the cycle, including the wrap edge. The two conditional optimizations are exact; alternating them is not a proof of joint optimality and the pure-progressive score ignores actual disturbances.

The X-supplied rung receives the bank alone and identity coordinates; no planted phi is passed to its worker. One exact assignment is sufficient. The nothing-supplied rung gets the first feasible pure-progressive CP solution on reset horizons24/16/12/8/4/2 (10s each/max60s) as the first start; subsequent random phi starts get a DP bank. Alternate at most40iterations until no improvement, with many restarts for60awake seconds/case. No truth or LM enters this initializer. Then run the same300scoverage/30scomplete-naming/180sjoint pipeline. X-supplied freezes recovered phi and supplied bank; nothing-supplied allows all components to change.

| Initializer rung | Exact phi up to rotation | Correct of83 range | Assignment seconds (CP separate) | Full physical coverage | Exact unnamed output | Exact plaintext |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
'''
    for tag,label in [('x','X supplied'),('u','Nothing supplied')]:
        z=a[tag];text+=f"| {label} | {z['exact_phi']}/8 | {span(z['phi_correct_range'],str)} | {span(z['assignment_seconds'])} | {z['full']}/8 | {z['exact_output']}/8 | {z['exact_plaintext']}/8 |\n"
    cp_times=[v['initialization']['awake_seconds'] for v in r.read(OUT/'SEALED_ASSIGN_plant_u.json')['rows']]
    text+=f"\nThe fixed-bank assignment takes **{1000*a['x']['assignment_seconds'][0]:.3f}–{1000*a['x']['assignment_seconds'][1]:.3f}milliseconds**. Nothing-supplied CP first-start overhead is separately **{min(cp_times):.3f}–{max(cp_times):.3f}seconds/case**, in addition to the60sassignment search; all time is charged to the global awake cap.\n"
    text+=f"\nAfter physical refinement, exact phi is **{a['x']['final_exact_phi']}/8** with X supplied (coordinates frozen) and **{a['u']['final_exact_phi']}/8** with nothing supplied; the latter's best-rotation coordinate matches range **{span(a['u']['final_phi_correct_range'],str)}/83**. These final coordinates are evaluated separately from the assignment initializer.\n"
    text+=f"\nSelected weighted coverage exceeds the planted-coordinate pure score in **{a['x']['selected_outscores_true']}/8** X-supplied and **{a['u']['selected_outscores_true']}/8** nothing-supplied cases. On the X-supplied rung the assignment is globally optimal for the declared fixed bank and gauge: a better wrong score is an objective limitation, not lack of random restarts. With X unknown, global joint optimality is not claimed. Exact phi requires all83coordinates after a single common rotation; partial matching earns no gate credit.\n"
    text+='\n| Case | Rung | Phi correct /83 | Weighted coverage | Raw early0–15 | Raw early0–23 | Full physical coverage | Assignment seconds /restarts |\n| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |\n'
    for tag in ['x','u']:
        for v in raw['rows']['plant_'+tag]:
            e=v['early_coverage'];text+=f"| {v['id']} | {tag} | {v['correct_phi']} | {pct(v['weighted_coverage'])} | {e['16'][0]}/{e['16'][1]} | {e['24'][0]}/{e['24'][1]} | {pct(v['coverage'])} | {v['assignment_seconds']:.4f} /{v['assignment_restarts']} |\n"
    text+='\nFull per-case early horizons8/16/24/40/83/136, LAP timings/iterations, coordinate rotation, final coverage and exact-output/plaintext checks are in [X supplied](../results/ring_assignment_solver_20261027/RESULTS_plant_x.json) and [nothing supplied](../results/ring_assignment_solver_20261027/RESULTS_plant_u.json). Early coverage here is the declared no-swap assignment score, not a physical decode.\n'
    text+='''
## 3. Matched null distributions

Eight random no-double tries and eight generic multi-cycle near-class plants (four per alphabet) retain the same lengths and exact opening tree. Generic controls use the same half-active legal swaps and source, while their common shuffle has multiple cycles; draws are checked without resampling. Random tries do not preserve all symbol/bigram counts. Every control gets identical pure CP start,60sassignment,300scoverage,30snaming if complete,180sjoint, worker count, scoring and selection as the nothing-supplied plants. Incomplete baselines start joint search with a seeded random bijection; naming fills no missing sites. Times include early coverage stops if reached, so equal budgets mean equal caps/stopping rules.

| Alphabet | Cohort | Final coverage range /mean | LM nats per character range /mean | Complete physical texts |
| --- | --- | --- | --- | ---: |
'''
    for lang in ['en','fi']:
        for group in ['plant','null','generic']:
            v=s['distributions'][lang][group];text+=f"| {lang} | {group} | {span(v['coverage_range'],pct)} /{pct(v['coverage_mean'])} | {span(v['lm_range'])} /{v['lm_mean']:.3f} | {v['full']}/4 |\n"
    for lang in ['en','fi']:
        p=s['distributions'][lang]['plant']
        for group in ['null','generic']:
            n=s['distributions'][lang][group];cg=100*(p['coverage_range'][0]-n['coverage_range'][1]);lg=p['lm_range'][0]-n['lm_range'][1]
            text+=f"\n{lang} plant minimum minus {group} maximum: **{cg:.2f}coverage percentage points**, **{lg:.3f}LM nats/character**. A negative value means overlapping or reversed marginal ranges; no joint separator is inferred.\n"
    cov_sep=all(s['distributions'][lang]['plant']['coverage_range'][0]>s['distributions'][lang][group]['coverage_range'][1] for lang in ['en','fi'] for group in ['null','generic'])
    lm_sep=all(s['distributions'][lang]['plant']['lm_range'][0]>s['distributions'][lang][group]['lm_range'][1] for lang in ['en','fi'] for group in ['null','generic'])
    text+=f"\nAcross both languages and both control types, strictly ordered marginal coverage ranges: **{cov_sep}**; strictly ordered marginal language-score ranges: **{lm_sep}**. These are finite observed ranges, with no fitted cutoff or population guarantee.\n"
    text+='''
LM values on incomplete trajectories include the fixed missing-token penalty and are diagnostic scores, not scores of valid readable plaintexts. Compare distributions within alphabet; there is no frozen readability/coverage threshold or universal null bound here. Optimized coverage and LM gaps on these small development cohorts do not authorize an Eye run. [All per-case distributions](../results/ring_assignment_solver_20261027/SUMMARY.json).

## 4. Gate decision and verification

**Not gate-ready.** Nothing-supplied plus selected naming fails the required at least3/4exact plaintexts separately per language. The method has both a coordinate-objective gap and a naming-objective gap. Because language optimization discarded an exact baseline even with coordinates supplied, the next proposed task first tests whether the planted source and key priors distinguish the changed token sequences among the observed legal full-coverage alternatives; this extends the earlier rare-name orbit diagnosis; no such new experiment is started here. No recovery-gate protocol is drafted, no actual-input command is made, and no Eye fit is authorized. Supplied coordinates, approximate text, unnamed equivalence and100%coverage of a different plaintext do not count as owner-gate success. Heuristic capped searches remain UNKNOWN for family exclusion.

'''
    text+=f"Independent audit: **{audit['regenerated_packets']}seed-replayed packets/{audit['characters']}characters**, **{audit['ring_outputs']}ring outputs**, **{audit['complete_named_physical_reencryptions']}complete named outputs** additionally re-encrypted by the ordinary physical-deck model, eight supplied-full-key witnesses, and all weighted assignment scores replayed. Hungarian and cycle DP pass120paired tiny exhaustive checks with zero error. Historical/frozen pins remain unchanged. [Audit](../results/ring_assignment_solver_20261027/AUDIT.json), [finite oracles](../results/ring_assignment_solver_20261027/FINITE_ORACLES.json), [manifest](../results/ring_assignment_solver_20261027/GENERATED_MANIFEST.json), [reproduction](../results/ring_assignment_solver_20261027/REPRODUCE.md).\n\n"
    text+='A Windows default-codec edit damaged only report-template text before any final documents were written. It was repaired with explicit UTF8; seven scientific function ASTs were checked unchanged, and the intermediate source is retained ignored. [Correction receipt](../results/ring_assignment_solver_20261027/DOCUMENTATION_CORRECTION.json). Existing dependency versions are recorded in [DEPENDENCIES.json](../results/ring_assignment_solver_20261027/DEPENDENCIES.json); nothing was installed.\n\n'
    text+='The initial adapter build stopped on a nested-main macro collision before any plants were drawn. The corrected build uses a byte-preserved historical definitions prefix in an ignored include; no historical source changed. Later controller additions only sanitize bank-only inputs, add diagnostics/orchestration and closeout. Search C++/binaries remain frozen. No gate or target result is regraded. Checks are in CHECKS.json.\n\n**NEXT:** Test whether the planted source and key priors identify the correct token sequence among full-coverage swap alternatives, with coordinates and readers supplied. New owner/orchestrator direction required; not started here. The suppression-counter task remains retired.\n'
    (ROOT/'notes/RING_ASSIGNMENT_SOLVER_20261027.md').write_text(text,encoding='utf8',newline='\n')

def manifest():
    r.clock('Before generated artifact manifest');paths=[]
    for name in ['ring.exe','ring.build.retry.log','ring.build.log','assignment.exe','assignment.build.log','assignment.build.retry.log','ring_coverage_definitions.inc','naming.exe','naming_combined.cpp','naming.build.log','closeout_before_encoding_repair.py']:paths.append(GEN/'native'/name)
    for group in ['plant','null','generic']:
        for item in r.read(OUT/f'INPUTS_{group}.json')['rows']:
            stem=item['id'];paths += [GEN/'inputs'/f'{stem}.{ext}' for ext in ['json','txt','full','a','b']]
            if group!='null':paths.append(GEN/'truth'/f'{stem}.json')
            tags=['a','b','x','u'] if group=='plant' else ['u']
            for tag in tags:
                paths += [GEN/'inputs'/f'{stem}.{tag}.{ext}' for ext in ['tokens','coords','mapping','joint','assign','clean','bank_only']]
                paths += [GEN/'outputs'/f'{stem}.{tag}.{ext}' for ext in ['json','log','names.json','names.log','joint.json','joint.log','assign.json','assign.log']]
            if group=='plant':paths += [GEN/'outputs'/f'{stem}.full_check.{ext}' for ext in ['json','log']]
    paths=sorted(set(p for p in paths if p.exists()));rows=[r.pin(p) for p in paths]
    r.put(OUT/'GENERATED_MANIFEST.json',dict(files=rows,total_files=len(rows),total_bytes=sum(p['bytes'] for p in rows),note='Exact constructed owned-path inventory only; no broad results/raw/truth discovery. Bulk retained ignored; no plaintext/binary archive committed.',clock=r.clock('Manifest checkpoint')))

def documents():
    s=r.read(OUT/'COMPACT_SUMMARY.json');a=s['stages'];cl=r.clock('Before ledger and owner closeout update')
    null_range=[100*min(s['distributions'][lang]['null']['coverage_range'][0] for lang in ['en','fi']),100*max(s['distributions'][lang]['null']['coverage_range'][1] for lang in ['en','fi'])]
    generic_range=[100*min(s['distributions'][lang]['generic']['coverage_range'][0] for lang in ['en','fi']),100*max(s['distributions'][lang]['generic']['coverage_range'][1] for lang in ['en','fi'])]
    pre=f'''On October 27, we tested language-aware swap search and exact assignment of ring coordinates on fresh simulations.
Full coverage allowed different read-site sequences; language refinement recovered {a['a']['exact_plaintext']}/8 exact texts with coordinates and readers supplied, and {a['b']['exact_plaintext']}/8 with coordinates alone.
The assignment method recovered {a['x']['exact_phi']}/8 coordinate maps with readers supplied and {a['u']['exact_phi']}/8 with nothing supplied; the end-to-end unknown pipeline recovered {a['u']['exact_plaintext']}/8 exact texts.
Matched random and multi-cycle controls measured finite coverage and language-score gaps; no Eye input was read or fitted and the method is not gate-ready.
The next proposed task tests whether the planted source and key priors distinguish the correct token sequence among full-coverage swap alternatives with coordinates and readers supplied.

## Ring assignment solver — October 27

Owner/orchestrator Tier1; conservative start18:31:00UTC, four-hour measured awake cap including closeout; first stage capped at60minutes. [Report](RING_ASSIGNMENT_SOLVER_20261027.md), [compact summary](../results/ring_assignment_solver_20261027/COMPACT_SUMMARY.json), [reproduction](../results/ring_assignment_solver_20261027/REPRODUCE.md). One agent/no subagents. Synthetic only; historical sources/receipts and owner exact-plaintext gate preserved. No Eye read/hash/fit, Tier2 promotion, new cipher SIGNAL or gate credit.

| Tier1 hypothesis | Expected observation /test | Verdict /numerical line |
| --- | --- | --- |
| Language identifies the full-coverage swap alternatives. | Fresh4EN4FI supplied phi/bank and phi-only;300scoverage,30snaming,180sjoint50hits+4gram search, both cohorts sealed before reveal. | **NOTHING for reliable exact recovery /AMBIGUITY:**a/b exact texts {a['a']['exact_plaintext']}/{a['b']['exact_plaintext']}of8; full coverage {a['a']['full']}/{a['b']['full']}of8; exact unnamed {a['a']['exact_output']}/{a['b']['exact_output']}of8. Different valid site sequences and wrong higher-LM names distinguish coverage from plaintext. |
| Exact Hungarian assignment recovers phi with bank X supplied. | w(t)=exp(−t/25); exact83label assignment with gaugephi(0)=0; then same physical pipeline with recovered phi/X frozen. | **CALIBRATION /OBJECTIVE GAP:**{a['x']['exact_phi']}/8exact phi, {a['x']['phi_correct_range'][0]}–{a['x']['phi_correct_range'][1]}/83correct; {a['x']['selected_outscores_true']}/8wrong selected pure scores exceed true; {a['x']['exact_plaintext']}/8exact text. |
| Alternating exact phi/X steps bootstrap an unknown disturbed key. | Hungarian +exact cardinality independent-cycle DP,60srandom restarts, first pure CP start;300scoverage+30scomplete naming+180sjoint. | **NOTHING for recovery /UNKNOWN for exclusion:**{a['u']['exact_phi']}/8exact phi; coverage {100*a['u']['coverage_range'][0]:.2f}–{100*a['u']['coverage_range'][1]:.2f}%; {a['u']['exact_plaintext']}/8exact texts (EN{s['exact_plaintext_by_language']['en']}/4,FI{s['exact_plaintext_by_language']['fi']}/4). |
| Identical null pipeline separates true single cycles. |8no-double random+8generic multi-cycle near-class plants, identical lengths/opening tree, initializer/search caps/objective and selection; per-language final coverage/LM distributions. | **CALIBRATION ONLY:**random{null_range[0]:.2f}–{null_range[1]:.2f}%,generic{generic_range[0]:.2f}–{generic_range[1]:.2f}%coverage; see per-language LM ranges. No valid-text threshold selected, population exclusion or owner-gate credit. |
| Component search and initializer are correctly implemented. | Exhaustive tiny assignment/DP oracles, seed replay, explicit moving ring and ordinary physical re-encryption, supplied-key controls. | **CALIBRATION PASS:**120paired finite tests/zeroerror;24packets/24,648characters;8full-key controls; all frozen/historical pins unchanged. |

Checkpoint{cl['active_seconds']:.3f}awake seconds; closeout remains within same4hcap. All task/temp/cache writes repository-local; no install/download/private fixture/historical answer/game/saves/login/contact/external post/other-process intervention/settings/power or event logs. **NOT GATE-READY:**no gate drafted/run. **NEXT:** Test whether the planted source and key priors identify the correct token sequence among full-coverage swap alternatives, with coordinates and readers supplied. Requires new direction; not started here. Suppression counter stays retired.

## Previous daily summary: ring coverage

'''
    p=ROOT/'notes/IDEAS.md';p.write_text(pre+p.read_text(encoding='utf8'),encoding='utf8',newline='\n')
    p=ROOT/'README.md';old=p.read_text(encoding='utf8');head=f"# Noita Eye Messages\n\n**Unsolved; the ring assignment method is not gate-ready.** The [assignment report](notes/RING_ASSIGNMENT_SOLVER_20261027.md) tests exact Hungarian coordinate assignment, independent-cycle bank optimization and language-aware swap search on fresh simulations. Full coverage can admit different legal token sequences; supplied-coordinate joint naming recovers {a['a']['exact_plaintext']}/8 exact texts. Bank-supplied and entirely unknown assignment recover {a['x']['exact_phi']}/8 and {a['u']['exact_phi']}/8 coordinate maps. The unknown pipeline recovers {a['u']['exact_plaintext']}/8 exact plaintexts; matched random/multi-cycle controls give no recovery authorization. No Eye input was read, hashed or fitted and no gate was drafted/run. Next proposed task: test source/key-prior identifiability of full-coverage token sequences with coordinates and readers supplied.\n";p.write_text(head+old[old.index('\n## Earlier'):],encoding='utf8',newline='\n')
    p=ROOT/'AGENTS.md';old=p.read_text(encoding='utf8');mark='# Completed: ring coverage solver, October 27, 2026.';pos=old.index(mark)
    block=f'''# Completed: ring assignment solver, October 27, 2026.

Owner/orchestrator Tier1; conservative start18:31:00UTC, four-hour measured awake cap;
first identifiability/language stage under60minutes. Fresh4EN4FI supplied phi/bank
and phi-only: full coverage admits different legal site sequences; joint language
search recovers{a['a']['exact_plaintext']}/{a['b']['exact_plaintext']}of8exact texts, {a['a']['exact_output']}/{a['b']['exact_output']}of8exact unnamed outputs.
Hungarian exact phi with X supplied:{a['x']['exact_phi']}/8exact, {a['x']['phi_correct_range'][0]}–{a['x']['phi_correct_range'][1]}/83correct;
wrong selected pure scores exceed planted in{a['x']['selected_outscores_true']}/8. Unknown alternating exact
assignment/cycleDP+pureCP start:{a['u']['exact_phi']}/8exact phi; finalcoverage
{100*a['u']['coverage_range'][0]:.2f}–{100*a['u']['coverage_range'][1]:.2f}%, {a['u']['exact_plaintext']}/8exact plaintext (EN{s['exact_plaintext_by_language']['en']}/4,FI{s['exact_plaintext_by_language']['fi']}/4).
Eight no-double/eight generic multi-cycle controls use identical unknown pipeline;
finite coverage/LM distributions only, no selected threshold or owner-gate credit.
120paired tiny exhaustive checks,24seed-replayed packets,8full-key controls and
independent physical re-encryption pass; all historical/frozen pins preserved.
No Eye read/hash/fit, private fixture/historical answer/game/saves/login/download/
install/contact/external post/other-process intervention/settings/power or event logs.
All task/temp/cache writes repository-local; exact-plaintext owner gate unchanged.
Not gate-ready; no gate draft/run or new cipher SIGNAL/Tier2 promotion.
Report:notes/RING_ASSIGNMENT_SOLVER_20261027.md; compact receipts under
results/ring_assignment_solver_20261027/. Finish map/tests/artifact budget/commit/push.
Single proposed NEXT: Test whether the planted source and key priors identify
the correct token sequence among full-coverage swap alternatives, with coordinates
and readers supplied. Requires new direction; do not start here. Suppression counter stays retired.

'''
    p.write_text(old[:pos]+block+old[pos:],encoding='utf8',newline='\n')

def reproduce():
    text='''# Synthetic ring-assignment reproduction

This owner-directed Tier1 run starts conservatively at2026-10-27 18:31:00UTC and has one14,400measured-awake-second cap, including closeout. First-stage results must seal/reveal before3,600seconds from that start. Do not restart its clock or overwrite exclusive-create receipts. A separately authorized reproduction needs a new owned output directory, clock and fresh seeds. No command here accesses Eye input or runs an owner gate.

All input paths, owned paths and historical hashes are in SCOPE.json. Only explicit public corpora/frozen language tables and named source definitions are read. Historical Python is parsed with AST and only named functions loaded; its top-level code never executes. Existing repository-local OR-Tools is used; no install/download. Python uses-B; controller sets TEMP/TMP/PIP_CACHE_DIR/PYTHONDONTWRITEBYTECODE to this run's generated directories before child/build work. Standalone QA must use the same repository-local temp/cache environment.

The assignment binary is built from the new source and an ignored `ring_coverage_definitions.inc`, copied byte-for-byte from the historical coverage C++ prefix before main. This avoids the nested main-macro collision caught by the first failed build, which occurred before plant generation. Naming likewise prepends historical substitution definitions unchanged. Native Wake RAII requests system-required execution and resets on exit; per-case times use QueryUnbiasedInterruptTime, not CPU time.

Actual sequence:

```powershell
python -B scripts/ring_assignment_solver_20261027.py setup
# First setup stopped on compile-only main redefinition; corrected adapter and resumed.
python -B scripts/ring_assignment_solver_20261027.py stage1
# A separate task-owned continuation waited for RESULTS_STAGE1.json, then:
python -B scripts/ring_assignment_solver_20261027.py continuation
```

`setup` freezes stage1 before eight fresh plants, builds native components and validates120paired exhaustive tiny assignment/DP controls. `stage1` runs supplied-phi/bank and supplied-phi-only cohorts:300scoverage (early full stop),30sordinary naming for complete tokens,180sjoint language/swap search, four workers. Both cohorts seal before accuracy reveal. `continuation` waits only for this run's stage1 receipt, then freezes stage2, performs the X-supplied and nothing-supplied assignment/pipeline ladders, generates8random no-double and8generic multi-cycle controls, runs identical unknown pipelines, seals both cohorts, then evaluates. Stage2 reuses already evaluated plants for component diagnosis, not fresh validation. All new truth remains under owned generated/truth, never passed to workers. Input separation under a sharedOS user is not security isolation.

Stage2 X-supplied input is sanitized to identity phi plus bank only; the exact Hungarian solution overwrites every coordinate. Unknown initialization tries pure CP horizons24/16/12/8/4/2 at10s/max60s before60sHungarian/DP alternation, including random restarts. All times/seeds/settings and score conventions are in PROTOCOL_STAGE1/2.json. Deterministic input replay is audited; elapsed-limited stochastic outputs may differ with shared load/hardware. No main-case answer changes any frozen C++ search source/binary or null settings.

Closeout:

```powershell
python -B scripts/ring_assignment_closeout_20261027.py characterize
python -B scripts/ring_assignment_closeout_20261027.py certify_x
python -B scripts/ring_assignment_closeout_20261027.py audit
python -B scripts/ring_assignment_closeout_20261027.py summary
python -B scripts/ring_assignment_closeout_20261027.py reproduce
python -B scripts/ring_assignment_closeout_20261027.py report
python -B scripts/ring_assignment_closeout_20261027.py documents
python -B scripts/ring_assignment_closeout_20261027.py manifest
python -B scripts/build_research_map.py
node tests/test_research_map.cjs
git diff --check
# Stage only owned compact sources/reports/receipts; retain ignored bulk.
python -B scripts/check_artifact_budget.py
git commit
git push
```

No original historical source/receipt is overwritten. New binaries, keys/plaintext bulk, caches and logs remain ignored with exact SHA-256/size inventory. No external posting, game/saves/login, private fixture/historical answer, process/settings/power or event-log intervention. Gate readiness requires at least3/4exact unknown plaintexts separately EN/FI plus clean matched-null behavior. Only a frozen draft would be allowed on success; this run never executes an owner gate or fits actual input.
'''
    (OUT/'REPRODUCE.md').write_text(text,encoding='utf8',newline='\n')

def checks():
    r.clock('Before research-map build tests and staged artifact budget')
    for p in ['scripts/ring_assignment_solver_20261027.py','scripts/ring_assignment_closeout_20261027.py']:
        ast.parse((ROOT/p).read_text(encoding='utf8'))
    commands=[[sys.executable,'-B','scripts/build_research_map.py'],['node','tests/test_research_map.cjs'],['git','diff','--check'],['git','diff','--cached','--check'],[sys.executable,'-B','scripts/check_artifact_budget.py']];rows=[]
    for cmd in commands:
        v=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding='utf8');rows.append(dict(command=cmd,exit_code=v.returncode,stdout=v.stdout,stderr=v.stderr));assert v.returncode==0,rows[-1]
    r.put(OUT/'CHECKS.json',dict(status='PASS',python_syntax=True,commands=rows,clock=r.clock('Research-map tests artifact-budget checkpoint')))
    print('Map build,11map tests,diff checks,staged artifact budget PASS',flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
