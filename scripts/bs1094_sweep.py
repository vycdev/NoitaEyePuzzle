"""Sealed unknown-member sweeps of Noita public-clock bank puzzle machines."""
from bs1094_family import *
from bs1094_eye import load_eye

def union_from(rows):
 ws={}
 for row in rows:
  if row['call']['status']!='COMPLETE':continue
  obj=read(ROOT/row['call']['output']['path'])
  for w in obj['witnesses']:
   v=dict(w,member_pair=row['pair'],member_name=row['call']['recipe']);key=tuple(map(tuple,w['text']))
   if key not in ws or (v['naming'],v['member_name'])<(ws[key]['naming'],ws[key]['member_name']):ws[key]=v
 return dict(status='COMPLETE',witnesses=sorted(ws.values(),key=lambda w:(w['text'],w['naming'],w['member_name'])),classes=len(ws),meaning='UnionofCOMPLETEcalls;individualUNRESOLVEDcallsremainunresolved,notassertedexhaustiveunion.')
def sweep_rows(sw):return read(ROOT/sw['member_calls']['path'])
def family_solve(m,ct,label):
 now=dt.datetime.now(dt.timezone.utc);assert (now-START).total_seconds()<12600
 ip=G/f'inputs/{label}_call.json';op=G/f'outputs/{label}.json';write(ip,dict(recipe=m,ciphertext=ct))
 obj=census(m,ct,120,65536);write(op,obj)
 call=dict(label=label,recipe=m['name'],status=obj['status'],classes=obj['classes'],seconds=obj['seconds'],cap_seconds=120,class_cap=65536,input=pin(ip),output=pin(op),utc_before=now.isoformat())
 with (G/'calls1094.jsonl').open('a') as f:f.write(canon(call)+'\n')
 print('CALL',label,obj['status'],obj['classes'],round(obj['seconds'],6),flush=True);return obj,call
def sweep(ct,label):
 clock('family_packet_before',label=label);rows=[]
 for pair in read(R/'FAMILY_FREEZE1094.json')['member_pairs']:
  m=member(pair);obj,call=family_solve(m,ct,f'{label}_{m["name"]}');rows.append(dict(pair=pair,call=call))
  write(G/f'outputs/{label}.progress.json',dict(rows=rows))
 obj=union_from(rows);up=G/f'outputs/{label}.union.json';write(up,obj);sel,_=ranked(obj,label+'_union')
 receipt=G/f'outputs/{label}.members.json';write(receipt,rows)
 return dict(label=label,member_calls=pin(receipt),status_counts=dict(collections.Counter('UNRESOLVED' if r['call']['status']!='COMPLETE' else 'EMPTY' if not r['call']['classes'] else 'NONEMPTY' for r in rows)),union=pin(up),selection=sel)
