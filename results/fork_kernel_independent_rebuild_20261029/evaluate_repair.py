#!/usr/bin/env python3
"""Frozen step276 fit/seal/evaluate, with separate phases."""
import sys,json,hashlib,itertools,statistics,time
from pathlib import Path
import numpy as np
from cohorts import load,packets,FILES,physical
from rebuild import START,BOUNDS,clocks,features,fit,objective
from pipeline import writer,reader,evaluate,finalize,digest
from oracle import sums,history
R=Path(__file__).resolve().parent;G=R/'generated';G.mkdir(exist_ok=True)
def groups():
 a=load();out=[]
 for q in a:out.append({'id':f"{q['study']}:{q['trial']}",'split':q['split'],'pt':q['pt'],'ct':q['S'],'q':q,'cell':q['study']+':'+q['language']})
 for q in packets(FILES[2]['path']):
  if q['arm']!='candidate':continue
  out.append({'id':f"252:{q['cell']['id']}:{q['trial']}",'split':'external','pt':q['pt'],'ct':q['S'],'q':q,'cell':str(q['cell']['id'])})
 assert len(out)==736 and len(set(q['id'] for q in out))==736
 return out
def dump(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def train(gs):
 xs=[];ys=[]
 for q in gs:
  if q['split']!='train':continue
  for i,j in itertools.combinations(range(9),2):
   h=clocks(q['pt'][i],q['pt'][j]);xs.extend(h);ys.extend(int(q['ct'][i][r[-1]]==q['ct'][j][r[-1]]) for r in h)
 x=features(xs);y=np.array(ys,dtype=float);result=fit(x,y);v={'coefficients':result.x.tolist(),'objective':float(result.fun),'success':bool(result.success),'status':int(result.status),'message':str(result.message),'iterations':int(result.nit),'evaluations':int(result.nfev),'opportunities':len(y),'gradient':result.jac.tolist()}
 dump(G/'fit.json',v);return v
def seal():
 gs=groups();f=train(gs);b=np.array(f['coefficients']);s=writer(G/'predictions.jsonl',gs,b);dump(G/'seal.json',{'sha256':hashlib.sha256((G/'predictions.jsonl').read_bytes()).hexdigest(),'canonical_seal':s,'fit_sha256':hashlib.sha256((G/'fit.json').read_bytes()).hexdigest(),'prediction_rows':len(gs)})
def validate():
 gs=groups();f=json.load(open(G/'fit.json'));b=np.array(f['coefficients']);seal=json.load(open(G/'seal.json'));assert hashlib.sha256((G/'predictions.jsonl').read_bytes()).hexdigest()==seal['sha256'];expected={q['id']:{'pt':q['pt'],'split':q['split'],'beta':b} for q in gs};rows=reader(G/'predictions.jsonl',expected,seal['canonical_seal']);d={q['id']:q for q in gs};maxerr=0;chars=0
 for r in rows:
  q=d[r['id']];chars+=physical(q['q']);assert all(clocks(a,c)==history(a,c) for a,c in itertools.combinations(q['pt'],2));s,e,n=sums(q['pt'],b);assert n==r['prediction']['opportunities'];maxerr=max(maxerr,abs(s-r['prediction']['S2']),abs(e-r['prediction']['early_mass']))
 assert maxerr<1e-10
 evals=evaluate(rows,gs);external=[r for r in evals if d[r['id']]['split']=='external'];cells={str(i):[r['id'] for r in external if r['cell']==str(i)] for i in sorted({int(r['cell']) for r in external})};assert len(cells)==28 and all(len(v)==16 for v in cells.values());tab=finalize(external,cells)
 held=[r for r in evals if d[r['id']]['split']=='heldout'];tables={}
 for name,part in [('pooled',held)]+[(k,[r for r in held if d[r['id']]['q']['study']==k]) for k in ('229','234')]+[(k,[r for r in held if d[r['id']]['q']['language']==k]) for k in ('en','fi')]:
  tables[name]={'n':len(part),'observed_median_s2':statistics.median(r['S2'] for r in part),'predicted_median_s2':statistics.median(r['pred']['S2'] for r in part),'observed_median_e8':statistics.median(r['E8'] for r in part if r['E8'] is not None),'predicted_median_e8':statistics.median(r['pred']['E8'] for r in part if r['pred']['E8'] is not None),'s2_mae':statistics.mean(abs(r['S2']-r['pred']['S2']) for r in part),'e8_mae':statistics.mean(abs(r['E8']-r['pred']['E8']) for r in part if r['E8'] is not None),'missing_e8':sum(r['E8'] is None or r['pred']['E8'] is None for r in part)}
 n1=sum(x.get('s2_pass',False) for x in tab.values());n2=sum(x.get('e8_pass',False) for x in tab.values());n3=sum(x.get('both',False) for x in tab.values());out={'external_cells':tab,'s2_pass':n1,'e8_pass':n2,'both_pass':n3,'verdict':'PASS' if n3>=22 else 'KERNEL FAIL','heldout':tables,'physical_packets':len(gs),'characters':chars,'oracle_max_abs':maxerr,'opportunities':sum(r['prediction']['opportunities'] for r in rows)}
 dump(G/'evaluation.json',out);dump(G/'outcomes.json',evals);print(json.dumps({'physical_packets':len(gs),'characters':chars,'oracle_max_abs':maxerr,'s2_pass':n1,'e8_pass':n2,'both_pass':n3,'verdict':out['verdict']}))
if __name__=='__main__':
 if sys.argv[1]=='seal':seal()
 elif sys.argv[1]=='evaluate':validate()
 else:raise ValueError('expected seal or evaluate')
