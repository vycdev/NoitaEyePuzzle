"""Twenty-minute52character crib re-pilot; outputs precede answer evaluation."""
from cf1132_runtime import *
from cf1132_language import select_complete
IDS=[31,99,197,253,301,345,407,459]
S52=[2,2,2,5,9,5,9,9,9]

def freeze():
    clock('stage2_pilot_freeze_before')
    prior=read(ROOT/'results/cribshare_1122_20261106/MENUS1122.json')['rows'][1];paths={}
    for kind in ['real','decoy']:
        p=ROOT.with_name('NoitaEyePuzzle-lane2')/prior[kind]['path'];assert sha(p)==prior[kind]['sha256'];q=G/f'pilot/menu_{kind}.json';q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(p.read_bytes());paths[kind]=pin(q)
    write(R/'PILOT_FREEZE1132.json',dict(status='FROZEN_BEFORE_PILOT_SOURCES_AND_PLANTS',rung=52,shape=S52,members=IDS,seeds=list(range(1132100000,1132100004)),null_seeds=list(range(1132150000,1132150004)),source_ids=read(R/'SOURCE_PLAN1132.json')['roles']['pilot'],source_builder=pin(ROOT/'scripts/ks1119_sources.py'),source_law='Exact1119joined-prose, joins2/5/9/20/24/28/32/36/49, first49mask disclosed, no doubles and36forks',runner=pin(ROOT/'scripts/cb1129_native.cpp'),binary=pin(G/'batch'),controller=pin(Path(__file__)),runtime=[pin(ROOT/'scripts'/n) for n in ['cf1132_common.py','cf1132_runtime.py','cf1132_language.py']],menus=paths,wrong_law='Same1122eleven-entry52real/eleven-entry52decoy pools. Eight from each without replacement per case, omit exact true crib; Random1132160000+case+1000*kind_index. Four cribs per null, two each from same pools, Random1132170000+case+1000*kind_index, real_kind_index0/decoy1.',caps=dict(true_seconds=300,wrong_null_seconds=10,nodes=10000000,total_search_seconds=1200),order='Wrong512calls,then128nullcalls,then32truecalls. Kind/case ascending, uid ascending; wrong/null cribs in sampled order; all calls serial. Hard20minute outer deadline across all calls. An interrupted own child supplies no result for its unfinished job; recordTIME_LIMIT and keep remaining calls uncredited.',POWERED52='At least3/4true-member COMPLETE with true key retained, at least90%of512wrongcribsEMPTY, all128strictnullcallsEMPTY. Report selector accuracy separately; this is not an Eye gate. Capped/unfinished counts neverEMPTY.',selection='UnchangedSELECTOR1076 and A27v3 for all complete canonical keys; deterministic text/uid/naming/map ties. Seal selections before answers.',fresh_book_plan=pin(R/'SOURCE_PLAN1132.json'),Eye_reads=0))
    clock('stage2_pilot_frozen');checkpoint('stage2 freeze fresh 52 re-pilot twenty-minute budget and eight members')

def inputs():
    clock('stage2_pilot_inputs_before');f=read(R/'PILOT_FREEZE1132.json');books=[fetch(b) for b in f['source_ids']];members={r['uid']:r['model'] for r in read(R/'MEMBERS1132.json')};menus={k:read(ROOT/p['path']) for k,p in f['menus'].items()};cases=[];nulls=[]
    for i,seed in enumerate(f['seeds']):
        uid=random.Random(seed).choice(IDS);a=fragmented(members[uid],seed,[books[i]['book']]);a['member_uid']=uid;ans=G/f'pilot/answer{i}.json';write(ans,a);crib=[r[:n] for r,n in zip(a['plaintext'],S52)];wrong=[];null=[]
        for kind in ['real','decoy']:
            pool=[e for e in menus[kind] if e['crib']!=crib];rng=random.Random(1132160000+i+(0 if kind=='real' else 1000));wrong.extend(dict(kind=kind,old_i=e['i'],crib=e['crib']) for e in rng.sample(pool,8));rng=random.Random(1132170000+i+(0 if kind=='real' else 1000));null.extend(dict(kind=kind,old_i=e['i'],crib=e['crib']) for e in rng.sample(menus[kind],2))
        assert len(wrong)==16 and len({tuple(map(tuple,e['crib'])) for e in wrong})==16
        p=G/f'pilot/plant{i}.json';write(p,dict(ciphertext=a['ciphertext'],crib=crib,wrong=wrong,null=null,seed=seed));cases.append(dict(case=i,seed=seed,packet=pin(p),answer=pin(ans),books=a['books'],parent_qualifies=True,joins=BOUNDS[1:]))
    prepare_nulls()
    for i,seed in enumerate(f['null_seeds']):
        x=read(ROOT/cases[i]['packet']['path']);ct,cert=strict_null(x['ciphertext'],seed);p=G/f'pilot/null{i}.json';write(p,dict(ciphertext=ct,cribs=x['null'],certificate=cert));nulls.append(dict(case=i,seed=seed,packet=pin(p),certificate=cert))
    write(R/'PILOT_INPUT_SEAL1132.json',dict(cases=cases,nulls=nulls,books=books,used_ids=[b['book'] for b in books],before_calls=True,before_answers=True,separation='Same-executor procedural separation; search and selector read only crib packets, not answers. No independent evaluator or OS isolation claim.'))
    clock('stage2_pilot_inputs_sealed');checkpoint('stage2 four fresh 52 plants strict nulls and input seals')

