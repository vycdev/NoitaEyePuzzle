"""One frozen Eye sweep per admitted alphabet, certified full-menu nulls first."""
from m74g_1014_common import *
from m74g_1014_gate import entries
from m74g_1014_search import ladder
from m74g_1014_nulls import generate
from m74g_1014_physical import replay

def review(h,A,model,name):
 from m74g_1014_scorer import prepare
 sc=prepare();literal=[''.join(ALPH[A][a]for a in row)for row in h['text']]
 norm=[['abcdefghijklmnopqrstuvwxyz '.index(c)for c in ''.join('a'if x in 'äå'else'o'if x=='ö'else x for x in row)]for row in literal]
 f=sc.features(norm);ind=sc.independent_features(norm)
 for k in f:
  if type(f[k])in[int,float]:assert abs(f[k]-ind[k])<1e-7
  else:assert f[k]==ind[k]
 out=dict(name=name,A=A,model=model,result_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),rule='Pinned '+model+' actions; fixed933 public glyph IDs; A27reader3a/A30floor83a30; nine body resets; exported full legal keyword and card naming',w=h['w'],q=h['q'],text=literal,A27_v3=f,Finnish_report_only=A==30)
 write(R/f'WITNESS_{name}_1014.json',out);print(canon(out),flush=True)
 return out

