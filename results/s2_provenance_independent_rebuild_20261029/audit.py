#!/usr/bin/env python3
"""Separate reader, strict record audit, historical comparison and finalizer."""
import json,sys,csv,math,statistics,hashlib
from pathlib import Path
from fractions import Fraction
from collections import Counter,defaultdict
from controls import validate
from rebuild import GEN,OUT,clock,pin
OLD=Path('/Users/vycdev/code/NoitaEyePuzzle/results/s2_provenance_attribution_20261029')

def read(path):
 with path.open() as f:
  z=[json.loads(x) for x in f]
 keys=[(x['id'],x['trial'],x['control']) for x in z];assert len(keys)==len(set(keys))
 for x in z:validate(x)
 return z

def aggregate(rows):
 cells=defaultdict(list)
 for x in rows:cells[(x['id'],x['control'],x['language'])].append(x)
 results={}
 for k,items in cells.items():
  values=[x['S2'] for x in items];n=len(values);s=sorted(values)
  d={'n':n,'total':sum(values),'mean':sum(values)/n,'median':statistics.median(values),'central95':[s[math.ceil(.025*n)-1],s[math.ceil(.975*n)-1]],'counts':{},'early':{},'last':{}}
  for typ in ('counts','early','last'):
   for relation in ('R2','R3','different_reader'):
    for c in 'AMOB':
     tag=relation+'|'+c;v=[x[typ].get(tag,0) for x in items];sv=sorted(v)
     d[typ][tag]={'total':sum(v),'mean':sum(v)/n,'median':statistics.median(v),'central95':[sv[math.ceil(.025*n)-1],sv[math.ceil(.975*n)-1]]}
  results['|'.join(map(str,k))]=d
 return results

def claims(rows):
 cells=defaultdict(list)
 for x in rows:
  if not x['control']:cells[x['id']].append(x)
 out={}
 for level in ('S0','S1'):
  a=cells['TB3-'+level]
  for m in ('DP2','GX'):
   b=cells[m+'-'+level]; assert len(a)==len(b)==32
   assert {(x['trial'],x['language']) for x in a}=={(x['trial'],x['language']) for x in b}
   gap=sum(x['S2'] for x in a)-sum(x['S2'] for x in b)
   pieces={tag:sum(x['counts'].get(tag,0) for x in a)-sum(x['counts'].get(tag,0) for x in b) for tag in (r+'|'+c for r in ('R2','R3','different_reader') for c in 'AMOB')}
   assert sum(pieces.values())==gap
   out[m+'-'+level]={'sum_gap':gap,'mean_gap':gap/32,'component_sum_gaps':pieces,'shares':{k:(str(Fraction(v,gap)) if gap>0 else None) for k,v in pieces.items()},'semantics':'nonpositive gap: fraction undefined' if gap<=0 else 'signed component / positive gap'}
 return out

def compare(new,old):
 x={(z['id'],z['trial'],z['control']):z for z in new};y={(z['id'],z['trial'],z['control']):z for z in old};assert x.keys()==y.keys(); issues=[]
 cmap={'A':'copied_aligned','M':'copied_misaligned','O':'one_copied','B':'background'};rmap={'R2':'R2','R3':'R3','different_reader':'chance'}
 def norm(d):return {rmap[k.split('|')[0]]+'|'+cmap[k.split('|')[1]]:v for k,v in d.items() if v}
 for key,z in x.items():
  h=y[key]
  for field in ('S2','language','mechanism','source_level'):
   if z[field]!=h[field]:issues.append([key,field])
  for newf,oldf in [('counts','counts'),('early','early'),('last','last_eighth')]:
   if norm(z[newf])!={k:v for k,v in h[oldf].items() if v}:issues.append([key,newf])
  if len(z['opportunities'])!=len(h['eligible']):issues.append([key,'opportunity_count']);continue
  for row,oldrow in zip(z['opportunities'],h['eligible']):
   i,j,t,lag,cl,rel,ri,rj,ctx,bi,bj,oi,oj=row[:13]
   expected=(i,j,t,lag,cmap[cl],rmap.get(rel),ri==rj,ctx,bi,bj,oi,oj)
   actual=tuple(oldrow[k] for k in ('i','j','t','lag','copy','relation','same_read','same_context','be_i','be_j','be_overwrote_copy_i','be_overwrote_copy_j'))
   if expected!=actual or row[13]!=oldrow['fixed'] or row[14]!=oldrow['same_letter']:issues.append([key,'opportunity',i,j,t]);break
 return issues

def seal():
 clock('seal start');rows=read(GEN/'full.jsonl');assert len(rows)==384
 result={'records':pin(GEN/'full.jsonl'),'rows':len(rows),'aggregates':aggregate(rows),'claims':claims(rows)}
 (OUT/'SEALED.json').write_text(json.dumps(result,indent=2)+'\n');clock('seal checkpoint')

def finalize():
 clock('historical comparison start');sealed=json.loads((OUT/'SEALED.json').read_text());assert pin(GEN/'full.jsonl')==sealed['records'];rows=read(GEN/'full.jsonl')
 assert aggregate(rows)==sealed['aggregates'] and claims(rows)==sealed['claims']
 repeat=read(GEN/'repeat.jsonl');assert repeat==rows
 # Resolve precisely the manifested generated attribution target.
 manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text())['files'];p=OLD/'generated/attributions.jsonl';entry=next(z for z in manifest if z['path']=='results/s2_provenance_attribution_20261029/generated/attributions.jsonl'); got=pin(p);assert got['sha256']==entry['sha256'] and got['size']==entry['bytes']
 with p.open() as f:historical=[json.loads(l) for l in f]
 issues=compare(rows,historical)
 result={'historical_attribution_pin':got,'historical_packet_count':len(historical),'differences':issues,'rebuild_identical':True,'aggregate_rebuilt':True}
 (OUT/'COMPARISON.json').write_text(json.dumps(result,indent=2)+'\n');clock('historical comparison checkpoint');print(json.dumps(result),flush=True)
if __name__=='__main__':{'seal':seal,'finalize':finalize}[sys.argv[1]]()