def calls():
    before=clock('stage2_pilot_calls_before');f=read(R/'PILOT_FREEZE1132.json');seal=read(R/'PILOT_INPUT_SEAL1132.json');members={r['uid']:r['model'] for r in read(R/'MEMBERS1132.json')};blocks=[];scheduled=[]
    for kind in ['wrong','null','true']:
        for i in range(4):
            x=read(ROOT/seal['nulls' if kind=='null' else 'cases'][i]['packet']['path']);entries=x['cribs'] if kind=='null' else x['wrong'] if kind=='wrong' else [dict(crib=x['crib'])]
            for uid in IDS:
                jobs=[]
                for ci,e in enumerate(entries):
                    label=f'{kind}_{i}_{uid}_{ci}';jobs.append(dict(label=label,crib=e['crib'],seconds=300 if kind=='true' else 10));scheduled.append(dict(label=label,kind=kind,case=i,uid=uid,crib_index=ci))
                blocks.append((members[uid],x['ciphertext'],jobs))
    write(G/'pilot/scheduled.json',scheduled);rows,rec=run_blocks(blocks,'pilot52',deadline=time.perf_counter()+min(1200,6000-before),allow_partial=True);seen={r['label'] for r in rows};skips=[r for r in scheduled if r['label'] not in seen]
    write(R/'PILOT_OUTPUT_SEAL1132.json',dict(receipt=rec,output=rec['output'],calls=len(rows),planned_calls=672,skips=skips,before_answers=True,scheduled=pin(G/'pilot/scheduled.json')));clock('stage2_pilot_outputs_sealed',calls=len(rows),time_limit=len(skips));checkpoint('stage2 seal all available 52 outputs before any answers')

def select():
    clock('stage2_pilot_select_before_answers');seal=read(R/'PILOT_INPUT_SEAL1132.json');out=read(R/'PILOT_OUTPUT_SEAL1132.json');rows=[json.loads(s) for s in (ROOT/out['output']['path']).read_text().splitlines() if s.strip().endswith('}')];members={r['uid']:r['model'] for r in read(R/'MEMBERS1132.json')};choices=[]
    for i,p in enumerate(seal['cases']):
        ct=read(ROOT/p['packet']['path'])['ciphertext'];rr=[r for r in rows if r['label'].startswith(f'true_{i}_')];winners=[]
        for r in rr:
            if r['status']=='CAPPED':continue
            uid=int(r['label'].split('_')[2]);s=select_complete(members[uid],ct,r)
            if s['selected']:
                one=s['selected'];winners.append(((-one['score'],sum(one['plaintext'],[]),uid,one['key']['inverse_naming'],one['key']['h']),dict(uid=uid,**one)))
        selected=min(winners,key=lambda x:x[0])[1] if winners else None;p=G/f'pilot/selection{i}.json';write(p,dict(selected=selected));choices.append(dict(case=i,selected=pin(p)))
    write(R/'PILOT_SELECTION_SEAL1132.json',dict(choices=choices,before_answers=True));clock('stage2_pilot_selections_sealed');checkpoint('stage2 seal 52 fixed-selector choices before answer reveal')

