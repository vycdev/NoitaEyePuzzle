"""Reconstruct closed stream from pair bits and independently aggregate tables."""
import collections, fractions, json, math, pathlib, statistics, sys
from scipy.stats import beta
from pipeline import load,unclean,clean
from workflow import G,O,sha,verify_freeze,write,stamp
F=fractions.Fraction

def reconstruct(r):
 c=[0]*64;o=[0]*64;h=collections.Counter()
 for pair in r['sufficient']['pairs']:
  assert len(pair['bits'])==64
  lengths=[];current=0
  for i,b in enumerate(pair['bits']+[None]):
   if i<64 and b is not None:
    assert b in (0,1);o[i]+=1;c[i]+=b
   if b==1:current+=1
   elif current:lengths.append(current);h[current]+=1;current=0
  assert lengths==[b-a+1 for a,b in pair['runs']]
 assert c==r['sufficient']['counts'] and o==r['sufficient']['opportunities']
 assert {str(k):v for k,v in h.items()}==r['sufficient']['runs']
 return c,o,h

def rebuild(records):
 groups=collections.defaultdict(list)
 for row in records:
  meta=row['identity'];c,o,h=reconstruct(row)
  for lang in (meta['language'],'pooled'):groups[(meta['stage'],meta['arm'],lang)].append((row,c,o,h))
 answer=[]
 for (stage,arm,language),items in sorted(groups.items()):
  counts=[sum(x[1][i] for x in items) for i in range(64)];opps=[sum(x[2][i] for x in items) for i in range(64)];bins=[]
  for l,u in [(0,4),(4,8),(8,16),(16,32),(32,64)]:
   numerator=sum(counts[l:u]);denominator=sum(opps[l:u]);ratios=[]
   for _,c,o,_ in items:
    d=sum(o[l:u]);
    if d:ratios.append(F(sum(c[l:u]),d))
   bins.append({'count':numerator,'opportunities':denominator,'pooled':clean(F(numerator,denominator)) if denominator else None,'mean_packet_ratio':clean(sum(ratios,F())/len(ratios)) if ratios else None,'defined':len(ratios)})
  # Derive summaries again from the raw lag counts, opportunity counts and runs.
  marg=collections.defaultdict(list);hist=collections.Counter();events=0
  for row,c,o,h in items:
   hist.update(h);C=[sum(c[l:u]) for l,u in [(0,4),(4,8),(8,16),(16,32),(32,64)]];O0=[sum(o[l:u]) for l,u in [(0,4),(4,8),(8,16),(16,32),(32,64)]];s=sum(C[:4]);early=C[0]+C[1]
   def ratio(a,b):return F(a,b) if b else None
   def div(a,b):
    if a is None or b is None:return None
    if b==0:return 'inf' if a!=0 else None
    if a=='inf':return None if b=='inf' else 'inf'
    if b=='inf':return F(0)
    return a/b
   rr=div(div(ratio(C[0],O0[0]),ratio(sum(C[1:4]),sum(O0[1:4]))),div(ratio(C[3],O0[3]),ratio(sum(C[1:3]),sum(O0[1:3]))))
   slope=None
   if all(O0[:4]):
    xs=[2.5,6.5,12.5,24.5];ys=[math.log((C[i]+.5)/O0[i]) for i in range(4)];w=O0[:4];xm=sum(a*b for a,b in zip(xs,w))/sum(w);ym=sum(a*b for a,b in zip(ys,w))/sum(w);slope=sum(w[i]*(xs[i]-xm)*(ys[i]-ym) for i in range(4))/sum(w[i]*(xs[i]-xm)**2 for i in range(4))
   top=max(h,default=0);events+=top>=13
   d={'S2':s if sum(O0[:4]) else None,'early':early if sum(O0[:2]) else None,'E8':ratio(early,s),'F_early':ratio(C[0],s),'F_late':ratio(C[3],s),'slope':slope,'R_early_over_R_flat':rr,'RF':ratio(sum(k*v for k,v in h.items() if k>=2),sum(c)),'Lmax':top,'N4':sum(v for k,v in h.items() if k>=4),'N8':sum(v for k,v in h.items() if k>=8)}
   for k,v in d.items():
    assert clean(v)==row['derived'][k],(row['identity'],k,clean(v),row['derived'][k]);marg[k].append(math.inf if v=='inf' else v)
  margins={}
  for k,vals in marg.items():
   vs=sorted(x for x in vals if x is not None);n=len(vs);med=None if not n else vs[n//2] if n%2 else (vs[n//2-1]+vs[n//2])/2
   margins[k]={'defined':n,'missing':len(vals)-n,'min':clean(vs[0]) if n else None,'median':clean(med),'max':clean(vs[-1]) if n else None,'values':clean(vs)}
  n=len(items);ci=None if language=='pooled' else [float(beta.ppf(.025,events,n-events+1)) if events else 0.0,float(beta.ppf(.975,events+1,n-events)) if events<n else 1.0]
  answer.append({'stage':stage,'arm':arm,'language':language,'n':n,'lag_counts':counts,'lag_opportunities':opps,'lag_rates':[clean(F(c,o)) if o else None for c,o in zip(counts,opps)],'bins':bins,'marginals':margins,'run_histogram':clean(dict(sorted(hist.items()))),'event13':events,'event13_cp95_iid_reference':ci})
 return answer

def compare(a,b,path=''):
 if type(a)!=type(b):raise AssertionError((path,type(a),type(b)))
 if isinstance(a,dict):
  assert a.keys()==b.keys(),path
  for k in a:compare(a[k],b[k],path+'/'+str(k))
 elif isinstance(a,list):
  assert len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i))
 elif isinstance(a,float):assert abs(a-b)<=1e-12,(path,a,b)
 else:assert a==b,(path,a,b)

def independent_pairs(rows):
 by=collections.defaultdict(dict)
 for r in rows:by[(r['identity']['stage'],r['identity']['trial'])][r['identity']['arm']]=r
 result=[]
 for (stage,trial),g in sorted(by.items()):
  if not {'TB3','K1W8','K2W8'}<=set(g):continue
  for arm in ('K1W8','K2W8'):
   a=g['TB3']['derived'];b=g[arm]['derived'];x=unclean(a['E8']);y=unclean(b['E8'])
   result.append({'stage':stage,'trial':trial,'language':g[arm]['identity']['language'],'arm':arm,'TB3_minus_E8':clean(x-y) if x is not None and y is not None else None,'TB3_minus_S2':a['S2']-b['S2'] if a['S2'] is not None and b['S2'] is not None else None,'TB3_minus_Lmax':a['Lmax']-b['Lmax']})
 return result

def main():
 stamp('clean_rebuild_start');verify_freeze();seal=json.loads((O/'CLOSED_SEAL.json').read_text());assert sha(G/'records.jsonl')==seal['records'];rows=load(G/'records.jsonl');out=rebuild(rows);target=json.loads((G/'tables.json').read_text());compare(out,target);d=G/'clean';d.mkdir(exist_ok=True);write(d/'tables.json',out);p=independent_pairs(rows);compare(p,json.loads((G/'paired.json').read_text()));write(d/'paired.json',p)
 write(O/'CLEAN_AUDIT.json',{'rows':len(rows),'pair_bits_reconstructed':sum(len(r['sufficient']['pairs']) for r in rows),'tables':len(out),'paired_rows':len(p),'comparison':'PASS','absolute_float_tolerance':1e-12,'clean_table':sha(d/'tables.json')});stamp('clean_rebuild_complete',tables=len(out))
if __name__=='__main__':main()
