"""Sealed crib ladder with hidden member and strict matched puzzle nulls."""
from cs1122_sources import *
from cs1122_controls import compact
IDS=[31,99,197,253,301,345,407,459]
RUNGS=[151,52,18]
SHAPES=[[24,24,24,5,9,5,20,20,20],[2,2,2,5,9,5,9,9,9],[2]*9]
def freeze():
    clock('stage2_freeze_before_sources')
    write(R/'PILOT_FREEZE1122.json',dict(status='FROZEN_BEFORE_SOURCES_PLANTS_AND_OUTPUTS',members=IDS,hidden_prior='Uniform8member draw, common shuffled naming, balanced shuffled9/9/9lettermap; same four fresh plants across rungs. One distinct reserved prose book per plant.',rungs=RUNGS,shapes=SHAPES,seeds=dict(plants=list(range(1122200000,1122200004)),nulls=list(range(1122250000,1122250004)),gate=list(range(1122400000,1122400004)),gate_null=list(range(1122450000,1122450004)),Eye_null=list(range(1122300000,1122300004))),solver=pin(ROOT/'scripts/cs1122_native.cpp'),binary=pin(G/'cribshare'),source_law=pin(ROOT/'scripts/cs1122_sources.py'),menus=pin(R/'MENUS1122.json'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),true_cap_seconds=60,wrong_and_null_cap_seconds=10,node_cap=10000000,all_canonical_keys=True,probes=0,wrong_law='Eight real-menu and eight source-only1089decoy-menu cribs per plant/rung, each sampled without replacement using seed1122260000+100*rung_index+case. Omit exact true crib; no outcome selection. The inherited52-character menu has11real and11decoy entries; mixing8each supplies16distinct candidates without reweighting repeated entries. All sixteen are wrong relative to planted plaintext.',null_law='Strict1084parent null. Four cribs per null/rung: two real and two source-only1089decoy entries, sampled without replacement at seed1122270000+100*rung_index+case. Same cribs and parent used across8members.',POWERED='At rung:>=3/4plants true-member COMPLETE with true key kept and SELECTOR1076full text>=98%correct;>=90%of all512wrong-crib calls EMPTY; every trial member has>=3/4null parents with all4crib calls EMPTY. A cap is unresolved, not EMPTY. All4parents qualify first49mask/forks/nodoubles under disclosed joins.',PRICED='Conservative forecast1.5*max measured true/wrong/null call wall *40members*2menu_entries*5parents <=3600seconds at1worker, includes launch/init. If fullmenu exceeds limit, freeze largest ranked prefix of realmenu with equal-sized prefix of decoymenu. Price is not a proof of completion for capped calls; any cap disqualifies a complete price certificate.',ranking='Inherited1089first-occurrence menu order. Equal-count decoy order inherited unchanged. No outcome reranking.',stage2_cutoff_seconds=6600,rung_budget_seconds=2000,time_rule='All calls serial. Each rung receives up to2000awake seconds, bounded by absolute6600seconds. Never launch if full cap plus2seconds cannot fit. Unstarted calls marked TIME_LIMIT and provide no power. Continue remaining rungs with their budgets. This preserves stage3/4/5time.',gate='Only shortest POWERED and PRICED rung can generate fresh4gate plants/4strictnulls, hidden member, all8trialmembers. Freeze inputs, caps, selector and success rule before generation. Pass>=3of4 at>=98%with legal exact ciphertext-equivalence for all residuals, exact reencryption and all matched-null complete key censuses readable-free. Then only one frozen actual menu run.',Eye_reads=0,seal='Procedural separation: generation writes answers and crib-only inputs; search receives only ciphertext, supplied crib and trial member. Inputs and all outputs pushed before answer evaluation. No OS isolation or independent evaluator claim.'))
    # Correct the terse stage0 pilot description before any pilot source or input.
    m=read(R/'MENUS1122.json');m['pilot_wrong_sampling']='Eight entries from each frozen real/decoy menu; see PILOT_FREEZE1122. The stage0 real-only16draw sketch is superseded before plants.';write(R/'MENUS1122.json',m)
    # Bind the amended metadata bytes into the freeze.
    f=read(R/'PILOT_FREEZE1122.json');f['menus']=pin(R/'MENUS1122.json');write(R/'PILOT_FREEZE1122.json',f)
    checkpoint('stage2 freeze hidden-member crib ladder source law caps and menus',extra=['generated/cs1122/.gitignore'])
def sample_menus(ri,i,truecrib=None,count=8):
    rng=random.Random(1122260000+100*ri+i if count==8 else 1122270000+100*ri+i);out=[]
    for kind in ['real','decoy']:
        entries=read(G/f'menus/{ri}_{kind}.json');seen={tuple(map(tuple,e['crib'])) for e in out};valid=[e for e in entries if e['crib']!=truecrib and tuple(map(tuple,e['crib'])) not in seen];chosen=rng.sample(valid,count)
        out += [dict(kind=kind,index=e['i'],id=e.get('id'),crib=e['crib']) for e in chosen]
    assert len({tuple(map(tuple,e['crib'])) for e in out})==2*count
    return out