def grade():
    clock('stage2_pilot_grade_before');out=read(R/'PILOT_OUTPUT_SEAL1132.json');rows=[json.loads(s) for s in (ROOT/out['output']['path']).read_text().splitlines() if s.strip().endswith('}')];seal=read(R/'PILOT_INPUT_SEAL1132.json');choices=read(R/'PILOT_SELECTION_SEAL1132.json')['choices'];plants=[]
    for i,p in enumerate(seal['cases']):
        a=read(ROOT/p['answer']['path']);tr=next((r for r in rows if r['label']==f'true_{i}_{a["member_uid"]}_0'),None);nn=inverse(a['naming']);kept=bool(tr and any(all(k['inverse_naming'][g]==nn[g] for g in set(sum(a['ciphertext'],[]))) and all(k['h'][v]==a['h'][v] for v in set(sum(a['plaintext'],[]))) for k in tr['keys']));sel=read(ROOT/choices[i]['selected']['path'])['selected'];correct=sum(x==y for r,s in zip(a['plaintext'],sel['plaintext']) for x,y in zip(r,s)) if sel else 0;rr=[r for r in rows if r['label'].startswith(f'true_{i}_')]
        plants.append(dict(case=i,true_uid=a['member_uid'],true_status=tr['status'] if tr else 'TIME_LIMIT',true_key_found=kept,recovered=bool(tr and tr['status']=='COMPLETE' and kept),true_key_set_size=sum(int(k['multiplicity']) for k in tr['keys']) if tr and tr['status']!='CAPPED' else None,true_found_key_lower_bound=sum(int(k['multiplicity']) for k in tr['keys']) if tr else 0,true_canonical_leaves=tr['canonical_leaves'] if tr else 0,caps=sum(r['status']=='CAPPED' for r in rr),all_member_key_set_size=sum(int(k['multiplicity']) for r in rr for k in r['keys']) if len(rr)==8 and all(r['status']!='CAPPED' for r in rr) else None,completed_member_calls=len(rr),correct=correct,total=sum(L)))
    wrong=[r for r in rows if r['label'].startswith('wrong_')];nulls=[r for r in rows if r['label'].startswith('null_')];found=sum(p['true_key_found'] for p in plants);recovered=sum(p['recovered'] for p in plants);passed=recovered>=3 and len(wrong)==512 and sum(r['status']=='EMPTY' for r in wrong)>=math.ceil(.9*512) and len(nulls)==128 and all(r['status']=='EMPTY' for r in nulls)
    result=dict(status='POWERED52' if passed else 'NOT_POWERED52',powered=passed,true_keys_found=found,complete_true_recoveries=recovered,plants=plants,wrong_calls=len(wrong),wrong_empty=sum(r['status']=='EMPTY' for r in wrong),wrong_caps=sum(r['status']=='CAPPED' for r in wrong),null_calls=len(nulls),null_empty=sum(r['status']=='EMPTY' for r in nulls),null_caps=sum(r['status']=='CAPPED' for r in nulls),all_caps=sum(r['status']=='CAPPED' for r in rows),time_limit_calls=len(out['skips']),failure=None if passed else 'Caps or time budget prevent complete key-set selection' if any(r['status']=='CAPPED' for r in rows) or out['skips'] else 'Complete key sets fail the true-key or wrong/null criterion',Eye52_authorized=False)
    write(R/'PILOT52_1132.json',result)
    if passed:
        menu=read(R/'MENU1132.json');projections={};
        for kind in ['real','decoy']:
            seen=set();entries=[]
            for e in read(ROOT/menu[kind]['path']):
                c=[r[:n] for r,n in zip(e['crib'],S52)];k=tuple(map(tuple,c))
                if k not in seen:seen.add(k);entries.append(dict(i=len(entries),source_i=e['i'],source=e['source'],crib=c))
            projections[kind]=entries
        count=min(map(len,projections.values()));p=G/'price/menu52_draft.json';write(p,{k:v[:count] for k,v in projections.items()});per=1.5*max(r['seconds'] for r in rows);write(R/'REQUEST_DRAFT_1132_52.json',dict(status='DRAFT_ONLY_NOT_RUN',rung=52,entries=pin(p),entries_each=count,forecast_seconds=400*count*per,per_call_seconds=per,qualification='Conservative maximum native search plus measured adapter overhead from151 price. Needs its own fresh owner gate and new direction; no52Eye run here.',requires_own_gate=True))
    clock('stage2_pilot_complete',status=result['status'],true_keys_found=found,recovered=recovered,caps=result['all_caps'],skips=result['time_limit_calls']);checkpoint('stage2 grade 52 re-pilot true keys full key sets wrong cribs and nulls')
if __name__=='__main__':dict(freeze=freeze,inputs=inputs,calls=calls,select=select,grade=grade)[sys.argv[1]]()
