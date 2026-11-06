"""Whole-small-key censuses, price pilots and separately sealed puzzle gates."""
from m88_1098_source import *
from m88_1098_independent import physical,literal_encode,replay_witness
TABLE=ROOT/'generated/fs1076/selector27.bin'
defs(ROOT/'scripts/bs1094_select.py',{'scores','ranked'},globals())
def solve(m,ct,label,supplied=None):
 tick=time.monotonic();ip=G/f'inputs/{label}_call.json';op=G/f'outputs/{label}.json';assert not op.exists(),'Unique call label required'
 write(ip,dict(recipe=m,ciphertext=ct,supplied_naming=supplied));obj=census(m,ct,120,65536,supplied);write(op,obj)
 call=dict(label=label,family=m['family'],key=m['key'],status=obj['status'],classes=obj['classes'],seconds=obj['seconds'],endtoend_seconds=time.monotonic()-tick,cap_seconds=120,class_cap=65536,input=pin(ip),output=pin(op))
 with (G/'calls1098.jsonl').open('a') as f:f.write(canon(call)+'\n')
 print('CALL',label,obj['status'],obj['classes'],round(call['endtoend_seconds'],4),flush=True);return obj,call
def union(rows):
 witnesses={};complete=all(r['call']['status']=='COMPLETE' for r in rows)
 for r in rows:
  if r['call']['status']!='COMPLETE':continue
  for w in read(ROOT/r['call']['output']['path'])['witnesses']:
   v=dict(w,member_key=r['key']);k=tuple(map(tuple,w['text']))
   if k not in witnesses or (v['naming'],v['member_key'])<(witnesses[k]['naming'],witnesses[k]['member_key']):witnesses[k]=v
 return dict(status='COMPLETE' if complete else 'UNRESOLVED_MEMBER',witnesses=sorted(witnesses.values(),key=lambda w:(w['text'],w['naming'],w['member_key'])),classes=len(witnesses),complete_member_union_only=True)
def sweep(name,ct,label):
 clock('family_packet_before',family=name,label=label);f=read(R/f'{name}_FREEZE1098.json');rows=[]
 for key in f['member_keys']:
  assert clock('member_before',family=name,key=key,label=label)<11000,'Reserve closeout time'
  obj,call=solve(member(name,key),ct,f'{label}_k{key:04d}');rows.append(dict(key=key,call=call));write(G/f'outputs/{label}.progress.json',dict(rows=rows))
 obj=union(rows);up=G/f'outputs/{label}.union.json';write(up,obj);sel,_=ranked(obj,label+'_union');mp=G/f'outputs/{label}.members.json';write(mp,rows)
 return dict(label=label,members=pin(mp),union=pin(up),selection=sel,status_counts=dict(collections.Counter('UNRESOLVED' if r['call']['status']!='COMPLETE' else 'NONEMPTY' if r['call']['classes'] else 'EMPTY' for r in rows)))
