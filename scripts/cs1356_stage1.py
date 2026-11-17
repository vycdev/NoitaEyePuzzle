"""Exact-selector checks, pre-grade freeze, sealed input-only selection and grading."""
from cs1356_selector import *

def tiny_check():
    clock('selector_correctness_before',True);checks=[]
    for seed in (1356001,1356002,1356003):
        n,a=7,3;key,_=keygen(seed,n,a);pt=[[1,2,0,2,1,1],[2,0,1,2,2],[0,1,2,1]];ct=encrypt(pt,key,n,a);p=dict(n=n,a=a,language='en',readers=readers(n,a),crib=pt,ciphertext=ct)
        inp=G/'inputs'/f'tiny_{seed}.txt';dest=G/'outputs'/f'tiny_{seed}.json';confidence_input(p,key,inp);assert timed([G/'confidence',inp,dest],f'tiny_{seed}',15)==0;conf=read(dest)
        assert conf['baseline_hits']==sum(map(len,pt))
        for row in conf['rows']:
            x=row['letter'];values=[]
            for candidate in itertools.permutations(range(n)):
                if defect(candidate) not in (0,2) or any((candidate[r]+1)%n==p['readers'][x] for r in p['readers']):continue
                k=dict(q=key['q'],T=[r[:] for r in key['T']]);k['T'][x]=list(candidate);score=sum(y==z for rr,ss in zip(encrypt(pt,k,n,a),ct) for y,z in zip(rr,ss));values.append((score,list(candidate)))
            assert len(values)==row['legal_candidates'] and max(v for v,r in values)==row['best_hits']
            assert max(v for v,r in values if r!=key['T'][x])==row['best_other_hits']
        # Introduce input-only inconsistency; compare joint cover optimum and
        # lexicographic choice against every70tiny binary block.
        statekey,_=keygen(seed+100,n,a);statekey['T'][2]=key['T'][2][:];statekey['q']=key['q'][:];statekey['q'][1],statekey['q'][5]=statekey['q'][5],statekey['q'][1];inp=G/'inputs'/f'tiny_bad_{seed}.txt';dest=G/'outputs'/f'tiny_bad_{seed}.json';confidence_input(p,statekey,inp);assert timed([G/'confidence',inp,dest],f'tiny_bad_{seed}',15)==0;cc=read(dest);out=dict(key=statekey);selected=exact_block(p,out,cc,sizes=(1,3));C,obs,_,_,_=observations(p,statekey)
        scoresB={v['letter']:v['score'] for v in selected['row_scores']};scoresN={v['origin']:v['score'] for v in selected['name_scores']};possible=[]
        for bs in itertools.combinations(range(1,a),1):
            for ns in itertools.combinations(range(n),3):
                if not all(o['matched'] or set(bs)&set(o['rows']) or {o['origin'],o['target_origin']}<=set(ns) for o in obs):continue
                score=sum(scoresB[x] for x in bs)+sum(scoresN[r] for r in ns);possible.append((score,bs,ns))
        assert possible;opt=max(v[0] for v in possible);best=min((bs,ns) for score,bs,ns in possible if score==opt)
        assert selected['objective']==opt and (tuple(selected['B']),tuple(selected['N']))==best
        # Independently check exact backward dependencies against forward decks.
        oldct=encrypt(pt,statekey,n,a)
        assert all(o['matched']==(oldct[o['body']][o['position']]==ct[o['body']][o['position']]) for o in obs)
        truthB={x for x in range(a) if statekey['T'][x]!=key['T'][x]};truthN={r for r in range(n) if statekey['q'][r]!=key['q'][r]}
        assert all(o['matched'] or truthB&set(o['rows']) or {o['origin'],o['target_origin']}<=truthN for o in obs)
        checks.append(dict(seed=seed,legal_row_counts=[r['legal_candidates'] for r in conf['rows']],counterfactual_maxima_equal=True,all_binary_blocks=70,feasible_blocks=len(possible),exact_optimum_and_tie_equal=True,dependency_forward_equal=True))
    dump('SELECTOR_CHECK',dict(status='PASS',rows=checks,binary=pin(G/'confidence'),source=pin(ROOT/'scripts/cs1356_confidence.cpp'),awake_seconds=clock('selector_correctness_after')))

