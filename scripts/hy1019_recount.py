import sys;sys.dont_write_bytecode=True
"""Separate saved-stream census and physical-card replay; never runs a search."""
from hy1019_common import *
PH=load_module(ROOT/'scripts/hy1019_physical.py','recount_physical1019')
from hy1019_certificate import certificate,passes

def tiny_decode(w,q,ct,A,N):
 C=[3*a for a in range(A)];physical={C[a]:2*((a+w[1])%A)for a in range(A)};left=iter(p for p in range(N)if p not in physical.values())
 for p in range(N):
  if p not in physical:physical[p]=next(left)
 initial=[physical[p]for p in q];bank=[2*a for a in range(A)];other=[p for p in range(N)if p not in bank];moves=[]
 for a in range(A):
  b=(a+w[1])%A
  if not b:m=[(p-1)%N for p in range(N)]
  else:
   inv={}
   for group,step in[(bank,b+w[0]),(other,3*b+w[0])]:
    for j,p in enumerate(group):inv[p]=group[(j-step)%len(group)]
   m=[(inv[p]-1)%N for p in range(N)]
  moves.append(m)
 out=[]
 for body in ct:
  positions=initial[:];row=[]
  for label in body:
   letter=next(a for a in range(A)if 2*((a+w[1])%A)==positions[label]);row.append(letter);assert positions.index(2*((letter+w[1])%A))==label;positions=[moves[letter][p]for p in positions]
  out.append(row)
 return out

