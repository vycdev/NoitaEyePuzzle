from study450 import *
import study450 as m
P=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/wf_corner_confirmation_20261030')
m.OLD=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon25_two_sided_returns_20261030')
def fixture(kind,template):
 f=m.make_fixture(template,kind)
 for s in f:
  s['trial']+=15000000
  if kind=='SHRINK_S2' and s['id']=='WF11':
   i=s['trial']-465080000
   if not s['control']:
    total=66 if i%16<7 else 110; r=14 if total==66 else 28
    s['lag_counts']=[0]*64;s['lag_counts'][0]=r//2;s['lag_counts'][4]=r-r//2;s['lag_counts'][16]=total-r;s['S2']=total;s['E8']=r/total;s['counts']=[sum(s['lag_counts'][lo:hi]) for lo,hi in C.EDGES]
  if kind=='PARTIAL' and s['id']=='WF11' and not s['control']:
   i=s['trial']-465080000;total=54 if i%16<9 else 66;r=13 if total==54 else 14
   s['lag_counts']=[0]*64;s['lag_counts'][0]=r//2;s['lag_counts'][4]=r-r//2;s['lag_counts'][16]=total-r;s['S2']=total;s['E8']=r/total;s['counts']=[sum(s['lag_counts'][lo:hi]) for lo,hi in C.EDGES]
  if kind=='SUPPRESS' and s['id']=='WF11' and not s['control']:
   i=s['trial']-465080000;r=14 if i%16<8 else 34;total=66
   s['lag_counts']=[0]*64;s['lag_counts'][0]=r//2;s['lag_counts'][4]=r-r//2;s['lag_counts'][16]=total-r;s['S2']=total;s['E8']=r/total;s['counts']=[sum(s['lag_counts'][lo:hi]) for lo,hi in C.EDGES]
  if kind=='SUPPRESS' and s['id']=='WFD11' and not s['control']:
   r=30;total=110;s['lag_counts']=[0]*64;s['lag_counts'][0]=15;s['lag_counts'][4]=15;s['lag_counts'][16]=80;s['S2']=total;s['E8']=r/total;s['counts']=[sum(s['lag_counts'][lo:hi]) for lo,hi in C.EDGES]
  if kind=='UNDEFINED_H' and s['id']=='WF11':
   s['hazard']['first']=[0]*64;s['hazard']['risk']=[36]*64
  if kind=='MISSING_E8' and s['id']=='WF11':
   s['lag_counts']=[0]*64;s['counts']=[0]*5;s['S2']=0;s['E8']=None
 return f