def freeze():
    clock('stage1_freeze_before');assert read(R/'STAGE0.json')['status']=='PASS' and read(R/'SELECTOR_CHECK.json')['status']=='PASS'
    states=read(R/'DEV_STATES.json')['states'];cases=[dict(**{k:v for k,v in s.items() if k!='answer'},seed=135610000+i*100) for i,s in enumerate(states)]
    dump('FREEZE',dict(frozen_utc=utc(),task='CONFSEL1356',development_states=cases,synthetic_only=True,family='L1249 p29 A27, supplied readers, names/moves unknown; known449/1027; reset every message; emit then pull(T+1)',selector='Exact enumeration of every legal single-row replacement, with other moves/names fixed, maximizing all449known prefix hits. Exact naming-assignment regret and current matched-prefix support. Exact joint Boolean optimization selects16rows/13names, covers every inconsistent backward trajectory; lower-ID lexicographic tie break. Does not claim a sufficient full-prefix completion or unique original key.',row_score='100000*(best_other_row_prefix_hits-current_prefix_hits)+floor(100000/(1+matched_backward_path_cell_uses))',name_score='100000*(best_prefix_assignment_hits-best_assignment_fixing_this_current_name)+floor(100000/(1+current_name_matched_prefix_uses))',block=dict(rows=16,names=13,total=29,source='1350 Stage1 en0_s0/s1PLUS3 demonstrate16/13 and15/12;16/13 is largest demonstrated total.19/9 separately exists; no19/13 assumption.'),exact_optimization='CP-SAT num_search_workers1,10s per solve; OPTIMAL plus bound equality required; prefix trajectory clauses are exact necessary conditions only; all55lexicographic decisions must finish',confidence_cap_seconds=240,controls=dict(v2='Literal frozen1350block/name functions on unchanged start for iterations0through6, retaining RNG advancement; use iteration6, the first ranked12rowblock. Preserve its uncapped original name closure. No same-size claim for v2.',random='1024 independent uniform blocks per state,16of26move rows and13of29names; seeds135620000+i; same size as selector.'),stage1_go='All wrong rows AND all wrong names contained on>=3/8states, including>=1en0or1350freshEN; mean of row/name recall across eight strictly greater than v2 and random; truth only after all8blocks sealed',recall='Per-state row and name fractions; combined mean is mean((row_recall+name_recall)/2) across8; random averaged over1024blocks/state.',stage2=dict(on='Stage1GO only',cases=8,cap_seconds_per_arm=900,workers=2,refill_seconds=20,annealer_seconds=60,selector_seconds_included=True,annealer_pin=pin(G/'search'),refill_pin=pin(G/'refill'),control='literal1350v2loop same starts and caps; no reused old search arm',null='1350generated/ln1350/inputs/null_en1.json, same selector loop900s, no physical certificate and frozen unreadable',selection='highest-LM physical certificate if any; otherwise best unchanged1298 objective; refill accepted on improved objective; full budget even after physical certificate',go='>=4/8with>=1007/1027correct, legal exact all-nine physical replay and every residual equivalent;>=1en0or1350freshEN; control fewer; null uncertified/unreadable'),stage3=dict(on='Stage2GO plus>=6600seconds remain',fresh_generation=pin(R/'FRESH_GENERATION_FREEZE.json'),inputs=pin(R/'FRESH_INPUTS.json'),case_seconds=2400,plain_seconds=1200,selector_LNS_seconds=1200,maximum_worker_hours=5*2400/3600,otherwise='FRESH_HANDOFF.json with frozen protocol and worker-hours; no job request'),readability='Legal exact all-nine physical decode/re-encryption AND unknown-position frozen1298conditional4grammean>=-3.5',pins=[pin(ROOT/s) for s in ('scripts/cs1356_common.py','scripts/cs1356_selector.py','scripts/cs1356_stage1.py','scripts/cs1356_confidence.cpp','scripts/ln1350_lns.py','scripts/ln1350_lns_v2.py','scripts/ln1350_refill.cpp','scripts/tt1298_search.cpp')],confidence_binary=pin(G/'confidence'),source_safety='Workers export one packet and saved key only, code, frozen LM and confidence binary; no evaluator answers or historical run folders. Process separation, no OS isolation claim. No forbidden data or real Eye access.',workers=2,numerical_threads=1))
    checkpoint('freeze exact selector and stop rules before grading',extra=['scripts/cs1356_selector.py','scripts/cs1356_stage1.py','scripts/cs1356_confidence.cpp'])

