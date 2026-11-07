"""Post-primary independent verification of fixed legality boundaries only."""
from kb1185_common import *
def call(m,ct,tag,supplied=None,fixed_h=None):
 calls=[]
 for cap in (60,120):
  ip=G/f'inputs/{tag}_{cap}.json';op=G/f'outputs/{tag}_{cap}.json';write(ip,dict(model=m,ciphertext=ct,seconds=cap,supplied=supplied,fixed_h=fixed_h));mon=child([PY,ROOT/'scripts/kb1185_direct.py',ip,op],cap+6,f'{tag}_{cap}');assert op.exists(),mon;o=read(op);calls.append(dict(input=pin(ip),output=pin(op),status=o['status'],seconds=o['seconds'],monitor=mon))
  if o['status']!='UNKNOWN':break
 return o,calls

def main():
 clock('stage4_independent_boundary_before');primary=read(R/'LEGALITY1185.json');assert primary['complete'];eyes=[r for r in primary['rows'] if r['kind']=='Eye'];jobs=[]
 for e in eyes:
  for label,d in [('last_SAT',e['last_SAT_depth']),('first_UNSAT',e['first_proven_UNSAT_depth'])]:
   if d:jobs.append(dict(host=e['host'],boundary=label,horizon=d,expected='SAT' if label=='last_SAT' else 'UNSAT'))
 sm=recipe('TOPDECK',3,n=5,A=2);sp=[[0,1,1,0,0],[1,0,1,1,0]];sn=list(range(5));sh=[1,2];sc=literal_encode(sm,sp,sn,sh);so,smoke_calls=call(sm,sc,'direct_synthetic_smoke',sn,sh);assert so['status']=='SAT' and so['witnesses'][0]['plaintext']==sp
 write(R/'REPLAY_FREEZE1185.json',dict(before_calls=True,primary=pin(R/'LEGALITY1185.json'),jobs=jobs,method='Independently unroll physical deck arrays per body. No clock rotation or trie sharing. Same public model; no LM, no crib and no selected plaintext.',code=pin(ROOT/'scripts/kb1185_direct.py'),cap_seconds=60,raised_cap_seconds=120,purpose='Verify the fixed primary existence boundaries, without changing their ranks, model selection or decode disposition. Only existing task-local Eye packet; no raw reopen.',positive_controls='Two dev full-size packets with key supplied, first20cells perbody. Same cap.',no_new_decode=True))
 checkpoint('stage4 freeze independent physical boundary verification')
 rows=[dict(kind='synthetic_smoke',status='PASS',calls=smoke_calls)]
 for host in ('TOPDECK','BANK1'):
  r=next(r for r in read(R/'DEV_INPUT_SEAL1185.json')['rows'] if r['host']==host);a=read(ROOT/r['answer']['path']);ct=[x[:20] for x in a['ciphertext']];o,c=call(a['model'],ct,f'direct_supplied_{host}',a['naming'],a['h']);assert o['status']=='SAT' and o['witnesses'][0]['plaintext']==[x[:20] for x in a['plaintext']];rows.append(dict(kind='supplied_control',host=host,horizon=20,calls=c,status='PASS'))
 ct=read(G/'inputs/EYE_INPUT1185.json')['ciphertext']
 for j in jobs:
  o,c=call(recipe(j['host'],3),[r[:j['horizon']] for r in ct],f'direct_Eye_{j["host"]}_{j["horizon"]}');state='PASS' if o['status']==j['expected'] else 'UNKNOWN_CAPPED' if o['status']=='UNKNOWN' else 'MISMATCH';rows.append(dict(kind='fixed_Eye_boundary',**j,calls=c,status=state))
 write(R/'DIRECT_BOUNDARY_REPLAY1185.json',dict(status='MISMATCH' if any(r['status']=='MISMATCH' for r in rows) else 'UNKNOWN_CAPPED' if any(r['status']=='UNKNOWN_CAPPED' for r in rows) else 'PASS',rows=rows,primary_unchanged=True,no_new_decode=True));clock('stage4_independent_boundary_complete')
if __name__=='__main__':main()