def sweep(tag,A,es,callfun,cap_rule,seed0,budget=2400):
 start=time.monotonic();clock(tag+'_before',A=A)
 packet=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json';assert sha(packet)=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 ct=read(packet)['ciphertext'];validate_framing(ct)
 write(R/f'{tag}_ACCESS1014.json',dict(A=A,packet_sha256=sha(packet),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),gate_admitted=True,prior_allnine_geometry_calibration=True))
 nulls=[];certs=[];records=[];witnesses=[];incomplete=None
 for i in range(4):
  nul,cert=generate(ct,seed0+i);assert cert['label']=='NULL_CERTIFIED';cert['name']=f'{tag}_n{i}';certs.append(cert);nulls.append(nul);write(G/'inputs'/f'{tag}_n{i}.json',dict(ct=nul))
 write(R/f'{tag}_NULL_CERTIFICATES1014.json',certs);write(G/'inputs'/f'{tag}_parent.json',dict(ct=ct))
 # Frozen1012 calls require660seconds for ladder plus120seconds reserve.
 reserve=780 if cap_rule=='60/600'else 180
 for i,parent in enumerate(nulls+[ct]):
  role='null'if i<4 else'eye'
  for k,e in enumerate(es):
   if time.monotonic()-start+reserve>=budget or elapsed()+MACHINE_ALLOWANCE+reserve+1500>=13800:
    incomplete=dict(reason='full applicable call cap and reserve no longer fit',role=role,null=i if i<4 else None,entry=k);break
   s,hs,ss=callfun(f'{tag}_{"n"+str(i)if i<4 else"eye"}_{k:03}',parent,e,A)
   records.append(dict(role=role,null=i if i<4 else None,rank=k,entry=e['id'],kind=e['kind'],summary=s,physical=[z['name']for z in ss],witnesses=len(hs)))
   if hs:
    for h in hs:
     replay('CL'if tag.startswith('CL')else'M61_A4',h['w'],h['q'],h['text'],parent,A)
     witnesses.append(review(h,A,'CL'if tag.startswith('CL')else'M61_A4',s['name']))
    incomplete=dict(reason='legal key; frozen sweep stopped for complete text review',role=role,entry=k);break
   if not s['exhaustive']:
    incomplete=dict(reason='unresolved capped call',role=role,entry=k);break
  print(tag,role,i,sum(q['role']==role for q in records),flush=True)
  if incomplete:break
 nullrows=[r for r in records if r['role']=='null'];eyerows=[r for r in records if r['role']=='eye']
 null_complete=len(nullrows)==4*len(es)and all(r['summary']['exhaustive']and not r['witnesses']for r in nullrows)
 assert not eyerows or null_complete,'actual menu prohibited until every null exhausts empty'
 unrun=[]
 done={(r['role'],r['null'],r['rank'])for r in records}
 for i in range(5):
  role='null'if i<4 else'eye';n=i if i<4 else None
  missing=[k for k in range(len(es))if(role,n,k)not in done]
  if missing:
   ranges=[];a=prev=missing[0]
   for k in missing[1:]:
    if k!=prev+1:ranges.append([a,prev+1]);a=k
    prev=k
   ranges.append([a,prev+1]);unrun.append(dict(role=role,null=n,canonical_ranges=ranges))
 out=dict(tag=tag,A=A,menu=len(es),null_calls=len(nullrows),eye_calls=len(eyerows),null_keys=sum(r['witnesses']for r in nullrows),eye_keys=sum(r['witnesses']for r in eyerows),null_caps=sum(not r['summary']['exhaustive']for r in nullrows),eye_caps=sum(not r['summary']['exhaustive']for r in eyerows),nulls_certified=len(certs),nulls_complete=null_complete,counts={kind:sum(r['kind']==kind for r in eyerows)for kind in ['real','D1','D2']},status='EYE_EMPTY'if not unrun and not witnesses else'EYE_CANDIDATE'if witnesses and eyerows else'EYE_PARTIAL'if null_complete else'NULLS_INCOMPLETE_EYE_BLOCKED',incomplete=incomplete,unrun=unrun,machine_seconds=time.monotonic()-start,witnesses=witnesses,readable=any(w['A27_v3']['accepted_v3']for w in witnesses))
 write(G/f'{tag}_CONTEXTS1014.json',records)
 seals=[dict(name=n,sha256=sha(G/'outputs'/(n+'.jsonl')))for r in records for n in r['physical']]
 write(R/f'{tag}_OUTPUT_SEAL1014.json',dict(outputs=seals,digest=digest(seals)))
 write(R/f'{tag}_RESULT1014.json',out)
 draft=read(R/'REQUEST_DRAFT_1014.json')if(R/'REQUEST_DRAFT_1014.json').exists()else dict(submitted=False,arms=[])
 draft['arms'].append(dict(tag=tag,A=A,menu=len(es),unrun=unrun,reason=incomplete,price_forecast_only=True,completed_calls=len(records),measured_seconds_per_call=sum(r['summary']['wall_seconds']for r in records)/max(1,len(records)),no_external_queue_action=True));write(R/'REQUEST_DRAFT_1014.json',draft)
 clock(tag+'_done',A=A,status=out['status'],calls=len(records));return out

def main():
 clock('stage2_before');assert read(R/'SCORER1014.json')['passed'];arms=[]
 gates=read(R/'GATE_ADMISSION1014.json')['arms']
 for a in gates:
  A=a['A']
  if not a['passed']:
   arms.append(dict(A=A,status='NO_GATE_PASS',eye_calls=0,null_calls=0,eye_keys=0,null_keys=0))
   d=read(R/'REQUEST_DRAFT_1014.json')if(R/'REQUEST_DRAFT_1014.json').exists()else dict(submitted=False,arms=[])
   d['arms'].append(dict(tag=f'A4_A{A}',A=A,status='BLOCKED_FAILED_GATE',runnable=False,reason='Frozen capped-negative owner gate failed; no Eye/null call authorized',unrun=[dict(role='null'if i<4 else'eye',null=i if i<4 else None,canonical_ranges=[[0,408]])for i in range(5)]));write(R/'REQUEST_DRAFT_1014.json',d);continue
  arms.append(sweep(f'A4_A{A}',A,entries(A),ladder,'60/600',1012900000+4*(0 if A==27 else 1)))
 write(R/'EYE_RESULT1014.json',dict(arms=arms));clock('stage2_complete')
if __name__=='__main__':main()
