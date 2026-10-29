"""Post-seal comparator correction: full scores vs full; dropped vs dropped."""
import json,collections,math,hashlib,datetime
from fractions import Fraction
from workflow import B,O,G,STAGES,sha,verify_freeze,write,stamp
from pipeline import load,unclean,clean
from counters import summary

def from_pairs(pairs):
 c=[0]*64;o=[0]*64;h=collections.Counter()
 for p in pairs:
  for i,v in enumerate(p['bits']):
   if v is not None:o[i]+=1;c[i]+=v
  for lo,hi in p['runs']:h[str(hi-lo+1)]+=1
 return {'counts':c,'opportunities':o,'runs':dict(h)}
def near(x,y):
 if x is None or y is None:return x is None and y is None
 if x=='inf' or y=='inf':return x==y
 if isinstance(x,(float,int,Fraction)) and isinstance(y,(float,int,Fraction)):return math.isclose(float(x),float(y),rel_tol=0,abs_tol=1e-12)
 return x==y

def compare_one(score,q):
 d=summary(q);fields={'S2':d['S2'],'E8':d['E8'],'F_early':d['F_early'],'F_late':d['F_late'],'log_rate_slope':d['slope'],'R_early_over_R_flat':d['R_early_over_R_flat'],'RF':d['RF'],'Lmax':d['Lmax'],'N4':d['N4'],'N8':d['N8'],'bins':d['bins'],'bin_opportunities':d['bin_opportunities'],'lag_counts':q['counts'],'lag_opportunities':q['opportunities']}
 counts=collections.Counter();missing=[];bad=[]
 for k,value in fields.items():
  if k not in score:missing.append(k);continue
  old=score[k];counts[k]+=1
  if isinstance(value,list):
   if old!=value:bad.append({'field':k,'old':old,'new':clean(value)})
  elif not near(old,value):bad.append({'field':k,'old':old,'new':clean(value)})
 if 'E8_fraction' in score:
  counts['E8_fraction']+=1; old=score['E8_fraction']; target=d['E8']; val=Fraction(*old) if isinstance(old,list) and len(old)==2 and old[1] else None
  if val!=target:bad.append({'field':'E8_fraction','old':old,'new':clean(target)})
 else:missing.append('E8_fraction')
 return counts,missing,bad

def main():
 stamp('postseal_comparator_start');verify_freeze();assert sha(G/'records.jsonl')==json.loads((O/'CLOSED_SEAL.json').read_text())['records']
 rs=load(G/'records.jsonl');by={(r['identity']['stage'],r['identity']['trial'],r['identity']['arm']):r for r in rs};counts=collections.Counter();missing=collections.Counter();bad=[];found=set()
 for stage in STAGES:
  for line in (B/'generated'/f'{stage}_scores.jsonl').open():
   score=json.loads(line);ident=(stage,score['trial'],score['id']);assert ident in by and ident not in found;found.add(ident);r=by[ident]
   for name,sc,pairs in [('full',score,r['sufficient']['pairs']),('dropped',score.get('dropped',{}),[p for p in r['sufficient']['pairs'] if (p['i'],p['j'])!=(0,1)])]:
    n,m,b=compare_one(sc,from_pairs(pairs))
    for k,v in n.items():counts[(stage,name,k)]+=v
    for k in m:missing[(stage,name,k)]+=1
    for x in b:bad.append({'identity':ident,'reading':name,**x})
 absent=collections.Counter((r['identity']['stage'],r['identity']['arm']) for r in rs if (r['identity']['stage'],r['identity']['trial'],r['identity']['arm']) not in found)
 result={'status':'PASS' if not bad else 'MISMATCH','code_sha256':sha(O/'postseal_compare.py'),'created_after_closure':True,'matched_score_rows':len(found),'unscored_originals':[{'stage':s,'arm':a,'n':n} for (s,a),n in sorted(absent.items())],'checks':[{'stage':s,'reading':r,'field':k,'n':n} for (s,r,k),n in sorted(counts.items())],'missing':[{'stage':s,'reading':r,'field':k,'n':n} for (s,r,k),n in sorted(missing.items())],'mismatches':bad,'absolute_tolerance':1e-12,'initial_comparator_error':'Its leaf-name search compared dropped to full and skipped fraction fields; raw receipt retained.'}
 write(O/'POSTSEAL_COMPARISON.json',result);stamp('postseal_comparator_complete',mismatches=len(bad),rows=len(found))
if __name__=='__main__':main()
