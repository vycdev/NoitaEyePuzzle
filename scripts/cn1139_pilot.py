"""Two-rung synthetic power trial, with key sets and choices sealed first."""
from cn1139_runner import *
from cn1139_sources import *
from cn1139_language import select_keys

def freeze():
 clock('stage2_pilot_freeze_before');assert read(R/'CONTROLS1139.json')['status']=='PASS';members=read(R/'MEMBERS1139.json');ids=[m['name'] for fam in FAMILIES[:4] for m in [x for x in members if x['family']==fam][:2]];assert len(ids)==8
 write(R/'PILOT_FREEZE1139.json',dict(status='FROZEN_BEFORE_SOURCE_CONTENT_OR_PLANTS',members=ids,rungs=[151,52],conditional52="Run only after151FULL_POWEREDandwithtimebeforeprice;totalpilotcap2100seconds",shapes=SHAPES,seeds=list(range(1139100000,1139100004)),null_seeds=list(range(1139150000,1139150004)),books=read(R/'SOURCE_PLAN1139.json')['roles']['pilot'],source_builder=pin(ROOT/'scripts/cn1139_sources.py'),source_prior=read(R/'SOURCE_PLAN1139.json')['specialization'],binary=pin(G/'batch'),consumer=pin(ROOT/'scripts/cn1139_native.cpp'),runtime=[pin(ROOT/'scripts'/n) for n in ['cn1139_common.py','cn1139_runner.py','cn1139_language.py','cn1139_pilot.py']],caps=dict(true_seconds=60,wrong_null_seconds=10,nodes=10000000,canonical_key_storage=100000,total_pilot_seconds=2100,per_rung_seconds=2100),order='151only;52onlyafterFULL_POWEREDandtime. Each rung:32truecalls,512wrongcalls,128nullcalls;case,member,entry order. No retries. The outer deadline may interrupt only the own child; its unfinished job and all later jobs are TIME_LIMIT, never EMPTY.',wrong_law='For each case and kind, choose8distinct projected entries without replacement from unchanged union; Random1139160000+case+1000*kind+10000*rung. Exclude exact supplied crib. Null:2each real/decoy, Random1139170000+case+1000*kind+10000*rung. All8members receive each.',POWERED='At least3of4true keys found in complete true-member key sets;>=90%of512wrongcallsEMPTY;all128strictnullcallsEMPTY. SCREEN_POWEREDotherwise: no true-member crib completesEMPTY,>=95%wrong and>=95%strictnull callsEMPTY;reportallcaprates. A capped call is UNKNOWN. Full hidden-member selection and accuracy reported separately. No change to owner gate.',member_prior='Random(seed).choice(eight frozen member names); independent shuffled83card naming; one disjoint fresh prose book per case.',selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),Eye_reads=0))
 checkpoint('stage2 freeze 151 and 52 power pilot before fresh plants')

def inputs():
 clock('stage2_pilot_inputs_before');pushed(R/'PILOT_FREEZE1139.json');f=read(R/'PILOT_FREEZE1139.json');books=[fetch(b) for b in f['books']];members={m['name']:m for m in read(R/'MEMBERS1139.json')};menus={r['kind']:read(ROOT/r['union']['path']) for r in read(R/'MENU1139.json')['rows']};cases=[];nulls=[]
 for i,seed in enumerate(f['seeds']):
  uid=random.Random(seed).choice(f['members']);a=fragmented(members[uid],seed,[books[i]['book']]);a['member_name']=uid;ans=G/f'pilot/answer{i}.json';write(ans,a);payload=dict(ciphertext=a['ciphertext'],cribs={},wrong={},null={},seed=seed)
  for rung in f['rungs']:
   shape=SHAPES[rung];crib=[r[:n] for r,n in zip(a['plaintext'],shape)];payload['cribs'][str(rung)]=crib;wrong=[];null=[]
   for ki,kind in enumerate(['real','decoy']):
    unique={}
    for e in menus[kind]:
     c=[r[:n] for r,n in zip(e['crib'],shape)];unique.setdefault(tuple(map(tuple,c)),dict(crib=c,source=e.get('source',e.get('origin','1089_DECOY')),menu_step=e['menu_step'],i=e['i']))
    pool=[e for e in unique.values() if e['crib']!=crib];assert len(pool)>=8
    wrong.extend(dict(kind=kind,**e) for e in random.Random(1139160000+i+1000*ki+10000*rung).sample(pool,8));null.extend(dict(kind=kind,**e) for e in random.Random(1139170000+i+1000*ki+10000*rung).sample(list(unique.values()),2))
   payload['wrong'][str(rung)]=wrong;payload['null'][str(rung)]=null
  p=G/f'pilot/plant{i}.json';write(p,payload);cases.append(dict(case=i,seed=seed,packet=pin(p),answer=pin(ans),book=books[i]['book'],joins=BOUNDS[1:],all36forks_and_first49mask=True));print('PARENT',i,flush=True)
 prepare_nulls()
 for i,seed in enumerate(f['null_seeds']):
  x=read(ROOT/cases[i]['packet']['path']);ct,cert=strict_null(x['ciphertext'],seed);p=G/f'pilot/null{i}.json';write(p,dict(ciphertext=ct,cribs=x['null'],certificate=cert));nulls.append(dict(case=i,seed=seed,packet=pin(p),certificate=cert))
 write(R/'PILOT_INPUT_SEAL1139.json',dict(cases=cases,nulls=nulls,books=books,used_ids=[b['book'] for b in books],before_calls=True,separation='Generator writes answers; consumer and selector receive only packets, cribs and returned keys. Same-executor procedural separation, no OS isolation or independent evaluator claim. All output and selection seals pushed before answers are opened.'))
 clock('stage2_pilot_inputs_sealed');checkpoint('stage2 fresh power plants strict nulls and input seals')