def preflight():
 start=clock('preflight start');pins=read('INPUT_CLOSURE.json')['files']; [(_ for _ in ()).throw(AssertionError(p['path'])) if pin(p['path'])!=p else None for p in pins]
 replay=read('REPLAY_HASH_VALIDATION.json') if (OUT/'REPLAY_HASH_VALIDATION.json').exists() else json.loads((ROOT/'results/wf_corner_confirmation_v2_20261030/REPLAY_HASH_VALIDATION.json').read_text())
 for p in replay['pins']:assert pin(p['path'])==p
 copies=json.loads((ROOT/'results/wf_corner_confirmation_v2_20261030/COPIES.json').read_text())
 for p in copies:
  src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')/p['source']; cp=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')/p['copy']; assert pin(src)['sha256']==p['sha256'] or (src.name=='triangle419.py' and src.read_bytes()==cp.read_bytes()+b'\n')
  if cp.name=='common419.py':assert cp.read_text()==src.read_text().replace('CAP=14400','CAP=10800').replace("'four-hour time cap'","'three-hour time cap'")
  else:assert pin(cp)['sha256']==p['sha256']
  assert pin(OUT/cp.name)['sha256']==pin(cp)['sha256']
 qs=rows(P/'generated/replay437_packets.jsonl');ss=rows(P/'generated/replay437_scores.jsonl');assert [scored(q,True) for q in qs]==ss
 trials=sorted({s['trial'] for s in ss});checked(qs,ss,['WF00','WF11'],trials)
 save('AUTHENTICATION.json',dict(replay=replay,copy_count=len(copies),clock_exception='only CAP=14400 to 10800 and four-hour to three-hour assertion text', source_triangle_exception='step449 committed source has one extra final newline versus pinned step450 copy; executable text identical',legacy_scores_match=True))
 kinds=['FAILED_CONTROL','NULL_REACHES','NULL_zero_zero','SHRINK','SHRINK_S2','CORNER','EYE_CONSISTENT','PARTIAL','UNKNOWN_closure','IDENTICAL_ACTION_ARTEFACT','S2_qualifier','HAZARD_SHAPE_MISMATCH','BOTH_qualifiers','NO_qualifiers','SUPPRESS','UNDEFINED_H','MISSING_E8']
 results=[]
 for kind in kinds:
  f=fixture(kind,ss[0]);p=GEN/'rehearsal'/f'{kind}.jsonl';stream(p,f);f=rows(p);z=m.summary(f);b,ix=m.resample(f,465050000);co=dict(injected397=True,K0_E8=True,OR0_minus_K0_S2=True)
  if kind=='FAILED_CONTROL':co['injected397']=False
  d=m.decide450(z,b,co);expected=kind if kind in ['FAILED_CONTROL','NULL_REACHES','SHRINK','CORNER','EYE_CONSISTENT','PARTIAL'] else 'SHRINK' if kind in ['SHRINK_S2','SUPPRESS'] else 'NULL_REACHES' if kind in ['UNKNOWN_closure','NULL_zero_zero','MISSING_E8'] else 'CORNER'
  expectedq=[]
  if kind in ['IDENTICAL_ACTION_ARTEFACT','S2_qualifier','BOTH_qualifiers']:expectedq.append('IDENTICAL_ACTION_ARTEFACT')
  if kind in ['HAZARD_SHAPE_MISMATCH','BOTH_qualifiers']:expectedq.append('HAZARD_SHAPE_MISMATCH')
  assert d['verdict']==expected,(kind,d)
  assert d['qualifiers']==expectedq,(kind,d)
  if kind=='SHRINK_S2':assert d['original_pass_rate']>.15 and d['null_pass_rate']==0 and z['cells']['WF11']['S2']['median']>80 and contains(z['cells']['WF11']['E8']['central95'],.227)
  if kind=='UNKNOWN_closure':assert not d['criteria']['joint']
  save('generated/rehearsal/'+kind+'_result.json',dict(summary=z,resample=b,decision=d))
  results.append(dict(kind=kind,expected=expected,verdict=d['verdict'],qualifiers=d['qualifiers'],original=d['original_pass_rate'],null=d['null_pass_rate']))
 # Faults are reserialized and hashed before validation, including altered hash for packet-key fault.
 faults=[]
 for field in ['S2','support','key','null']:
  for mode in ['missing','duplicate','altered']:
   a,b=copy.deepcopy(qs),copy.deepcopy(ss);label=field+'_'+mode
   if field=='S2':
    if mode=='missing':del b[0]['S2']
    elif mode=='duplicate':a.append(copy.deepcopy(a[0]));b.append(copy.deepcopy(b[0]))
    else:b[0]['S2']+=1
   elif field=='support':
    if mode=='missing':del b[0]['triangle_agreements']
    elif mode=='duplicate':a[-1]=copy.deepcopy(a[0]);b[-1]=copy.deepcopy(b[0])
    else:b[0]['triangle_agreements']+=1
   elif field=='key':
    if mode=='missing':del a[0]['key']
    elif mode=='duplicate':a[0]['key']['deck'][0]=a[0]['key']['deck'][1]
    else:a[0]['key']['deck'][0],a[0]['key']['deck'][1]=a[0]['key']['deck'][1],a[0]['key']['deck'][0]
    if mode!='missing':a[0]['key_hash']=hashlib.sha256(json.dumps(a[0]['key'],separators=(',',':')).encode()).hexdigest()
   else:
    if mode=='missing':a.pop(1);b.pop(1)
    elif mode=='duplicate':a[1]['null_receipt']['P'][0]=a[1]['null_receipt']['P'][1]
    else:a[1]['S'][0][0]=(a[1]['S'][0][0]+1)%83
   pa=GEN/'rehearsal'/f'{label}_packets.jsonl';pb=GEN/'rehearsal'/f'{label}_scores.jsonl';stream(pa,a);stream(pb,b);pinned=[pin(pa),pin(pb)]
   try:checked(rows(pa),rows(pb),['WF00','WF11'],trials)
   except (AssertionError,KeyError,ValueError,IndexError):faults.append(dict(fault=label,rejected=True,pins=pinned))
   else:raise AssertionError('fault accepted '+label)
 save('REHEARSAL.json',dict(status='PASS',branches=results,faults=faults,elapsed=clock('preflight complete')-start))
 assert clock('preflight cap')-start<=2700
if __name__=='__main__':preflight()
