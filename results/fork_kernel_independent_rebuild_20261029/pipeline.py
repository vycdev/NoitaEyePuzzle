#!/usr/bin/env python3
"""Owned forecast, integrity reader, outcome evaluator, and cell finalizer."""
import hashlib,json,math,statistics
from pathlib import Path
from itertools import combinations
from rebuild import clocks,features,prob

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def predict(pt,b):
 if not isinstance(pt,list) or len(pt)!=9 or not all(isinstance(x,list) for x in pt):raise ValueError('plaintext-only input required')
 total=early=0.;n=0
 for a,c in combinations(pt,2):
  r=clocks(a,c); p=prob(features(r),b);total+=float(sum(p));early+=float(sum(p[:8]));n+=len(p)
 return {'S2':total,'early_mass':early,'E8':early/total if total else None,'opportunities':n}
def writer(path, groups, b):
 rows=[]
 for g in groups:
  rows.append({'id':g['id'],'split':g['split'],'pt_hash':digest(g['pt']),'prediction':predict(g['pt'],b)})
 if len({r['id'] for r in rows})!=len(rows):raise ValueError('duplicate id')
 Path(path).write_text(''.join(json.dumps(r,sort_keys=True,allow_nan=False)+'\n' for r in rows))
 return digest(rows)
def reader(path,expected,seal):
 rows=[json.loads(l) for l in Path(path).read_text().splitlines()]; ids=[r['id'] for r in rows]
 if len(ids)!=len(set(ids)) or set(ids)!=set(expected) or digest(rows)!=seal:raise ValueError('row set or seal mismatch')
 for r in rows:
  e=expected[r['id']]
  if r['split']!=e['split'] or r['pt_hash']!=digest(e['pt']) or r['prediction']!=predict(e['pt'],e['beta']):raise ValueError('identity or scientific mismatch')
 return rows
def evaluate(rows,groups):
 byid={g['id']:g for g in groups};out=[]
 for r in rows:
  g=byid[r['id']];count=early=0
  for a,b in combinations(range(9),2):
   h=clocks(g['pt'][a],g['pt'][b]);ct1=g['ct'][a];ct2=g['ct'][b]
   for l,agree,j,jc,gap,t in h:
    y=ct1[t]==ct2[t];count+=y;early+=y and l<=8
  out.append({'id':r['id'],'cell':g['cell'],'pred':r['prediction'],'S2':count,'E8':early/count if count else None})
 return out
def finalize(rows, expected_cells):
 out={}
 for cell,ids in expected_cells.items():
  selected=[r for r in rows if r['id'] in ids]
  if len(selected)!=len(ids) or {r['id'] for r in selected}!=set(ids):raise ValueError('missing or duplicate outcome')
  if any(r['E8'] is None or r['pred']['E8'] is None for r in selected):out[cell]={'status':'missing_or_zero_total'};continue
  ps=statistics.median(r['pred']['S2'] for r in selected);s=statistics.median(r['S2'] for r in selected);pe=statistics.median(r['pred']['E8'] for r in selected);e=statistics.median(r['E8'] for r in selected)
  s_ok=abs(ps-s)<=.2*s if s else ps==0;e_ok=abs(pe-e)<=.05
  out[cell]={'pred_s2':ps,'s2':s,'pred_e8':pe,'e8':e,'s2_pass':s_ok,'e8_pass':e_ok,'both':s_ok and e_ok}
 return out
