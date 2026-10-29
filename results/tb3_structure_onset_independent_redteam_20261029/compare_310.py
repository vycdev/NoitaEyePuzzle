"""Post-seal historical comparator; exposes unmapped fields explicitly."""
import json,math,sys
from pathlib import Path
from fractions import Fraction
from production_310 import FIELDS,analysis

def close(a,b):
 if a is None or b is None:return a==b
 if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(close(x,y) for x,y in zip(a,b))
 if isinstance(a,(int,float)) and isinstance(b,(int,float)):return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-9)
 return a==b

def compare(rows,aggregate,census,scores,result):
 mismatches=[];unmatched=[];old={r['trial']:r for r in census}; score={r['trial']:r for r in scores if r['id']=='TB3'}
 if len(old)!=len(rows) or len(score)!=len(rows):mismatches.append(['identity count',len(rows),len(old),len(score)])
 for r in rows:
  trial=r['trial'];h=old[trial];z=score[trial];g=r['graph'];aux=r['auxiliary']
  adapted={k:r[k] for k in ('C6','E8_only','S2','b','book','early','key_trial','language','onset','source_trial','trial')};adapted.update(closure_status=g['closure_status'],triangle_failures=g['triangle_failures'],hits=r['hits'])
  for k in set(h)|set(adapted):
   if k not in h or k not in adapted:unmatched.append(['census',k]);continue
   if k=='closure_status' and (g['closure_status']=='UNKNOWN' or (g['closures']>=69 and h['hits']['closures'] and h[k] in ('EXACT','AT_LEAST'))):continue
   a,b=adapted[k],h[k]
   if k in ('b','C6'):a,b=Fraction(a),Fraction(b)
   if a!=b:mismatches.append(['census',trial,k,str(a),str(b)])
  vals={**aux,**{k:r[k] for k in ('S2','b','C6','onset','language','trial')},**{k:g[k] for k in ('passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures')},'hits':r['hits'],'joint':all(r['hits'].values()),'id':'TB3','book':{'id':r['book'],'language':r['language'],'start':r['book_start']},'b_fraction':[Fraction(r['b']).numerator,Fraction(r['b']).denominator],'C6_fraction':[Fraction(r['C6']).numerator,Fraction(r['C6']).denominator]}
  vals['flat_fraction']=[Fraction(aux['flatness']).numerator,Fraction(aux['flatness']).denominator]
  vals['corner']=Fraction(r['b'])>=Fraction(110904,1000) and r['S2']<=66
  vals['triple']=vals['corner'] and Fraction(r['C6'])>=Fraction(325091324,10000000)
  for k,v in z.items():
   if k not in vals:
    unmatched.append(['score',k]);continue
   a=vals[k]
   if k=='book':
    for prop in ('id','language','start'):
     if a[prop]!=v[prop]:mismatches.append(['score',trial,'book.'+prop,a[prop],v[prop]])
    continue
   if k in ('flatness','b','C6','bc','T_b','T_bc'):a=float(Fraction(a))
   if k in ('closures','closure_status') and g['closure_status']=='UNKNOWN':continue
   if k=='closure_status' and g['closures']>=69 and z['closures']>=69 and v in ('EXACT','AT_LEAST'):continue
   if k=='closures' and g['closure_status']=='AT_LEAST' and v>=69:continue
   if not close(a,v):mismatches.append(['score',trial,k,a,v])
 for category in ('tables','scalar_distributions','all_hit_intersection','unknown_and_veto'):
  if aggregate[category]!=result[category]:mismatches.append(['aggregate',category,aggregate[category],result[category]])
 for lang in ('en','fi','pooled'):
  for key in ('n','onset','E8_only'):
   a=aggregate['E8_sensitivity'][lang][key];b=result['E8_sensitivity'][lang][key]
   if a!=b:mismatches.append(['sensitivity',lang,key,a,b])
 for field in FIELDS:
  a=aggregate['tests'][field];b=result['tests'][field]
  for k,oldkey in (('p','p_reduced'),('holm','holm_adjusted')):
   oldfrac=Fraction(b[oldkey]['numerator'],b[oldkey]['denominator'])
   if Fraction(a[k])!=oldfrac:mismatches.append(['test',field,k,a[k],str(oldfrac)])
  if a['reject']!=b['reject_at_0.01']:mismatches.append(['decision',field])
 return {'mismatches':mismatches,'unmatched_fields':sorted(set(tuple(x) for x in unmatched)),'unknown_closures':sum(r['graph']['closure_status']=='UNKNOWN' for r in rows)}

if __name__=='__main__':
 out=Path(sys.argv[1]);rows=[json.loads(x) for x in (out/'rows.jsonl').read_text().splitlines()];a=json.loads((out/'aggregate.json').read_text());historical=Path('results/tb3_structure_onset_association_20261029');c=[json.loads(x) for x in (historical/'generated/census.jsonl').read_text().splitlines()];scores=[json.loads(x) for x in Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029/generated/main_v2_scores.jsonl').read_text().splitlines()];result=json.loads((historical/'RESULT_257.json').read_text())['result'];print(json.dumps(compare(rows,a,c,scores,result),indent=2))