def sweep_rows(s):return read(ROOT/s['members']['path'])
def pilot(name):
 clock('stage2_pilot_before',family=name);assert next(r for r in read(R/'CONTROLS1098.json')['rows'] if r['family']==name)['status']=='PASS'
 screen=next(r for r in read(R/'SCREEN1098.json')['rows'] if r['id']==name);cases=[read(ROOT/r['artifact']['path']) for r in screen['cases'][:2]];size=SIZES[NAMES.index(name)];sample=random.Random(1098030000+NAMES.index(name)).sample(list(allkeys(name)),min(40,size));keys=sorted(set(sample+[c['recipe']['key'] for c in cases]))
 write(R/f'{name}_PILOT_FREEZE1098.json',dict(before_calls=True,report_only=True,sample_seed=1098030000+NAMES.index(name),random_members=min(40,size),member_keys=keys,full_members=size,exposed_development_cases=[r['artifact'] for r in screen['cases'][:2]],plant_calls=2*len(keys),strict_null_calls=2*len(keys),price='13*fullmembers*mean(endtoend census+serialization+selection)+4*maximumtruecall; one worker. Cap worst-case reported separately. If full price exceeds remaining stage budget freeze largest deterministic prefix of >=4 members that fits before fresh plants; unsubmitted <=48h one-worker request draft for rest.',caps='UNRESOLVED; no exclusion or gate credit. True member must complete and contain planted text for price-ready; no parameter tuning.'))
 checkpoint(name+' freeze exposed price pilot over the entire small key space')
 rows=[];true_rows=[]
 for ci,c in enumerate(cases):
  child,cert=make_null(c['recipe'],c['ciphertext'],1098036000+100*NAMES.index(name)+ci,truth=c['plaintext']);np_=G/f'inputs/{name}_pilot_null{ci}.json';cp=R/f'{name}_PILOT_NULLCERT{ci}_1098.json';write(np_,dict(ciphertext=child));write(cp,cert)
  for kind,ct in [('plant',c['ciphertext']),('null',child)]:
   for key in keys:
    clock('pilot_member_before',family=name,case=ci,kind=kind,key=key);tick=time.monotonic();obj,call=solve(member(name,key),ct,f'{name}_pilot_{kind}{ci}_k{key:04d}');sel,_=ranked(obj,f'{name}_pilot_{kind}{ci}_k{key:04d}');elapsed=time.monotonic()-tick;true=kind=='plant' and key==c['recipe']['key'];found=any(w['text']==c['plaintext'] for w in obj['witnesses']) if true else None
    row=dict(case=ci,kind=kind,key=key,true_member=true,plant_found=found,endtoend_seconds=elapsed,call=call,selection=sel);rows.append(row)
    if true:true_rows.append(row)
    write(G/f'{name}_pilot_progress.json',dict(rows=rows))
 mean=sum(r['endtoend_seconds'] for r in rows)/len(rows);maxtrue=max((r['endtoend_seconds'] for r in true_rows),default=120);fullprice=13*size*mean+4*maxtrue;wrong=[r for r in rows if not r['true_member']];caps=sum(r['call']['status']!='COMPLETE' for r in rows);ready=len(true_rows)==2 and all(r['call']['status']=='COMPLETE' and r['plant_found'] for r in true_rows)
 write(R/f'{name}_PILOT1098.json',dict(family=name,report_only=True,calls=len(rows),members=len(keys),full_members=size,rows=rows,true_member_complete_found=ready,unresolved_calls=caps,wrong_caps=sum(r['call']['status']!='COMPLETE' for r in wrong),mean_seconds=mean,max_true_seconds=maxtrue,full_pipeline_calls=13*size,full_pipeline_seconds=fullprice,worst_case_census_cap_seconds=13*size*120,status='PRICE_READY' if ready else 'PILOT_WALL'))
 clock('stage2_pilot_complete',family=name,calls=len(rows),price=fullprice,true_ready=ready);checkpoint(name+' seal full-key price pilot and empirical pipeline price')
