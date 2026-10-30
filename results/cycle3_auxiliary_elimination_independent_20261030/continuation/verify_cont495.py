"""Supplemental serialized verifier; the original frozen source remains unchanged."""
import json,sys,math,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from routes495 import *
from model495 import Encoding

def validate_case(folder,seal,n,supplied=False):
 folder=Path(folder);packet=folder/'packet.json';answer=folder/'answer.json'
 assert sha(packet)==seal['packet'] and sha(answer)==seal['answer']
 p=json.loads(packet.read_text()); assert p['n']==n
 key=unpack(json.loads(answer.read_text())) if supplied else None
 rows=[]
 for arm in ('baseline','variant'):
  x=json.loads((folder/(arm+'.json')).read_text()); assert x['arm']==arm and x['packet_sha']==seal['packet']
  assert x['status'] in ('SAT','UNKNOWN','UNSAT_UNCERTIFIED') and x['cap']==180 and 0<=x['total']<=182
  if x['status']!='UNKNOWN':
   enc=Encoding(p,arm=='variant',key); tmp=folder/('check_'+arm+'.cnf');writecnf(enc,tmp)
   assert sha(tmp)==x['cnf_sha'] and (enc.top,len(enc.cnf),enc.rows,enc.observations)==(x['variables'],x['clauses'],x['rows'],x['observations'])
   for field in ('build','write','load','search','extract','audit'):assert 0<=x[field]<=x['total']
   if x['status']=='SAT': assert x['valid'] is True and audit(p,unpack(x['key'])) and (not supplied or unpack(x['key'])==key)
   else:assert x['key'] is None
  else:assert x.get('key') is None
  rows.append(x)
 b,v=rows
 if b['status']!='UNKNOWN' and v['status']!='UNKNOWN':
  assert b['rows']==v['rows'] and b['observations']==v['observations']
  assert b['variables']-v['variables']==(n-1)*b['rows']
  assert b['clauses']-v['clauses']==(3*n-3)*b['rows']-(n-1)*b['observations']
 return rows

def reduce(rows):
 assert rows and all(set(r)=={'seed','baseline','variant'} for r in rows)
 capped=lambda x:x['total'] if x['status']=='SAT' else x['cap']
 pairs=[(r['baseline'],r['variant']) for r in rows]
 for b,v in pairs:
  assert b['arm']=='baseline' and v['arm']=='variant' and b['packet_sha']==v['packet_sha']
  for x in (b,v):assert x['status'] in ('SAT','UNKNOWN','UNSAT_UNCERTIFIED') and 0<=x['total']<=182 and x['cap']==180 and (x['status']!='SAT' or x['valid'] is True)
 solved=[(b,v) for b,v in pairs if b['status']==v['status']=='SAT']
 out={'cases':len(rows),'baseline_sat':sum(b['status']=='SAT' for b,v in pairs),'variant_sat':sum(v['status']=='SAT' for b,v in pairs),'baseline_unknown':sum(b['status']=='UNKNOWN' for b,v in pairs),'variant_unknown':sum(v['status']=='UNKNOWN' for b,v in pairs),'capped_ratio':sum(capped(b) for b,v in pairs)/sum(capped(v) for b,v in pairs),'solved_pair_denominator':len(solved),'solved_pair_geomean':math.exp(sum(math.log(b['total']/v['total']) for b,v in solved)/len(solved)) if solved else None}
 return out

def text_report(v):
 return ('Cases {cases}; SAT baseline {baseline_sat}, variant {variant_sat}; UNKNOWN baseline {baseline_unknown}, variant {variant_unknown}; capped B/V {capped_ratio:.6f}; solved pair geometric B/V {solved_pair_geomean:.6f} over {solved_pair_denominator} pairs.').format(**v)
