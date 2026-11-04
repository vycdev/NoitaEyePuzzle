"""Physical finite oracles and exposed roots before any Eye input access."""
from sc1034_common import *
from sc1034_independent import roots
ctx=dict(globals());definitions(ROOT/'scripts/sf1028_menu.py',['accepts'],ctx);accepts=ctx['accepts']
ctx.update(G=OG);definitions(ROOT/'scripts/sf1028_controls.py',['actions','red_encrypt','enumerate_physical','filterset','equal'],ctx)
actions=ctx['actions'];enumerate_physical=ctx['enumerate_physical'];filterset=ctx['filterset']

def main():
 clock('stage1_controls_start');check(600,3000);suite=read(OLD/'CONTROL_SUITE1028.json');rows=[];faults=[];exposed=[];descriptive=[]
 try:
  for c in suite['cases']:
   raw=enumerate_physical(c['ct'],actions());truth=filterset(raw,c['entry']);assert len(truth)==c['oracle_keys']and digest(sorted(truth))==c['set_sha256']
   expected=sorted({w[0]*2+w[1]for w,q,t in truth});p=packet(c['ct'],c['entry'],2,N=6,cap=10,mode=1,rt=-1);x=call(f'root_control{c["i"]}',p);live=x['summary']['survivor_ids'];assert set(expected)<=set(live)
   ind,dead=roots(p);assert ind==live
   rows.append(dict(case=c['i'],complete_answer_roots=expected,survivors=live,complete_answers=len(truth),brute_force_reconstructed=True,all_answer_roots_survive=True,independent_physical_agrees=True,call=receipt(x)))
  # Select fault-sensitive full namings by independent brute force only.
  # No faulty consumer call occurs until the three selections are frozen.
  selected=[]
  for fault in[4,7,8]:
   for c in suite['cases']:
    raw=enumerate_physical(c['ct'],actions());good=filterset(raw,c['entry']);e=dict(c['entry'])
    if fault==7:e['ties']=[]
    if fault==8:e['unequal_fields']=[]
    bad=set()if fault==4 else filterset(raw,e)
    for q in sorted({x[1]for x in raw}):
     correct=sorted({w[0]*2+w[1]for w,qq,t in good if qq==q});wrong=sorted({w[0]*2+w[1]for w,qq,t in bad if qq==q})
     if correct!=wrong:
      selected.append(dict(fault=fault,case=c['i'],fixed=list(q),correct_roots=correct,faulty_roots=wrong));break
    if len(selected)==[4,7,8].index(fault)+1:break
  assert len(selected)==3;write(R/'ROOT_FAULT_SELECTION1034.json',dict(frozen_before_fault_calls=True,selected=selected,selection='independent physical enumeration over the frozen1028 packets with full naming supplied'))
  for z in selected:
   c=suite['cases'][z['case']];p=packet(c['ct'],c['entry'],2,N=6,cap=10,rt=-1,fixed=z['fixed']);x=call(f'fault_baseline{z["fault"]}',p);assert x['summary']['survivor_ids']==z['correct_roots']
   x=call(f'fault_injected{z["fault"]}',dict(p,fault=z['fault']));assert x['summary']['survivor_ids']==z['faulty_roots']and z['correct_roots']!=z['faulty_roots'];faults.append(dict(z,caught=True,call=receipt(x)))
  # All eight pilot and six gate truths from1028, all three form rungs.
  jobs=read(OG/'PILOT_JOBS1028.json');gate=read(OLD/'GATE1028.json')
  plants=[]
  for A in[27,30]:
   for i in range(4):
    j=next(j for j in jobs if j['A']==A and j['plant']==i and j['rung']=='F3'and j['kind']=='positive');ans=read(OG/'answers'/f'P_A{A}_{i}.json');plants.append((f'pilot_A{A}_{i}',A,j['ct'],ans,j['entry']))
  for arm in gate['arms']:
   A=arm['A'];gj=read(OG/f'GATE_A{A}_JOBS1028.json')
   for i in range(4):
    ap=OG/'answers'/f'GATE_A{A}_{i}.json'
    if not ap.exists():continue
    ans=read(ap);j=next(j for j in gj if j['tag']==f'p{i}'and j['index']==ans['hidden_index']);plants.append((f'gate_A{A}_{i}',A,j['ct'],ans,j['entry']))
  for tag,A,ct,ans,entry in plants:
   for rung in['F1','F3','F3S']:
    # Its original label identifies the exact matching frozen form.
    menu=read(G/f'MENU_A{A}_{rung}.json');ids={l['id']for l in entry['labels']if l['kind']=='real'};matches=[e for e in menu if any(l['id']in ids and l['kind']=='real'for l in e['labels'])and accepts(ans['text'],e)];assert matches
    e=matches[0];x=call(f'exposed_{tag}_{rung}',packet(ct,e,A));true=ans['w'][0]*A+ans['w'][1];assert true in x['summary']['survivor_ids'];exposed.append(dict(tag=tag,A=A,rung=rung,true_keyword=true,root_survivors=len(x['summary']['survivor_ids']),true_survives=True,call=receipt(x)))
  for A in[27,30]:
   for rung in['F1','F3','F3S']:
    for k in range(2):
     j=next(j for j in jobs if j['A']==A and j['rung']==rung and j['name']==f'P_A{A}_{rung}_null{k}');x=call(f'exposed_null_A{A}_{rung}_{k}',packet(j['ct'],j['entry'],A));descriptive.append(dict(A=A,rung=rung,null=k,root_survivors=len(x['summary']['survivor_ids']),call=receipt(x)))
  write(R/'ROOTMODE_CONTROLS1034.json',dict(status='PASS',finite=rows,complete_sets=12,bruteforce_truth_roots_preserved=True,faults=faults,root_set_faults_caught=3,exposed=exposed,matched_structural_nulls=descriptive,gate_credit=False,proof='Each literal or already named card forces its next letter and initial card origin. Shared origins must be injective. The same deterministic action follows; decoded field/fork constraints must hold. An empty simultaneous frontier intersection is impossible for every completion. No speculative naming, S/J forest, language ordering or scoring is called. Thus any full answer survives its keyword; survivor existence alone does not certify a full answer.'))
  clock('stage1_controls_complete',finite=12,faults=3,exposed_roots=len(exposed))
 except Exception as err:
  write(R/'ROOTMODE_CONTROLS1034.json',dict(status='FAILED_CONTROL',error=repr(err),finite=rows,faults=faults,exposed=exposed,matched_structural_nulls=descriptive,decode_stages_stopped=True));raise
if __name__=='__main__':main()