def main():
 clock('stage5_recount_begin');calls=[json.loads(z)for z in(G/'CALLS1019.jsonl').read_text().splitlines()];rows=[];chars=0;witnesses=0;byname={};texts={}
 for s in calls:
  name=s['name'];assert name not in byname;byname[name]=s;ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.jsonl';assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];p=packet995(ip)
  if name.startswith(('gate_A','eye_A')):assert p['q']==[-1]*83 and p['domains']==[list(range(p['a'])),list(range(p['a'])),[0],[0]]and list(map(len,p['cr']))==OPEN and list(map(len,p['ct']))==L and p['limit']==1 and p['en']==0
  out=[json.loads(z)for z in op.read_text().splitlines()];summary=out[-1];hs=[h for h in out if h['type']=='witness'];assert summary['keys']==len(hs)==s['keys']and all(s[k]==summary[k]for k in['status','nodes']);tt=[]
  for h in hs:
   w,q=h['keyword'],h['q'];assert sorted(q)==list(range(p['n']))and all(v in d for v,d in zip(w,p['domains']))and all(f<0 or f==q[l]for l,f in enumerate(p['q']))
   if p['n']==83:text=PH.decode('M61_A4',w,q,p['ct'],p['a']);assert text is not None and PH.encrypt('M61_A4',w,q,text,p['a'])==p['ct']
   else:text=tiny_decode(w,q,p['ct'],p['a'],p['n'])
   assert all(t[:len(c)]==c for t,c in zip(text,p['cr']));tt.append((h,text));chars+=sum(map(len,text));witnesses+=1
  texts[name]=tt;rows.append(dict(name=name,status=s['status'],keys=len(hs),physical_replay=True))
 seals=0
 # Exact owned compact seal allowlist only; no discovery in historical results.
 for p in sorted(R.glob('*SEAL*.json')):
  d=read(p)
  if'seal_path'in d:
   assert sha(d['seal_path'])==d['sha256'];d=read(d['seal_path'])
  if'outputs'not in d:continue
  for r in d['outputs']:assert sha(G/f'outputs/{r["name"]}.jsonl')==r['sha256'];seals+=1
 dev=read(R/'DEVELOPMENT1019.json');dd=read(R/'DEVELOPMENT_FREEZE1019.json');devrows=[]
 for row in dev['rows']:
  job=next(j for j in dd['jobs']if j['id']==row['plant']);ans=read(job['answer']);hh=[(h,t)for name in row['stage_calls']for h,t in texts[name]];found=bool(hh)and hh[0][1]==ans['text'];assert found==row['truth'];assert row['recovered300']==(found and row['first_witness_seconds']<=300);assert row['recovered600']==(found and row['first_witness_seconds']<=600);devrows.append(dict(plant=row['plant'],candidate=row['candidate'],truth=found))
 gates=[]
 for A in[27,30]:
  p=R/f'GATE_A{A}.json'
  if not p.exists():continue
  gate=read(p)
  if gate['verdict']=='NOT_STARTED_TIME':gates.append(dict(A=A,verdict=gate['verdict'],calls=0));continue
  passes_n=0;negcalls=0;negkeys=0
  for r in gate['records']:
   if'stage_calls'not in r:continue
   hh=[(h,t)for name in r['stage_calls']for h,t in texts[name]];assert len(hh)==r['keys'];last=byname[r['stage_calls'][-1]];assert r['status']==('KEY'if hh else'EMPTY'if last['status']=='EMPTY'else'UNRESOLVED_NO_TEXT');assert r['caps']==sum(byname[n]['status']=='UNKNOWN'for n in r['stage_calls'])
   if r['kind']=='plant':
    ans=read(G/f'answers/gate_A{A}_p{r["plant"]}.json');p0=packet995(G/f'inputs/{r["stage_calls"][0]}.in');assert PH.encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)==p0['ct'];passed=False
    if hh:c=certificate(dict(w=hh[0][0]['keyword'],q=hh[0][0]['q'],text=hh[0][1]),ans,p0['ct'],A);passed=passes(c)and r['first_witness_seconds']is not None and r['first_witness_seconds']<=read(R/'HYBRID1019.json')['C'];assert c['correct']==r['certificate']['correct']
    assert passed==r['pass_owner'];passes_n+=passed
   else:negcalls+=1;negkeys+=len(hh);assert r['negative_no_key']==(not bool(hh))
  verdict='PASS'if passes_n>=3 and negcalls==8 and negkeys==0 else'FAIL';assert verdict==gate['verdict'];gates.append(dict(A=A,verdict=verdict,positives=passes_n,negative_calls=negcalls,negative_keys=negkeys))
 eyes=[]
 for A in[27,30]:
  p=R/f'EYE_A{A}.json'
  if not p.exists():continue
  eye=read(p)
  if'calls_path'in eye:
   assert sha(eye['calls_path'])==eye['calls_sha256'];rr=read(eye['calls_path']);assert len(rr)==eye['calls'];assert len({r['name']for r in rr})==len(rr);assert eye['parent_calls']==sum(r['kind']=='parent'for r in rr)
   for r in rr:
    hh=[(h,t)for n in r['stage_calls']for h,t in texts[n]];last=byname[r['stage_calls'][-1]];assert r['keys']==len(hh);assert r['caps']==sum(byname[n]['status']=='UNKNOWN'for n in r['stage_calls']);assert r['status']==('KEY'if hh else'EMPTY'if last['status']=='EMPTY'else'UNRESOLVED_NO_TEXT')
   assert eye['keys']==sum(r['keys']for r in rr)and eye['caps']==sum(r['caps']for r in rr)
   for position in eye['positions']:
    done=[r for r in rr if r['kind']==position['kind']]
    if position['status'].startswith('COMPLETE_NO_KEY'):assert len(done)==position['total']and not any(r['keys']for r in done)
   if eye['packet_read_for_conditioning']:
    from hy1019_eye_nulls import certificate as null_certificate
    packet=ROOT/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json';assert sha(packet)==read(R/'EYE_RUN1019.json')['packet_sha256'];parent=read(packet)['ciphertext'];seal0=read(R/f'EYE_NULL_SEAL_A{A}.json')
    for c0 in seal0['certificates']:
     assert sha(c0['path'])==c0['sha256'];null=read(c0['path']);cert=null_certificate(parent,null['ciphertext'],null['certificate']['permutation']);assert cert['label']=='NULL_CERTIFIED'and cert['null_sha256']==null['certificate']['null_sha256']
  stages=[byname[n]for r in rr for n in r['stage_calls']]if'calls_path'in eye else[]
  eyes.append(dict(A=A,calls=eye['calls'],parent_calls=eye['parent_calls'],null_calls=eye['null_calls'],keys=eye['keys'],caps=eye['caps'],language_evaluations=sum(s.get('evaluations',0)for s in stages),nodes=sum(s['nodes']for s in stages),keyword_pairs_finished=sum(s['keywords_finished']for s in stages),all_root_rejected=bool(stages)and all(s['status']=='EMPTY'and s['nodes']==0 and s.get('evaluations',0)==0 and s['keywords_finished']==A*A for s in stages)))
 write(G/'RECOUNT_CALLS1019.json',rows)
 write(R/'RECOUNT1019.json',dict(status='PASS',calls=len(calls),witnesses=witnesses,reencrypted_characters=chars,sealed_output_references=seals,development=devrows,gates=gates,eyes=eyes,calls_path=str(G/'RECOUNT_CALLS1019.json'),calls_sha256=sha(G/'RECOUNT_CALLS1019.json'),rule='No search reruns; every saved witness independently physically decoded and reencrypted. Caps never converted to rejections.'))
 clock('stage5_recount_complete',calls=len(calls),witnesses=witnesses,characters=chars)
if __name__=='__main__':main()