def calls():
 before=clock('stage2_pilot_calls_before');f=read(R/'PILOT_FREEZE1139.json');seal=read(R/'PILOT_INPUT_SEAL1139.json');members={m['name']:m for m in read(R/'MEMBERS1139.json')};receipts=read(R/'PILOT_OUTPUT_SEAL1139.json')['rungs'] if (R/'PILOT_OUTPUT_SEAL1139.json').exists() else [];start=time.perf_counter()-sum(r['receipt']['wall_seconds'] for r in receipts)
 for rung in [int(sys.argv[2]) if len(sys.argv)>2 else 151]:
  if rung==52:assert read(R/'POWER1139.json')['status']=='FULL_POWERED'
  blocks=[];scheduled=[]
  for kind in ['true','wrong','null']:
   for i in range(4):
    x=read(ROOT/seal['nulls' if kind=='null' else 'cases'][i]['packet']['path']);entries=x['cribs'][str(rung)] if kind=='null' else x['wrong'][str(rung)] if kind=='wrong' else [dict(crib=x['cribs'][str(rung)])]
    for uid in f['members']:
     jobs=[]
     for ci,e in enumerate(entries):
      label=f'{kind}_{i}_{uid}_{ci}';jobs.append(dict(label=label,crib=e['crib'],seconds=60 if kind=='true' else 10));scheduled.append(dict(label=label,kind=kind,case=i,member=uid,index=ci))
     blocks.append((members[uid],x['ciphertext'],jobs))
  write(G/f'pilot/scheduled{rung}.json',scheduled);deadline=min(start+2100,time.perf_counter()+2100);rows,rec=run_blocks(blocks,f'pilot{rung}',deadline=deadline,allow_partial=True);seen={r['label'] for r in rows};skips=[s for s in scheduled if s['label'] not in seen];receipts.append(dict(rung=rung,receipt=rec,planned_calls=672,skips=skips,scheduled=pin(G/f'pilot/scheduled{rung}.json')));print('RUNG_DONE',rung,len(rows),sum(r['status']=='CAPPED' for r in rows),flush=True)
 write(R/'PILOT_OUTPUT_SEAL1139.json',dict(rungs=receipts,before_answers=True));clock('stage2_pilot_outputs_sealed');checkpoint('stage2 seal both rung outputs before answer access')

def select():
 clock('stage2_pilot_select_before_answers');f=read(R/'PILOT_FREEZE1139.json');seal=read(R/'PILOT_INPUT_SEAL1139.json');out=read(R/'PILOT_OUTPUT_SEAL1139.json');members={m['name']:m for m in read(R/'MEMBERS1139.json')};choices=[]
 for item in out['rungs']:
  rung=item['rung'];rows=read(ROOT/item['receipt']['parsed']['path'])
  for i in range(4):
   ct=read(ROOT/seal['cases'][i]['packet']['path'])['ciphertext'];rr=[r for r in rows if r['label'].startswith(f'true_{i}_')];winners=[];readable=0
   for r in rr:
    uid=next(u for u in f['members'] if r['label']==f'true_{i}_{u}_0');s=select_keys(members[uid],ct,r);readable+=s['readable_candidates']
    if s['selected'] and s['complete']:
     one=s['selected'];winners.append(((-one['score'],sum(one['plaintext'],[]),uid,one['key']['inverse_naming']),dict(member=uid,**one)))
   p=G/f'pilot/selection{rung}_{i}.json';write(p,dict(selected=min(winners,key=lambda x:x[0])[1] if winners else None,readable_candidates=readable));choices.append(dict(rung=rung,case=i,selected=pin(p),all8decisive=len(rr)==8 and all(r['status']!='CAPPED' for r in rr)))
 write(R/'PILOT_SELECTION_SEAL1139.json',dict(choices=choices,before_answers=True));checkpoint('stage2 seal fixed selector choices before power answer reveal')

