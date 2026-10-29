#!/usr/bin/env python3
import json,hashlib
from model235 import HERE
from routes275 import audit

def aggregate(rows,ids):
 expected={(i,b) for i in ids for b in ('cp','sat')};seen=set();out=[]
 for row in rows:
  key=(row['case'],row['backend'])
  if key not in expected or key in seen:raise ValueError('unexpected or duplicate case')
  seen.add(key);v=audit(*key,row['receipt']);out.append({'case':key[0],'backend':key[1],'validation':v,'raw_status':row['receipt'].get('raw',{}).get('status',row['receipt']['status']),'solver_seconds':row['receipt'].get('raw',{}).get('solver_seconds'),'wall_seconds':row['receipt'].get('wall_seconds'),'meta':row['receipt'].get('meta')})
 if seen!=expected:raise ValueError('missing case')
 for i in ids:
  states=[x['validation']['status'] for x in out if x['case']==i]
  if 'WITNESS' in states and any(x in states for x in ('CERTIFIED_ZERO','UNSAT_UNVERIFIED')):
   for row in out:
    if row['case']==i:row['discrepancy']=True
 return out

def render(rows):
 if not isinstance(rows,list) or any('validation' not in x for x in rows):raise ValueError('invalid aggregate')
 return '\n'.join(f"{x['case']} {x['backend']}: {x['validation']['status']}" for x in rows)+'\n'
