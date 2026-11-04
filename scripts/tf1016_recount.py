"""Separate parsing, physical replay and verdict recount for step1016."""
from tf1016_common import *
from tf1016_packet import parse_input,pcost,witnesses
from tf1016_physical import encrypt,decode
from tf1016_certificate import certificate,passes,legal
from tf1016_nulls import null904
from tf1016_plants import PAIRS

def main():
 clock('stage5_recount_before');calls=[json.loads(s)for s in(G/'calls1016.jsonl').read_text().splitlines()]if(G/'calls1016.jsonl').exists()else[]
 assert len(calls)==len({s['name']for s in calls});by={};witness_count=0;characters=0
 for s in calls:
  ip=G/'inputs'/(s['name']+'.in');op=G/'outputs'/(s['name']+'.jsonl');assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];d=parse_input(ip);raw=[json.loads(t)for t in op.read_text().splitlines()];summary=raw[-1];hs=witnesses(op)
  assert summary['hits']==len(hs)==s['hits']and summary['status']==s['status']and summary['exhaustive']==s['exhaustive']
  assert d['A']==s['A']and d['cap']==60 and d['e']==1 and d['orth']==1 and d['domains']==[list(range(d['A'])),list(range(d['A'])),[0],[0]]
  assert [len(b)for b in d['ct']]==L and [len(b)for b in d['crib']]==SHAPE
  for h in hs:
   assert legal(h,d['A'])and encrypt('M61_A4',h['w'],h['q'],h['text'],d['A'])==d['ct']and decode('M61_A4',h['w'],h['q'],d['ct'],d['A'])==h['text']
   cc=[[b,t,c,h['text'][b][t],pcost(c,h['text'][b][t],d['A'],True)]for b,row in enumerate(d['crib'])for t,c in enumerate(row)if c!=h['text'][b][t]];errors=[sum(c[4]for c in cc if c[0]==b)for b in range(9)]
   assert max(errors)<=1 and errors==h['errors']and cc==h['corrections'];witness_count+=1;characters+=1027
  by[s['name']]=(s,d,hs)
 arms=[];regenerated_nulls=0
 for a in read(R/'GATE_RESULT1016.json')['arms']:
  A=a['A'];jobs=read(G/f'GATE_A{A}_jobs.json');rows=read(G/f'GATE_A{A}_rows.json');negative=[];success=[];truthcaps=0
  assert digest(rows)==a['all_rows_sha256'];seal=read(R/f'GATE_OUTPUT_SEAL_A{A}_1016.json');assert seal['sealed_before_answer_read']
  for i in range(4):
   ans=read(G/'answers'/f'GATE_A{A}_{i}.json');parent=next(j['ct']for j in jobs if j['tag']==f'p{i}');assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)==parent;characters+=1027
   selected=[]
   for s in rows:
    ss,d,hs=by[s['name']];assert d['ct']==next(j['ct']for j in jobs if j['name']==s['name'])
    if s['tag']==f'p{i}':selected+=hs
    if s['plant']==i and(s['tag']!=f'p{i}'or s['index']!=ans['hidden_index']):negative.append(s)
    if s['tag']==f'p{i}'and s['index']==ans['hidden_index']and not s['hits']and not s['exhaustive']:truthcaps+=1
   selected.sort(key=lambda h:(h['w'],h['q']));c=certificate(selected[0],ans,parent,A)if selected else None;g=a['grades'][i]
   assert g['passed']==bool(c and passes(c))and g['correct']==(c['correct']if c else 0)and g['certificate']==c
   success.append(g['passed'])
   rng=random.Random(ans['seed']);w=[rng.choice(d)for d in [list(range(A)),list(range(A)),[0],[0]]];q=list(range(83));rng.shuffle(q);assert w==ans['w']and q==ans['q']
   certs=read(R/f'GATE_NULL_CERTIFICATES_A{A}_1016.json')
   for k in range(2):
    nul,cert=null904(parent,1016400000+100*A+4*i+k,PAIRS);expected=next(z for z in certs if z['plant']==i and z['null']==k);assert all(cert[key]==v for key,v in expected.items()if key not in ['plant','null']);assert nul==next(j['ct']for j in jobs if j['tag']==f'n{i}_{k}');regenerated_nulls+=1
  passing=len(rows)==252 and sum(success)>=3 and len(negative)==248 and all(s['status']=='EMPTY'and s['exhaustive']for s in negative)and truthcaps==0
  assert passing==a['passed'];arms.append(dict(A=A,passed=passing,plants=sum(success),correct=[g['correct']for g in a['grades']],calls=len(rows),negative_calls=len(negative),negative_empty=sum(s['status']=='EMPTY'and s['exhaustive']for s in negative),negative_caps=sum(not s['exhaustive']for s in negative),negative_keys=sum(s['hits']for s in negative),truth_empty_caps=truthcaps))
 eyes=[];eye=read(R/'EYE_RESULT1016.json')
 for a in eye['arms']:
  A=a['A'];p=G/f'EYE_A{A}_rows.json'
  if not p.exists():assert a['eye_calls']==a['null_calls']==0;eyes.append(a);continue
  rows=read(p);nr=[s for s in rows if s['kind']=='null'];er=[s for s in rows if s['kind']=='eye'];assert len(nr)==a['null_calls']and len(er)==a['eye_calls']
  assert a['null_keys']==sum(by[s['name']][0]['hits']for s in nr)and a['eye_keys']==sum(by[s['name']][0]['hits']for s in er)
  assert a['null_caps']==sum(not by[s['name']][0]['exhaustive']for s in nr)and a['eye_caps']==sum(not by[s['name']][0]['exhaustive']for s in er)
  if er:assert len(nr)==1632 and all(s['status']=='EMPTY'and s['exhaustive']for s in nr)and next(z for z in arms if z['A']==A)['passed']
  ct=read(G/'EYE_INPUT1016.json')['ciphertext'];j=[27,30].index(A);certs=read(R/f'EYE_NULL_CERTIFICATES_A{A}_1016.json')
  for i in range(4):
   nul,cert=null904(ct,1016900000+4*j+i);assert cert==certs[i];regenerated_nulls+=1
   for s in nr:
    if s['null']==i:assert by[s['name']][1]['ct']==nul
  for s in er:assert by[s['name']][1]['ct']==ct
  eyes.append(a)
 for a in arms:
  if a['A']not in[z['A']for z in eyes]:
   assert not a['passed']and not any(n.startswith(f"EYE_A{a['A']}_")for n in by)
   eyes.append(dict(A=a['A'],status='NOT_RUN_GATE_FAILED',null_calls=0,eye_calls=0,null_keys=0,eye_keys=0,null_caps=0,eye_caps=0,complete=False))
 eyes.sort(key=lambda z:z['A'])
 write(R/'EYE_DISPOSITION1016.json',dict(arms=eyes,packet_read=eye['packet_read'],audit_note='Original campaign persisted the admitted arm; independently add the absent ungated alphabet only after verifying zero submitted calls. No solver output or gate verdict changes.'))
 result=dict(passed=True,gates=arms,eyes=eyes,native_calls=len(calls),all_witnesses_reencrypted=witness_count,characters_reencrypted=characters,nulls_regenerated_and_certified=regenerated_nulls,physical_caps=sum(not s['exhaustive']for s in calls),readable_eye=any(a.get('readable',False)for a in eye['arms']))
 write(R/'RECOUNT1016.json',result);clock('stage5_recount_done',calls=len(calls),witnesses=witness_count,characters=characters,regenerated_nulls=regenerated_nulls)
if __name__=='__main__':main()