def grade():
 clock('stage2_pilot_grade_before');pushed(R/'PILOT_OUTPUT_SEAL1139.json');pushed(R/'PILOT_SELECTION_SEAL1139.json');f=read(R/'PILOT_FREEZE1139.json');seal=read(R/'PILOT_INPUT_SEAL1139.json');out=read(R/'PILOT_OUTPUT_SEAL1139.json');choices=read(R/'PILOT_SELECTION_SEAL1139.json')['choices'];results=[]
 for item in out['rungs']:
  rung=item['rung'];rows=read(ROOT/item['receipt']['parsed']['path']);plants=[]
  for i,p in enumerate(seal['cases']):
   a=read(ROOT/p['answer']['path']);tr=next((r for r in rows if r['label']==f'true_{i}_{a["member_name"]}_0'),None);nn=inverse(a['naming']);assert tr is None or tr['status']!='EMPTY','FAILED_CONTROL_TRUE_PLANT_EMPTY';observed=set(sum(a['ciphertext'],[]));kept=bool(tr and any(all(k['inverse_naming'][g]==nn[g] for g in observed) for k in tr['keys']));choice=next(c for c in choices if c['rung']==rung and c['case']==i);selected=read(ROOT/choice['selected']['path'])['selected'];correct=sum(x==y for r,s in zip(a['plaintext'],selected['plaintext']) for x,y in zip(r,s)) if selected else 0;rr=[r for r in rows if r['label'].startswith(f'true_{i}_')]
   plants.append(dict(case=i,true_member=a['member_name'],true_status=tr['status'] if tr else 'TIME_LIMIT',true_key_found=kept,complete_key_set_size=tr['complete_key_count'] if tr and tr['status']!='CAPPED' else None,found_key_lower_bound=tr['complete_key_count'] if tr else 0,nodes=tr['nodes'] if tr else 0,seconds=tr['seconds'] if tr else None,recovered=bool(tr and tr['status']=='COMPLETE' and kept),caps=sum(r['status']=='CAPPED' for r in rr),member_calls=len(rr),all8decisive=choice['all8decisive'],correct=correct))
  wrong=[r for r in rows if r['label'].startswith('wrong_')];null=[r for r in rows if r['label'].startswith('null_')];recovered=sum(p['recovered'] for p in plants);powered=recovered>=3 and len(wrong)==512 and sum(r['status']=='EMPTY' for r in wrong)>=461 and len(null)==128 and all(r['status']=='EMPTY' for r in null)
  screen=all(p['true_status']!='EMPTY' for p in plants) and len(wrong)==512 and sum(r['status']=='EMPTY' for r in wrong)>=487 and len(null)==128 and sum(r['status']=='EMPTY' for r in null)>=122
  result=dict(rung=rung,status='FULL_POWERED' if powered else 'SCREEN_POWERED' if screen else 'WALL1139',powered=powered,screen_powered=screen,plants=plants,true_keys_found=sum(p['true_key_found'] for p in plants),complete_true_recoveries=recovered,wrong_calls=len(wrong),wrong_empty=sum(r['status']=='EMPTY' for r in wrong),wrong_caps=sum(r['status']=='CAPPED' for r in wrong),null_calls=len(null),null_empty=sum(r['status']=='EMPTY' for r in null),null_caps=sum(r['status']=='CAPPED' for r in null),true_member_caps=sum(p['true_status']=='CAPPED' for p in plants),true_crib_calls=sum(r['label'].startswith('true_') for r in rows),true_crib_caps=sum(r['status']=='CAPPED' and r['label'].startswith('true_') for r in rows),all_caps=sum(r['status']=='CAPPED' for r in rows),time_limit_calls=len(item['skips']),wall_seconds=item['receipt']['wall_seconds']);results.append(result)
  print('POWER',rung,powered,recovered,flush=True)
 powered=[r['rung'] for r in results if r['powered']];write(R/'POWER1139.json',dict(rungs=results,shortest_POWERED=min(powered) if powered else None,status='FULL_POWERED' if powered else 'SCREEN_POWERED' if any(r['screen_powered'] for r in results) else 'WALL1139',chosen_rung=min(powered) if powered else min((r['rung'] for r in results if r['screen_powered']),default=None),failure=None if powered else 'True naming recovery is not FULL_POWERED; caps are UNKNOWN. A SCREEN_POWERED verdict authorizes exact pair screening only.',Eye_reads=0));clock('stage2_pilot_complete',shortest_POWERED=min(powered) if powered else None);checkpoint('stage2 power verdict both rungs complete key sets and caps')
if __name__=='__main__':
 try:dict(freeze=freeze,inputs=inputs,calls=calls,select=select,grade=grade)[sys.argv[1]]()
 except AssertionError as ex:
  write(R/'FAILED_CONTROL1139.json',dict(status='FAILED_CONTROL',stage='pilot',reason=str(ex),Eye_reads=0));raise
