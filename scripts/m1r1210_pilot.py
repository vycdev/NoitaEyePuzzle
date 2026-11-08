"""Sealed1199 exposed replay with the independently controlled engine."""
from m1r1210_xrun import *
DONOR=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
def sealed(row):
 p=DONOR/row['path'];q=pin(p);assert(q['sha256'],q['bytes'])==(row['sha256'],row['bytes']);return read(p)
def select(o,cfg,ct,rtl=False):
 if o['status']!='SAT':return None,dict(selected='none')
 import numpy as np
 tables={}
 for row in read(ROOT/'results/rgate_1199_20261108/SELECTOR1199.json')['sources']:
  p=DONOR/row['table']['path'];assert pin(p)['sha256']==row['table']['sha256'];tables[row['language']]=np.load(p)
 q=o['solutions'][0];choices=[q];labels=['identity']
 if q['key']['power']==1:
  k=key(q);kk=k|dict(multiplier=(-k['multiplier'])%83,shift=(k['shift']+28*k['multiplier'])%83,tau=k['tau'][::-1]);rr=q|dict(key=kk,tau=kk['tau'],plaintext=[[26-a for a in r]for r in q['plaintext']]);verify(rr,cfg,ct,rtl);choices.append(rr);labels.append('reflection')
 scores=[]
 for q in choices:
  ix=[]
  for rr in q['plaintext']:
   for a,b,c,d in zip(rr,rr[1:],rr[2:],rr[3:]):ix.append(((a*27+b)*27+c)*27+d)
  scores.append(max(float(t[ix].sum())/max(1,len(ix))for t in tables.values()))
 i=max(range(len(scores)),key=lambda i:scores[i]);return choices[i],dict(selected=labels[i],scores=scores)
def grade(o,cfg,ct,answerrow):
 if o['status']!='SAT':return dict(correct=None,success=False)
 q,selection=select(o,cfg,ct);a=sealed(answerrow);verify(a,cfg,ct);verify(q,cfg,ct);n=sum(x==y for rr,ss in zip(q['plaintext'],a['plaintext'])for x,y in zip(rr,ss));return dict(correct=n,total=1027,success=n>=1007,equivalence_certified=True,all_nine_reencrypted=True,selection=selection)
def main():
 clock('stage3_pilot');assert read(R/'CONTROLS1210.json')['status']=='PASS';start=dt.datetime.now(dt.timezone.utc);end=start+dt.timedelta(minutes=45);cfg=config();gate=read(ROOT/'results/rgate_1199_20261108/GATE_INPUT_SEAL1199.json');jobs=[]
 for i in [0,2]:jobs.append(dict(tag=f'pilot_1199_gate{i}',kind='plant',language=gate['packets'][i]['language'],packet=gate['packets'][i]['packet'],answer=gate['packets'][i]['answer'],old_status='SAT'))
 for i in range(4):jobs.append(dict(tag=f'pilot_1199_null{i}',kind='null',packet=read(ROOT/f'results/rgate_1199_20261108/SEAL_eye_null{i}.json')['input'],old_status='UNSAT'))
 dump('PILOT_FREEZE1210',dict(utc=utc(),engine=pin(ENGINE),source=pin(ROOT/'scripts/m1r1210_x.cpp'),config=cfg,cap_each=1800,stage_end=end.isoformat(),jobs=jobs,order='EN,FI,parent0,parent1,parent2,parent3',power_rule='At least one >=1007/1027 with paired legal reencryption; every completed null agrees1199. Caps SPEED_GAP. Only calls completed in both engines compared.',Eye_bytes_opened=0))
 rows=[]
 for job in jobs:
  if (end-dt.datetime.now(dt.timezone.utc)).total_seconds()<1805:
   rows.append(job|dict(status='NOT_RUN_TIME',reason='Full1800s call cannot fit the45-minute Stage3 cap'));continue
  packet=sealed(job['packet']);ct=packet.get('ct',packet.get('ciphertext'));assert ct is not None
  o=call(cfg,ct,1800,job['tag']);row=job|dict(status=o['status'],seconds=o['seconds'],outer_entered=o.get('outer_entered'),filtered=o.get('filtered'),nodes=o.get('nodes'),propagations=o.get('propagations'),output=o['output_pin'])
  row['comparison']='SPEED_GAP'if o['status']=='CAPPED'else'AGREES'if o['status']==job['old_status']else'DISAGREES'
  if job['kind']=='plant':row.update(grade(o,cfg,ct,job['answer']))
  else:row.update(readable=False,completed=o['status']in('SAT','UNSAT'))
  rows.append(row);dump('PILOT1210',dict(status='RUNNING',rows=rows,Eye_bytes_opened=0));print(job['tag'],o['status'],o['seconds'],flush=True)
 complete=[r for r in rows if r['status']in('SAT','UNSAT')];powered=any(r.get('success')for r in rows)and all(r['comparison']=='AGREES'for r in complete if r['kind']=='null')
 dump('PILOT1210',dict(utc=utc(),status='POWERED'if powered else'UNPOWERED',rows=rows,completed_calls=len(complete),Eye_reproof_admitted=bool(complete),Eye_bytes_opened=0,old_completed_only_comparison=True));clock('stage3_complete');checkpoint('stage3 frozen replay power pilot')
if __name__=='__main__':main()
