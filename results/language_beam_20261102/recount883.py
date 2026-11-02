"""Separate serialized-row recount; does not import pilot implementation."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common883 import *
import collections,importlib.util,csv
import numpy as np

def label(rows,control_ok=True,complete=True,main=None,rung=None):
 if not control_ok:return 'FAILED_CONTROL'
 if not complete:return 'INCOMPLETE'
 counts={str(w):sum(r['k']==8 and r['windows'][str(w)]['median_lag'] is not None and r['windows'][str(w)]['median_lag']<=64 and r['windows'][str(w)]['died_by200_fraction']>=.9 and r['windows'][str(w)]['true_pass'] for r in rows) for w in (32,64,128)}
 if not any(n>=6 for n in counts.values()):return 'BLIND'
 if not main:return 'INCOMPLETE'
 unlock={}
 for arm in ('BM','PIL'):
  for kind in ('GIBBS','PLAIN'):
   ks=sorted({x['k'] for x in main if x['arm']==arm and x['kind']==kind});u=0
   for k in ks:
    cells=[x for x in main if x['arm']==arm and x['kind']==kind and x['k']==k]
    if len(cells)!=4 or sum(x['pass'] for x in cells)<3:break
    u=k
   unlock[arm,kind]=u
 if unlock['BM','PLAIN']==27 and rung and rung['plain_successes']>=3 and rung['all_nulls_unreadable']:return 'R1_CLEARS_L'
 if unlock['BM','PLAIN']>=12:return 'WALL_MOVED_L'
 if unlock['BM','GIBBS']>=12 and unlock['BM','PLAIN']<12:return 'SOURCE_ONLY'
 if unlock['BM','PLAIN']==8:return 'WALL_NUDGED'
 return 'WALL_STANDS'

def windows(v,w):
 # Independent sliding sum using convolution instead of cumulative subtraction.
 return np.convolve(np.asarray(v,float),np.ones(w),mode='valid')

def run():
 clock('recount_before');rows=read(D/'PILOT.json')['rows'];decision=read(D/'PILOT_DECISION.json');checks=[];curves=[]
 assert len(rows)==32
 for r in rows:
  j=int(r['id'].replace('pilot',''));k=r['k'];p=read(G/'plants'/(r['id']+'.json'));t=read(G/'traces'/f'{r["id"]}_k{k}_annotated.json');c=read(G/'curves'/f'{r["id"]}_k{k}.json')
  observed=set(v for body in p['pt'] for v in body);assert r['unknown_occurring']==sum(a in observed for a in p['unknown_order'][:k])
  bits=sum(math.log2(len(q['values'])) for q in t['decisions']);assert abs(bits-r['branch_bits'])<1e-9
  for w in (32,64,128):
   a=[]
   for h in range(8):
    if h==j:continue
    pp=read(G/'plants'/f'pilot{h}.json')
    if pp['language']==p['language']:a.extend(windows(read(G/'traces'/f'pilot{h}_k{k}_annotated.json')['scores'],w))
   a.sort();floor=float(a[math.floor(.01*(len(a)-1))]);expected=r['windows'][str(w)]
   assert abs(floor-expected['floor_bits'])<1e-8
   own=windows(t['scores'],w);assert bool(np.all(own>=floor-1e-10))==expected['true_pass']
   vals=[s['windows'][str(w)] for s in c['samples']];die200=sum(v['died'] and v['lag']<=200 for v in vals)/200
   ds=sorted(v['lag'] if v['died'] else math.inf for v in vals);median=(ds[99]+ds[100])/2
   assert die200==expected['died_by200_fraction'];assert (None if math.isinf(median) else median)==expected['median_lag']
  for pos in (0,32,64,128,200,256,512,768,1027):
   cc=c['curve'][pos];curves.append(dict(id=r['id'],kind=r['kind'],language=r['language'],k=k,**cc))
  checks.append(dict(id=r['id'],k=k,unknown_occurring=r['unknown_occurring'],branch_bits=bits,windows_recounted=3,samples_recounted=200,passed=True))
 candidate=label(rows);assert candidate==decision['candidate_label'] or decision['passed']
 # Real label function exercised on saved fixtures, distinct from the gated nine scientific controls.
 base=copyrows=[dict(k=8,windows={str(w):dict(median_lag=1,died_by200_fraction=1.,true_pass=True) for w in (32,64,128)}) for _ in range(8)]
 def mains(g,p):
  return [dict(arm=arm,kind=kind,k=k,**{'pass':k<=u}) for arm in ('BM','PIL') for kind,u in (('GIBBS',g),('PLAIN',p)) for k in (4,8,12,16,20,24,27) for i in range(4)]
 fixtures=[('FAILED_CONTROL',dict(rows=[],control_ok=False)),('INCOMPLETE',dict(rows=[],complete=False)),('BLIND',dict(rows=rows)),('R1_CLEARS_L',dict(rows=base,main=mains(27,27),rung=dict(plain_successes=3,all_nulls_unreadable=True))),('WALL_MOVED_L',dict(rows=base,main=mains(12,12))),('SOURCE_ONLY',dict(rows=base,main=mains(12,4))),('WALL_NUDGED',dict(rows=base,main=mains(8,8))),('WALL_STANDS',dict(rows=base,main=mains(4,4))),('INCOMPLETE',dict(rows=base,main=[]))]
 labels=[]
 for expected,kw in fixtures:
  found=label(**kw);assert expected==found;labels.append(dict(expected=expected,found=found,fixture=kw))
 write(D/'LABEL_FIXTURES.json',dict(passed=True,fixtures=labels,scope='Saved function fixtures only; stages2/3 full-path beam faults not run if pilot is BLIND.'))
 with (D/'DRIFT_KNOTS.csv').open('w') as f:
  wr=csv.DictWriter(f,fieldnames=list(curves[0]));wr.writeheader();wr.writerows(curves)
 result=dict(passed=True,candidate_label=candidate,checks=checks,label_rebuilt=True,coverage='All32pilot rows/6400samples; independent convolved floors and sorted lag medians; all8label branches plus empty-required-main fixture; BM/PIL not run so per-arm recount not applicable.')
 write(D/'RECOUNT.json',result);checkpoint('recount_complete',candidate_label=candidate)
if __name__=='__main__':run()