def export(cfg):
    root=G/'workerroots'/cfg['tag'];(root/'scripts').mkdir(parents=True,exist_ok=True);wg=root/'generated/cs1356'
    for d in ('tmp','cache','inputs','outputs'):(wg/d).mkdir(parents=True,exist_ok=True)
    rr=root/'results/confsel_1356_20261117';rr.mkdir(parents=True,exist_ok=True);shutil.copyfile(R/'START.json',rr/'START.json')
    scripts=('cs1356_common.py','cs1356_selector.py','tq1283_common.py','tq1283_replay.py','ln1350_run.py','tq1283_child.py','ln1350_lns.py')
    for s in scripts:shutil.copyfile(ROOT/'scripts'/s,root/'scripts'/s)
    for name in ('confidence','lm_en.npz'):shutil.copyfile(G/name,wg/name)
    for field,name in [('packet','packet.json'),('state','state.json')]:
        data=read(ROOT/cfg[field]);data=data if field=='packet' else dict(key=data['key'],plaintext=data['plaintext'])
        write(wg/'inputs'/name,data)
    own=dict(cfg,packet='generated/cs1356/inputs/packet.json',state='generated/cs1356/inputs/state.json');cp=wg/'inputs/JOB.json';write(cp,own)
    assert not list(root.glob('**/answers'))
    return root,cp

def select_all():
    clock('stage1_select_before',True);f=read(R/'FREEZE.json')
    for receipt in f['pins']+[f['confidence_binary']]:assert pin(ROOT/receipt['path'])==receipt
    pending=f['development_states'][:];active=[];seals=[]
    try:
        while pending or active:
            while pending and len(active)<2:
                cfg=pending.pop(0);clock('launch_selector_'+cfg['tag'],True);base,cp=export(cfg);fd=(G/'tmp'/(cfg['tag']+'_selector.log')).open('w');beg=time.monotonic();c=subprocess.Popen([PY,'-B',str(base/'scripts/cs1356_selector.py'),str(cp)],cwd=base,stdout=fd,stderr=subprocess.STDOUT);active.append((c,cfg,base,fd,beg));event('WORKERS',dict(event='launch',tag=cfg['tag'],pid=c.pid,cap=850))
            for item in active[:]:
                c,cfg,base,fd,beg=item
                if c.poll() is None and time.monotonic()-beg>850:c.kill()
                if c.poll() is None:continue
                c.wait();fd.close();active.remove(item);event('WORKERS',dict(event='reap',tag=cfg['tag'],pid=c.pid,returncode=c.returncode,seconds=time.monotonic()-beg));assert c.returncode==0,(cfg['tag'],(G/'tmp'/(cfg['tag']+'_selector.log')).read_text()[-5000:])
                sp=base/'generated/cs1356/outputs'/(cfg['tag']+'_SELECTED.json');op=G/'outputs'/(cfg['tag']+'_SELECTED.json');shutil.copyfile(sp,op);selected=read(op);seals.append(dict(tag=cfg['tag'],selection=pin(op),B=selected['B'],N=selected['N'],v2_control=selected['v2_control'],seconds=time.monotonic()-beg));event('SEALS',seals[-1])
                print(json.dumps(dict(tag=cfg['tag'],selector_seconds=time.monotonic()-beg,B=selected['B'],N=selected['N'])),flush=True)
            if active:time.sleep(1)
    finally:
        for c,cfg,base,fd,beg in active:
            if c.poll() is None:c.kill()
            c.wait();fd.close();event('WORKERS',dict(event='reap',tag=cfg['tag'],pid=c.pid,returncode=c.returncode,exception=True))
    assert len(seals)==8;dump('STAGE1_SEALS',dict(sealed_utc=utc(),rows=seals,all_selections_sealed_before_grade=True,no_answers_exported=True));checkpoint('seal eight input-only selector blocks before truth grading',extra=['scripts/cs1356_stage1.py'])

