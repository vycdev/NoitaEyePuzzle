#!/usr/bin/env python3
"""Post-seal supplementary controls and deterministic status/prose rebuild.
These controls cannot retroactively become pre-pilot controls.
"""
import json,hashlib,statistics,itertools,sys,importlib.util
from pathlib import Path
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('audit',R/'audit434.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
def enc(x):return json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n'
def write(p,x):p.write_text(enc(x))
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def fixture(shift=False):
 out=[]
 for i in range(8):
  left=[0]*36;right=[0]+[1]*35
  hits=([1,2,3] if shift else [1,2,3,4])+([9,10,11,12,13,14,15] if shift else [9,10,11,12,13,14])
  for k in hits:right[1+k]=0
  out.append({'id':'K0','trial':i,'language':'en' if i<4 else 'fi','S':[left,right]})
 return out

def pipeline(out,rows,ref=(.25,.55)):
 out.mkdir(parents=True,exist_ok=True);write(out/'packet.json',rows); rows=read(out/'packet.json')
 assert len(rows)==8 and {x['trial'] for x in rows}==set(range(8)) and all(x['id']=='K0' for x in rows)
 assert sum(x['language']=='en' for x in rows)==4 and sum(x['language']=='fi' for x in rows)==4
 counts=a.metric(rows);write(out/'counts.json',counts);counts=read(out/'counts.json')
 d=list(a.draws(counts,434123,32));write(out/'draws.json',d); d=read(out/'draws.json')
 med=statistics.median(x['E8'] for x in counts);assert all(a.md(counts,x)==med for x in d)
 result={'median':med,'original_window':[.38,.52],'original_pass':.38<=med<=.52,'reference_band':list(ref),'inside_fixed_reference':ref[0]<=med<=ref[1],'status':{'398':'FAILED_CONTROL','406':'FAILED_CONTROL','419':'PILOT_STOP','426':'PENDING/NOT_READ'}}
 write(out/'table.json',result);(out/'report.md').write_text(f"median={med:.6f}; original_pass={result['original_pass']}; inside_reference={result['inside_fixed_reference']}; 426={result['status']['426']}\n")
 write(out/'manifest.json',{p.name:h(p) for p in out.iterdir() if p.is_file()});return result

def validate(out,packet_anchor):
 m=read(out/'manifest.json');assert all(h(out/name)==v for name,v in m.items());assert h(out/'packet.json')==packet_anchor
 rows=read(out/'packet.json');assert len(rows)==8 and {x['trial'] for x in rows}==set(range(8)) and all(x['id']=='K0' for x in rows)
 assert sum(x['language']=='en' for x in rows)==4 and sum(x['language']=='fi' for x in rows)==4
 counts=a.metric(rows);assert read(out/'counts.json')==counts
 draws=list(a.draws(counts,434123,32));assert read(out/'draws.json')==draws
 med=statistics.median(x['E8'] for x in counts);table=read(out/'table.json');assert table['median']==med and table['original_pass']==(.38<=med<=.52)
 assert table['inside_fixed_reference']==(.25<=med<=.55) and table['status']=={'398':'FAILED_CONTROL','406':'FAILED_CONTROL','419':'PILOT_STOP','426':'PENDING/NOT_READ'}
 assert (out/'report.md').read_text()==f"median={med:.6f}; original_pass={table['original_pass']}; inside_reference={table['inside_fixed_reference']}; 426=PENDING/NOT_READ\n"

def tests(root):
 root.mkdir(parents=True,exist_ok=True); base=root/'base';rebuild=root/'rebuild';shift=root/'shift'; x=pipeline(base,fixture());y=pipeline(rebuild,fixture());z=pipeline(shift,fixture(True)); assert x['median']==.4 and z['median']==.3 and x['original_pass'] and not z['original_pass'] and x['inside_fixed_reference'] and z['inside_fixed_reference'];assert {p.name:h(p) for p in base.iterdir()}=={p.name:h(p) for p in rebuild.iterdir()}
 anchor=h(base/'packet.json');validate(base,anchor);reject=[]
 for kind in ('packet','count','draw','missing','duplicate','language','arm','family','pending','table','prose'):
  d=root/kind;pipeline(d,fixture())
  if kind in ('packet','missing','duplicate','language','arm','family'):
   p=d/'packet.json';v=read(p)
   if kind=='packet':v[0]['S'][0][4]=8
   if kind=='missing':v.pop()
   if kind=='duplicate':v[-1]=v[0]
   if kind=='language':v[0]['language']='fi'
   if kind in ('arm','family'):v[0]['id']='LF4' if kind=='arm' else 'TC4'
   write(p,v)
  elif kind=='count':
   p=d/'counts.json';v=read(p);v[0]['S2']+=1;write(p,v)
  elif kind=='draw':
   p=d/'draws.json';v=read(p);v[0]['trials'][0]=(v[0]['trials'][0]+1)%4;write(p,v)
  elif kind in ('pending','table'):
   p=d/'table.json';v=read(p)
   if kind=='pending':del v['status']['426']
   else:v['original_pass']=False
   write(p,v)
  else:p=d/'report.md';p.write_text('wrong numerical prose\n')
  m=read(d/'manifest.json');m[p.name]=h(p);write(d/'manifest.json',m)
  try:validate(d,anchor)
  except (AssertionError,KeyError,ValueError):reject.append(kind)
  else:raise AssertionError('accepted '+kind)
 assert len(reject)==11
 write(root/'CONTROL_RECEIPT.json',{'timing':'post-pilot, post-seal: not pre-pilot credit','rehashed_corruptions_rejected':reject,'empty_rebuild':'byte identical','base_median':x['median'],'shifted_median':z['median'],'fixed_reference_classification_unchanged':True})

def report(out,counts,table):
 out.mkdir(parents=True,exist_ok=True)
 cs={s:read(counts/f'{s}_counts.json') for s in (398,406,419,370,393,381)}; ts=read(table);assert len(ts)==9 and {(x['pilot'],x['reference']) for x in ts}==set(itertools.product((398,406,419),(370,393,381)))
 status={'398':{'historical_stop':'FAILED_CONTROL','E8_only_pass':False},'406':{'historical_stop':'FAILED_CONTROL','E8_only_pass':False},'419':{'historical_stop':'PILOT_STOP','E8_only_pass':True},'426':{'historical_stop':'PENDING/NOT_READ','E8_only_pass':None}}
 for p in (398,406,419):
  med=statistics.median(x['E8'] for x in cs[p]);assert all(abs(t['pilot_median']-med)<1e-12 and t['original_pass']==status[str(p)]['E8_only_pass'] for t in ts if t['pilot']==p)
 write(out/'status.json',status);write(out/'table.json',ts)
 lines=['# Numerical audit reconstruction','','|Pilot|Reference|Median|Original interval|Reference band|Outside count|E8-only pass|','|---|---|---:|---|---|---:|---|']
 for t in ts:lines.append(f"|{t['pilot']}|{t['reference']}|{t['pilot_median']:.9f}|[{t['window'][0]:.2f}, {t['window'][1]:.2f}]|[{t['band'][0]:.9f}, {t['band'][1]:.9f}]|{t['reference_outside_count']}/50000|{t['original_pass']}|")
 lines+=['','Step 426: PENDING/NOT_READ.','Historical stops: 398 FAILED_CONTROL, 406 FAILED_CONTROL, 419 PILOT_STOP.','This is a descriptive reconstruction, not a new overall pass.']
 (out/'numerical_report.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':
 if sys.argv[1]=='tests':tests(Path(sys.argv[2]))
 elif sys.argv[1]=='report':report(Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]))
 else:raise ValueError('mode')