def freezes():
 clock('stage2_freezes_before');order=read(R/'PROPOSALS1098.json')['kept'];eligible=[];deferred=[];budget=8400-clock('stage2_freeze_price_clock')-900
 for name in order:
  cp=next(r for r in read(R/'CONTROLS1098.json')['rows'] if r['family']==name);pp=R/f'{name}_PILOT1098.json'
  if cp['status']!='PASS' or not pp.exists() or read(pp)['status']!='PRICE_READY':deferred.append(dict(family=name,reason='FAILED_CONTROL_OR_PILOT_WALL'));continue
  if len(eligible)==3:deferred.append(dict(family=name,reason='AT_MOST_THREE_GATES'));continue
  p=read(pp);size=p['full_members'];count=size
  if p['full_pipeline_seconds']>budget:
   count=max(0,min(size,int((budget-4*p['max_true_seconds'])/max(13*p['mean_seconds'],1e-9))))
   draft=R/f'REQUEST_DRAFT_1098_READY_{name}.md';estimate=p['full_pipeline_seconds'];draft.write_text(f'# Unsubmitted one-worker full-key job\n\n{name}: {size} members, {13*size} calls, empirical estimate {estimate:.3f} seconds ({estimate/3600:.3f} hours), one numerical worker. No submission. Census cap120s and65536classes per member; worst-case census caps {13*size*120/3600:.3f}hours. The empirical estimate is not a runtime guarantee. Request only if bounded under48hours; remaining members require their own fresh frozen gate and at most one Eye sweep.\n')
  if count<4:deferred.append(dict(family=name,reason='TIME_LIMIT_NO_FOUR_MEMBER_SUBFAMILY'));continue
  keys=list(range(count));fi=len(eligible);seed=1098040000+10000*fi;draw=random.Random(1098049000+fi).sample(keys,4)
  f=dict(before_new_plants=True,family=name,member_keys=keys,member_count=count,full_member_count=size,key_bits=math.log2(count),full_key_bits=math.log2(size),scope='ALL' if count==size else 'Largest lexicographic key prefix fitting empirical remaining stage budget; not a fullfamily result.',full_pipeline_price_seconds=p['full_pipeline_seconds'],frozen_price_seconds=13*count*p['mean_seconds']+4*p['max_true_seconds'],pilot=pin(pp),gate_seed=seed,draw_seed=1098049000+fi,plant_keys=draw,source_slot=fi+1,source='First4qualified books in fixed80IDslot; joined verbatim prose,18copies,36forks,49mask. Source-only rejections; no key/text/outcome redraw.',source_facts='Every plant83labels,Pearson<=180,maxcount<=35,no adjacent doubles,36forks,49mask,>=12of18copies as nonidentity transport. Must pass to count a gate case.',cap_seconds=120,class_cap=65536,selector='Unchanged English SELECTOR1076; union complete plaintexts across all members; deduplicate text with canonical(naming,key), rank score descending then text,naming. Any member cap makes packet union UNRESOLVED and unselected; no partial ranking.',table_sha256=TABLE_SHA,null_law='Unchanged1084locked-block proposal kernel, all detected spans and borders,36forks,49mask,histograms,no doubles,>=30changes,changed equality; max10000attempts. Parent text exclusion certificate per planted member; family-wide EMPTY checked by sweep. All4nulls must COMPLETE EMPTY under every member.',success='>=3/4freshplants >=1007of1027; true class present, both planted and selected legal keys exactly reencrypt all9bodies certify every residual ciphertext-equivalent; unique union text exact. Every family member must complete in each credited case; caps UNRESOLVED, true capfailscase.',seals='Freeze pushed before generation, ciphertext-only input seals pushed before solves; all outputs and selections pushed before separate grading process opens answers. Single executor procedural separation, noOSisolation or humanblindness claim.',eye='Fresh gatepass only, four newly sealed strict Eye-parent null sweeps allEMPTY first, then one frozen parent sweep; same members/caps/selector. Print all complete classes or selector top5, A27v3reportonly.',workers=1,execution_pins=[pin(ROOT/'scripts'/p) for p in ['m88_1098_common.py','m88_1098_models.py','m88_1098_source.py','m88_1098_independent.py','m88_1098_campaign.py','m88_1098_eye.py']],census=pin(ROOT/'scripts/m87_1091_census.py'),selector_code=pin(ROOT/'scripts/bs1094_select.py'))
  write(R/f'{name}_FREEZE1098.json',f);eligible.append(name);budget-=f['frozen_price_seconds']
 write(R/'GATE_SELECTION1098.json',dict(eligible=eligible,deferred=deferred,gate_maximum=3,remaining_estimated_stage_budget_seconds=budget,rule='First3 control/price-ready survivors in frozen order; no replacement based on gate outcomes.'))
 clock('stage2_freezes_complete',eligible=eligible);checkpoint('freeze at most three complete small-key family gates before plants')
def prepare(name):
 clock('stage2_gate_prepare_before',family=name);p=R/f'{name}_FREEZE1098.json';pushed(p);f=read(p);books=sources(f['source_slot'],name);cases=[]
 for k,(book,key) in enumerate(zip(books,f['plant_keys'])):
  seed=f['gate_seed']+k;pt,prov,copies=source_join(seed,(ROOT/book['normalized']['path']).read_text());sig=list(range(83));random.Random(seed+3000).shuffle(sig);m=member(name,key);ct=encode(m,pt,sig);assert literal_encode(m,pt,sig)==ct;child,cert=make_null(m,ct,seed+1000,truth=pt);ms,hits=measures(ct,copies);checks=dict(lengths=ms['lengths'],forks=ms['forks']==36,mask=ms['mask49'],no_doubles=ms['doubles']==0,labels=ms['labels']==83,flat=ms['pearson']<=180,maxcount=ms['max_count']<=35,transport=ms['copies_found']>=12 and ms['non_identity']>=12)
  ip=G/f'inputs/{name}_gate_plant{k}.json';ap=G/f'answers/{name}_gate{k}.json';np_=G/f'inputs/{name}_gate_null{k}.json';cp=R/f'{name}_NULLCERT{k}_1098.json';write(ip,dict(ciphertext=ct));write(ap,dict(plaintext=pt,naming=sig,member_key=key,book=book['book'],provenance=prov));write(np_,dict(ciphertext=child));write(cp,cert)
  cases.append(dict(i=k,seed=seed,book=book['book'],plant=pin(ip),answer=pin(ap),null=pin(np_),certificate=pin(cp),facts=ms,fact_checks=checks,facts_pass=all(checks.values())))
 write(R/f'{name}_INPUT_SEAL1098.json',dict(cases=cases,before_solving=True,key_hidden=True,freeze=pin(p),source=pin(R/f'{name}_SOURCE1098.json')));clock('stage2_inputs_complete',family=name,facts=[c['facts_pass'] for c in cases]);checkpoint(name+' seal four fresh hidden-key plants and strict null inputs')