def recall(B,N,wrongB,wrongN):
    rb=len(set(B)&set(wrongB))/len(wrongB) if wrongB else 1.;rn=len(set(N)&set(wrongN))/len(wrongN) if wrongN else 1.
    return dict(row_recall=rb,name_recall=rn,combined_recall=(rb+rn)/2,all_wrong_contained=set(wrongB)<=set(B) and set(wrongN)<=set(N))
def grade_all():
    clock('stage1_grade_before');seals=read(R/'STAGE1_SEALS.json');assert len(seals['rows'])==8;rows=[];specs={s['tag']:s for s in read(R/'DEV_STATES.json')['states']}
    for i,s in enumerate(read(R/'FREEZE.json')['development_states']):
        seal=next(r for r in seals['rows'] if r['tag']==s['tag']);assert pin(ROOT/seal['selection']['path'])==seal['selection'];sel=read(ROOT/seal['selection']['path']);p=read(ROOT/s['packet']);out=read(ROOT/s['state']);ans=read(ROOT/specs[s['tag']]['answer']);k=out['key'];wb=[x for x in range(1,p['a']) if k['T'][x]!=ans['key']['T'][x]];wn=[r for r in range(p['n']) if k['q'][r]!=ans['key']['q'][r]]
        got=recall(sel['B'],sel['N'],wb,wn);v2=recall(sel['v2_control']['B'],sel['v2_control']['N'],wb,wn);rng=random.Random(135620000+i);rr=[recall(rng.sample(range(1,p['a']),16),rng.sample(range(p['n']),13),wb,wn) for _ in range(1024)]
        random_rec={k:sum(r[k] for r in rr)/len(rr) for k in ('row_recall','name_recall','combined_recall','all_wrong_contained')}
        _,obs,freq,cells,goodcells=observations(p,k);wrongdiag=[]
        for x in wb:
            rs=next(r for r in sel['row_scores'] if r['letter']==x);wrongdiag.append(dict(rs,letter_name=ABC[x],selected=x in sel['B'],matched_constraint_count=sum(o['matched'] and x in o['rows'] for o in obs),conflict_constraint_count=sum(not o['matched'] and x in o['rows'] for o in obs),changed_cells_used_by_matched_paths=[r for r in cells[x] if k['T'][x][r]!=r and goodcells[x][r]],equivalent_row_alternatives=next(r['ties'] for r in read(ROOT/'generated/cs1356/workerroots'/s['tag']/'generated/cs1356/outputs'/(s['tag']+'_CONFIDENCE.json'))['rows'] if r['letter']==x)))
        ndiag=[dict(next(v for v in sel['name_scores'] if v['origin']==r),selected=r in sel['N']) for r in wn]
        row=dict(tag=s['tag'],wrong_rows=wb,wrong_names=wn,selected=dict(B=sel['B'],N=sel['N'],**got),v2=dict(**sel['v2_control'],**v2),random_same_size=dict(draws=1024,**random_rec),missed_rows=[x for x in wb if x not in sel['B']],missed_names=[r for r in wn if r not in sel['N']],row_diagnosis=wrongdiag,name_diagnosis=ndiag,baseline_grade=grade(p,ans,out),exact_selection_seconds=seal['seconds']);rows.append(row)
        print(json.dumps({k:row[k] for k in ('tag','selected','v2','random_same_size','missed_rows','missed_names')}),flush=True)
    mean=lambda arm,field:sum(r[arm][field] for r in rows)/8
    metrics={arm:{field:mean(arm,field) for field in ('row_recall','name_recall','combined_recall')} for arm in ('selected','v2','random_same_size')};contained=sum(r['selected']['all_wrong_contained'] for r in rows);hard=sum(r['selected']['all_wrong_contained'] for r in rows if r['tag'].startswith(('en0','fresh')));go=contained>=3 and hard>=1 and metrics['selected']['combined_recall']>max(metrics['v2']['combined_recall'],metrics['random_same_size']['combined_recall'])
    dump('STAGE1',dict(status='GO' if go else 'STOP',all_wrong_contained=contained,runs=8,hard_state_contained=hard,metrics=metrics,rows=rows,truth_only_after_seals=True,awake_seconds=clock('stage1_after')))
    checkpoint('Stage 1 '+('GO' if go else 'STOP')+' exact selector power check',extra=['scripts/cs1356_stage1.py'])
if __name__=='__main__':globals()[sys.argv[1]]()