def prepare():
 clock('stage3_prepare_before');p=R/'FAMILY_FREEZE1094.json';pushed(p);f=read(p);books=sources('FAMILY');build_detectors();cases=[]
 for k,(b,pair) in enumerate(zip(books,f['plant_pairs'])):
  seed=f['gate_seed']+k;m=member(pair);pt,prov,copies=source_join(seed,(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(seed+3000).shuffle(sig);ct=encode(m,pt,sig);child,cert=make_null(m,ct,seed+1000,truth=pt);ms,hits=measures(ct,copies);checks=facts(ms)
  ip=G/f'inputs/FAMILY_plant{k}.json';ap=G/f'answers/FAMILY_{k}.json';np_=G/f'inputs/FAMILY_null{k}.json';cp=R/f'FAMILY_NULLCERT{k}_1094.json'
  write(ip,dict(ciphertext=ct));write(ap,dict(plaintext=pt,naming=sig,member_pair=pair,book=b['book'],provenance=prov));write(np_,dict(ciphertext=child));write(cp,cert)
  cases.append(dict(i=k,seed=seed,book=b['book'],plant=pin(ip),answer=pin(ap),null=pin(np_),certificate=pin(cp),facts=ms,fact_checks=checks,facts_pass=all(checks.values())))
 write(R/'FAMILY_INPUT_SEAL1094.json',dict(cases=cases,before_solving=True,freeze=pin(p),source=pin(R/'FAMILY_SOURCE1094.json'),member_hidden_from_solver=True))
 clock('stage3_inputs_complete',facts_pass=[r['facts_pass'] for r in cases]);checkpoint('seal four fresh unknown-member plants and strict nulls before solving')
def run():
 clock('stage3_run_before');p=R/'FAMILY_INPUT_SEAL1094.json';pushed(p);outs=[]
 for case in read(p)['cases']:
  for kind in ['plant','null']:
   ct=read(ROOT/case[kind]['path'])['ciphertext'];result=sweep(ct,f'FAMILY_gate_{kind}{case["i"]}');outs.append(dict(i=case['i'],kind=kind,sweep=result))
 write(R/'FAMILY_OUTPUT_SEAL1094.json',dict(calls=outs,before_grading=True,answers_not_opened_by_solver=True))
 clock('stage3_outputs_complete');checkpoint('seal family sweeps and union English selections before separate grading')
def grade():
 clock('stage3_grade_before');p=R/'FAMILY_OUTPUT_SEAL1094.json';pushed(p);outs=read(p)['calls'];rows=[]
 for case in read(R/'FAMILY_INPUT_SEAL1094.json')['cases']:
  k=case['i'];plant=next(c['sweep'] for c in outs if c['i']==k and c['kind']=='plant');null=next(c['sweep'] for c in outs if c['i']==k and c['kind']=='null');ans=read(ROOT/case['answer']['path']);ct=read(ROOT/case['plant']['path'])['ciphertext'];truth=ans['plaintext'];m=member(ans['member_pair']);replay_witness(m,ct,dict(text=truth,naming=ans['naming']),physical(m,ct));truecall=next(r['call'] for r in sweep_rows(plant) if r['pair']==ans['member_pair']);obj=read(ROOT/plant['union']['path']);sel=plant['selection'];w=read(ROOT/sel['selected']['path'])['selected'] if sel['status']=='SELECTED' else None
  correct=sum(a==b for x,y in zip(truth,w['text']) for a,b in zip(x,y)) if w else 0
  present=any(v['text']==truth for v in obj['witnesses']);certified=w is not None and present and truecall['status']=='COMPLETE'
  if w:
   wm=member(w['member_pair']);replay_witness(wm,ct,w,physical(wm,ct))
  silent=all(r['call']['status']=='COMPLETE' and r['call']['classes']==0 for r in sweep_rows(null));success=certified and correct>=1007 and (obj['classes']!=1 or correct==1027) and case['facts_pass']
  rank=None
  if present:
   idx=next(i for i,v in enumerate(obj['witnesses']) if v['text']==truth);rank=next(r['rank'] for r in read(ROOT/sel['ranks']['path']) if r['index']==idx)
  rows.append(dict(case=k,book=case['book'],planted_pair=ans['member_pair'],selected_pair=w['member_pair'] if w else None,true_member_status=truecall['status'],classes_complete_union=obj['classes'],correct=correct,total=1027,plant_rank=rank,residuals_certified=certified,exact9body_reencryption=bool(w),source_facts_pass=case['facts_pass'],null_silent=silent,plant_status_counts=plant['status_counts'],null_status_counts=null['status_counts'],success=bool(success),status='PASS' if success else 'UNRESOLVED' if truecall['status']!='COMPLETE' else 'FAIL'))
 passed=sum(r['success'] for r in rows)>=3 and all(r['null_silent'] for r in rows)
 write(R/'FAMILY_GRADE1094.json',dict(rows=rows,successes=sum(r['success'] for r in rows),null_failures=sum(not r['null_silent'] for r in rows),passed=passed,verdict='PASS' if passed else 'GATE_FAIL'))
 clock('stage3_complete',successes=sum(r['success'] for r in rows),passed=passed);checkpoint('fresh unknown-member family recovery gate '+('PASS' if passed else 'FAIL'))
def eye():
 clock('stage4_eye_before');gp=R/'FAMILY_GRADE1094.json';pushed(gp);assert read(gp)['passed'];guard=R/'FAMILY_EYE_ACCESS1094.json';assert not guard.exists()
 write(R/'FAMILY_EYE_FREEZE1094.json',dict(before_parent_access=True,gate=pin(gp),family_freeze=pin(R/'FAMILY_FREEZE1094.json'),null_seeds=[1094600000+k for k in range(4)],parent_sweeps=1,packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',prediction='Atleastonecompletelegalallninebodyclassinthedeclaredfrozenmemberfamily;allninestructuralfactsalreadyknown.Nocopyplaintextconstraints.',wrapper=pin(Path(__file__)),null_rule='AllfourparentscramblesmustcompleteEMPTYineverymemberbeforeonesoleparentsweep.',readout='Per-membercounts;eachCOMPLETEnonemptygetsunchangedEnglishselectorandtop5verbatim;A27v3reportonly. UNRESOLVEDnotexclusion.'))
 checkpoint('freeze one owner-gated family Eye sweep and four parent null sweeps')
 write(guard,dict(status='READING_AFTER_GATE',parent_sweeps=0));ct,source=load_eye();ip=G/'inputs/FAMILY_eye.json';write(ip,dict(ciphertext=ct));build_detectors();nulls=[]
 # No truth is supplied: the null proposal law is independent of bank member.
 for k,seed in enumerate(read(R/'FAMILY_EYE_FREEZE1094.json')['null_seeds']):
  child,cert=make_null(member(read(R/'FAMILY_FREEZE1094.json')['member_pairs'][0]),ct,seed);np_=G/f'inputs/FAMILY_eye_null{k}.json';cp=R/f'FAMILY_EYE_NULLCERT{k}_1094.json';write(np_,dict(ciphertext=child));write(cp,cert);nulls.append(dict(i=k,seed=seed,input=pin(np_),certificate=pin(cp)))
 write(R/'FAMILY_EYE_NULL_INPUT_SEAL1094.json',dict(parent=pin(ip),rows=nulls,before_solving=True));checkpoint('seal four strict family Eye-parent null inputs')
 results=[]
 for row in nulls:results.append(dict(i=row['i'],sweep=sweep(read(ROOT/row['input']['path'])['ciphertext'],f'FAMILY_eye_null{row["i"]}')))
 write(R/'FAMILY_EYE_NULL_OUTPUT_SEAL1094.json',dict(rows=results,before_parent=True));checkpoint('seal four complete family Eye-parent null sweeps before parent')
 silent=all(all(r['call']['status']=='COMPLETE' and r['call']['classes']==0 for r in sweep_rows(q['sweep'])) for q in results)
 if not silent:
  write(guard,dict(status='BLOCKED_BY_NULL',parent_sweeps=0));write(R/'FAMILY_EYE1094.json',dict(verdict='UNRESOLVED_NULL',parent_sweeps=0));checkpoint('record family Eye null blockage');return
 write(guard,dict(status='PARENT_SWEEP_STARTED',parent_sweeps=1,source=source));out=sweep(ct,'FAMILY_eye_parent');write(R/'FAMILY_EYE_CLASS_SEAL1094.json',dict(sweep=out,before_readout=True));write(guard,dict(status='SEALED',parent_sweeps=1,source=source));checkpoint('seal sole family Eye sweep before per-member readout')
def readout():
 clock('stage4_readout_before');p=R/'FAMILY_EYE_CLASS_SEAL1094.json';pushed(p);out=read(p)['sweep'];cards=[];ns=dict(globals(),ALPH=ABC,_MODEL=None);defs(ROOT/'scripts/ec1075_readability.py',{'model','features'},ns)
 for row in sweep_rows(out):
  if row['call']['status']!='COMPLETE' or not row['call']['classes']:continue
  obj=read(ROOT/row['call']['output']['path']);sel,order=ranked(obj,'FAMILY_eye_member_'+row['call']['recipe']);ct=read(ROOT/row['call']['input']['path'])['ciphertext'];m=member(row['pair']);ranks=read(ROOT/sel['ranks']['path']);top=[]
  for i in order[:5]:
   w=obj['witnesses'][i];replay_witness(m,ct,w,physical(m,ct));card=ns['features'](w['text']);texts=[''.join(ABC[a] for a in body) for body in w['text']];top.append(dict(plaintext=texts,naming=w['naming'],score=next(v['score'] for v in ranks if v['index']==i),A27_v3=card,exact9body_reencryption=True));print('EYE_TOP',row['pair'],canon(texts),canon(card),flush=True)
  cards.append(dict(pair=row['pair'],selection=sel,top5=top))
 rp=G/'outputs/FAMILY_eye_readout.json';write(rp,dict(rows=cards));write(R/'FAMILY_EYE1094.json',dict(parent_sweeps=1,status_counts=out['status_counts'],verdict='EYE_EMPTY' if out['status_counts'].get('EMPTY')==len(sweep_rows(out)) else 'EYE_CLASSES_OR_UNRESOLVED',members=len(sweep_rows(out)),readout=pin(rp),report_only_v3_passes=sum(c['A27_v3']['accepted_v3'] for q in cards for c in q['top5']),sweep=out))
 clock('stage4_complete',status_counts=out['status_counts']);checkpoint('report sole family Eye sweep member statuses and complete-class readouts')
if __name__=='__main__':globals()[sys.argv[1]]()