def inputs():
    clock('stage2_sources_before');sources=[];attempts=[]
    for book in PILOT_CANDIDATES:
        try:sources.append(fetch(book));print('SOURCE',book,sources[-1]['title'],flush=True)
        except Exception as ex:attempts.append(dict(book=book,error=repr(ex)));print('SOURCE_SKIP',book,repr(ex),flush=True)
        if len(sources)==4:break
    assert len(sources)==4
    members={r['uid']:r for r in read(R/'MEMBERS1122.json')};cases=[]
    for i in range(4):
        clock('stage2_parent_before',case=i);seed=1122200000+i;uid=random.Random(seed).choice(IDS);a=fragmented(members[uid]['model'],seed,[sources[i]['book']]);a['member_uid']=uid
        ans=G/f'pilot/answer{i}.json';write(ans,a);pkt=G/f'pilot/plant{i}.json';write(pkt,dict(ciphertext=a['ciphertext'],seed=seed))
        cribs={}
        for ri,rung in enumerate(RUNGS):
            crib=[r[:n] for r,n in zip(a['plaintext'],SHAPES[ri])];p=G/f'pilot/crib{rung}_{i}.json';write(p,dict(true_crib=crib,wrong=sample_menus(ri,i,crib),null=sample_menus(ri,i,count=2)));cribs[str(rung)]=pin(p)
        cases.append(dict(case=i,seed=seed,packet=pin(pkt),answer=pin(ans),books=a['books'],crib_inputs=cribs,mask49_matches_frozen=a['source']['mask49_matches_frozen'],parent_qualifies=True,joins=BOUNDS[1:]))
    prepare_nulls();nulls=[]
    for i in range(4):
        parent=read(ROOT/cases[i]['packet']['path'])['ciphertext'];ct,cert=strict_null(parent,1122250000+i);p=G/f'pilot/null{i}.json';write(p,dict(ciphertext=ct,certificate=cert));nulls.append(dict(case=i,seed=1122250000+i,packet=pin(p),changes=cert['changes'],certificate=cert))
    write(R/'SOURCES1122.json',dict(books=sources,used_ids=[r['book'] for r in sources],attempts=attempts,gate_candidates_reserved_unread=GATE_CANDIDATES))
    res=read(R/'RESERVATIONS1122.json');res['used_ids']=[r['book'] for r in sources];write(R/'RESERVATIONS1122.json',res)
    write(R/'PILOT_INPUT_SEAL1122.json',dict(cases=cases,nulls=nulls,before_solver_calls=True,qualifying49mask=all(c['parent_qualifies'] for c in cases),separation='Procedurally sealed answers, not OS isolation. Search does not read them; all outputs pushed before evaluation.'))
    clock('stage2_inputs_sealed',plants=4,nulls=4);checkpoint('stage2 seal four qualified parents strict nulls and all crib inputs')
def calls():
    clock('stage2_calls_before');members={r['uid']:r for r in read(R/'MEMBERS1122.json')};seal=read(R/'PILOT_INPUT_SEAL1122.json');rows=[];skips=[]
    for ri,rung in enumerate(RUNGS):
        before=clock('stage2_rung_before',rung=rung);deadline=min(6600,before+2000);tasks=[]
        for kind in ['true','wrong','null']:
            for i in range(4):
                cribfile=read(ROOT/seal['cases'][i]['crib_inputs'][str(rung)]['path']);packet=seal['nulls' if kind=='null' else 'cases'][i];ct=read(ROOT/packet['packet']['path'])['ciphertext']
                menu=[dict(crib=cribfile['true_crib'])] if kind=='true' else cribfile[kind]
                for ci,entry in enumerate(menu):
                    for uid in IDS:tasks.append((kind,i,ci,entry,uid,ct))
        for kind,i,ci,entry,uid,ct in tasks:
            seconds=60 if kind=='true' else 10;elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
            if elapsed+seconds+2>deadline:
                skips.append(dict(rung=rung,kind=kind,case=i,crib_index=ci,uid=uid,reason='TIME_LIMIT: full frozen cap cannot fit allocated rung/Stage2deadline'));continue
            label=f'pilot_r{rung}_{kind}{i}_c{ci}_u{uid}';r=run(members[uid]['model'],ct,label,seconds=seconds,cap=10000000,allkeys=True,crib=entry['crib'])
            rows.append(dict(rung=rung,kind=kind,case=i,crib_index=ci,uid=uid,menu_kind=entry.get('kind'),menu_index=entry.get('index'),result=compact(r)));write(G/'pilot/progress.json',dict(rows=rows,skips=skips))
            if kind=='true' or len(rows)%32==0 or r['status']=='CAPPED':print('PILOT',len(rows),rung,kind,i,ci,uid,r['status'],r['nodes'],round(r['wall_seconds'],3),flush=True)
        clock('stage2_rung_sealed',rung=rung,calls=sum(r['rung']==rung for r in rows),skips=sum(r['rung']==rung for r in skips))
        write(R/f'RUNG{rung}_OUTPUT_SEAL1122.json',dict(rung=rung,rows=[r for r in rows if r['rung']==rung],skips=[r for r in skips if r['rung']==rung],before_answer_evaluation=True))
        checkpoint(f'stage2 seal rung{rung} outputs before opening any answers')
    write(R/'PILOT_OUTPUT_SEAL1122.json',dict(rows=rows,skips=skips,before_answer_evaluation=True,all_scheduled_outputs_sealed=True,all_planned_calls_complete=not skips))
    clock('stage2_all_outputs_sealed',calls=len(rows),skips=len(skips));checkpoint('stage2 seal entire crib ladder before answer evaluation')
if __name__=='__main__':{'freeze':freeze,'inputs':inputs,'calls':calls}[sys.argv[1]]()