def run(name):
 clock('stage2_gate_run_before',family=name);p=R/f'{name}_INPUT_SEAL1098.json';pushed(p);rows=[]
 for case in read(p)['cases']:
  for kind in ['plant','null']:
   ct=read(ROOT/case[kind]['path'])['ciphertext'];sw=sweep(name,ct,f'{name}_gate_{kind}{case["i"]}');rows.append(dict(i=case['i'],kind=kind,sweep=sw))
 write(R/f'{name}_OUTPUT_SEAL1098.json',dict(calls=rows,before_answers=True,answers_not_opened_by_solver=True));clock('stage2_outputs_complete',family=name);checkpoint(name+' seal complete key sweeps and English choices before answers')
def grade(name):
 clock('stage2_gate_grade_before',family=name);p=R/f'{name}_OUTPUT_SEAL1098.json';pushed(p);outs=read(p)['calls'];rows=[]
 for c in read(R/f'{name}_INPUT_SEAL1098.json')['cases']:
  plant=next(r['sweep'] for r in outs if r['i']==c['i'] and r['kind']=='plant');null=next(r['sweep'] for r in outs if r['i']==c['i'] and r['kind']=='null');ans=read(ROOT/c['answer']['path']);ct=read(ROOT/c['plant']['path'])['ciphertext'];obj=read(ROOT/plant['union']['path']);sel=plant['selection'];w=read(ROOT/sel['selected']['path'])['selected'] if sel['status']=='SELECTED' else None;truth=ans['plaintext'];truecall=next(r['call'] for r in sweep_rows(plant) if r['key']==ans['member_key']);correct=sum(a==b for x,y in zip(truth,w['text']) for a,b in zip(x,y)) if w else 0
  replay_witness(member(name,ans['member_key']),ct,dict(text=truth,naming=ans['naming']),physical(member(name,ans['member_key']),ct));present=any(z['text']==truth for z in obj['witnesses']);selected_reencrypts=False
  if w:replay_witness(member(name,w['member_key']),ct,w,physical(member(name,w['member_key']),ct));selected_reencrypts=True
  complete=obj['status']=='COMPLETE';certified=complete and present and selected_reencrypts and truecall['status']=='COMPLETE';silent=all(r['call']['status']=='COMPLETE' and r['call']['classes']==0 for r in sweep_rows(null));success=certified and correct>=1007 and (obj['classes']!=1 or correct==1027) and c['facts_pass'];rank=None
  if present and w:
   idx=next(i for i,z in enumerate(obj['witnesses']) if z['text']==truth);rank=next(r['rank'] for r in read(ROOT/sel['ranks']['path']) if r['index']==idx)
  residual=[dict(body=b,offset=t,truth=a,selected=z) for b,(x,y) in enumerate(zip(truth,w['text'])) for t,(a,z) in enumerate(zip(x,y)) if a!=z] if w else []
  rows.append(dict(case=c['i'],book=c['book'],planted_key=ans['member_key'],selected_key=w['member_key'] if w else None,classes=obj['classes'],complete=complete,true_member_status=truecall['status'],correct=correct,total=1027,plant_rank=rank,planted_reencrypts=True,selected_reencrypts=selected_reencrypts,residuals_certified=certified,residuals=residual if certified else [],facts_pass=c['facts_pass'],null_silent=silent,plant_status_counts=plant['status_counts'],null_status_counts=null['status_counts'],success=bool(success),status='PASS' if success else 'FAIL' if complete else 'UNRESOLVED'))
 passed=sum(r['success'] for r in rows)>=3 and all(r['null_silent'] for r in rows);write(R/f'{name}_GRADE1098.json',dict(family=name,rows=rows,successes=sum(r['success'] for r in rows),null_failures=sum(not r['null_silent'] for r in rows),passed=passed,verdict='PASS' if passed else 'GATE_FAIL'));clock('stage2_family_complete',family=name,passed=passed,correct=[r['correct'] for r in rows]);checkpoint(name+' fresh unknown-key owner gate '+('PASS' if passed else 'FAIL'))
def stage2_summary():
 eligible=read(R/'GATE_SELECTION1098.json')['eligible'];write(R/'GATES1098.json',dict(rows=[read(R/f'{name}_GRADE1098.json') for name in eligible],gated=[name for name in eligible if read(R/f'{name}_GRADE1098.json')['passed']],maximum_three=True));clock('stage2_complete',gated=read(R/'GATES1098.json')['gated']);checkpoint('stage2 complete hidden-key family gates')
if __name__=='__main__':
 if len(sys.argv)==2:globals()[sys.argv[1]]()
 else:globals()[sys.argv[1]](sys.argv[2])
