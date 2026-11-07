"""Exact necessary within-window source costs, retaining all copy dependence."""
from sd1151_sourcesat import *
from fractions import Fraction
import numpy as np

def atoms():
 cc,neq=union_geometry();special={r for edge in neq for r in edge};loc=collections.defaultdict(list)
 for b,row in enumerate(cc):
  for t,r in enumerate(row):loc[r].append((b,t))
 assigned=set();out=[]
 for row in cc:
  t=0
  while t<len(row):
   r=row[t]
   if r in assigned:t+=1;continue
   seq=[r]
   while t+len(seq)<len(row):
    k=len(seq);q=row[t+k]
    if q in assigned or q in seq or loc[q]!=[(b,s+k) for b,s in loc[r]]:break
    seq.append(q)
   assigned.update(seq)
   if not any(r in special for r in seq):out.append((len(seq),loc[r]))
   t+=len(seq)
 return out

def intervals(ks):
 out=[]
 for k in sorted(ks):
  if out and k==out[-1][1]+1:out[-1][1]=k
  else:out.append([k,k])
 return out

def main():
 clock('source_prices_before');base=atoms();books=read(R/'PRICE_SOURCES1151.json')['books'];prices={m:[] for m in ('T_LINEAR','H_CONTEXT','CE_STATIC')}
 for book in books:
  a=np.fromiter((ABC.index(c) for c in (ROOT/book['normalized']['path']).read_text()),np.int64);bad={}
  bad['T_LINEAR']=(a[1:]==a[:-1]-1);bad['CE_STATIC']=(a[1:]==a[:-1]);sz=np.where(a[1:-1]<2,4,3);bad['H_CONTEXT']=(a[1:-1]==a[2:])&((1+a[:-2])%sz==0)
  prefixes={m:np.r_[0,np.cumsum(v)] for m,v in bad.items()}
  for model in prices:
   product=Fraction(1);rows=[];cache={}
   for n,occ in base:
    if model=='CE_STATIC':ks={k for k in range(n-1) if any(s+k>=49 for b,s in occ)}
    else:ks={k for k in range(n-1) if any(b==0 or s+k!=48 for b,s in occ)}
    if model=='H_CONTEXT':ks={k-1 for k in ks if k>=1}
    if not ks:continue
    iv=intervals(ks);key=(n,tuple(map(tuple,iv)));den=len(a)-n+1
    if key not in cache:
     good=np.ones(den,dtype=bool);pref=prefixes[model]
     for lo,hi in iv:good&=pref[hi+1:hi+1+den]==pref[lo:lo+den]
     cache[key]=int(good.sum())
    num=cache[key];product*=Fraction(num,den);rows.append(dict(length=n,occurrences=occ,required_internal_intervals=iv,allowed_offsets=num,total_offsets=den))
   prices[model].append((product,dict(book=book['book'],windows=rows,probability_numerator=str(product.numerator),probability_denominator=str(product.denominator))))
 results=[]
 for m,vals in prices.items():
  p=sum((p for p,r in vals),Fraction())/len(vals);results.append(dict(id=m,necessary_price_bits=-math.log2(float(p)),probability_numerator=str(p.numerator),probability_denominator=str(p.denominator),books=[r for p,r in vals]))
 doc=read(R/'CONDITIONING_PRICE1151.json');lookup={r['id']:r for r in results};static={'C_ADJ','E_ADJ','C_RUN','E_RUN','C_PAIR','E_PAIR'}
 for row in doc['rows']:
  m='CE_STATIC' if row['id'] in static else row['id']
  if m in lookup:row['exact_necessary_within_window_source_price']=lookup[m];row['conditioning_price_bits_interval95'][0]=max(row['conditioning_price_bits_interval95'][0],lookup[m]['necessary_price_bits'])
 write(R/'CONDITIONING_PRICE1151.json',doc);write(R/'EXACT_SOURCE_PRICES1151.json',dict(rows=results,proof='Keep only independent maximal source windows containing no fork/mask inequality root, so their uniform offset laws are unaffected by source-inequality conditioning. Count every required internal bad-pair/triple exclusion exactly in each fixed fresh book, retaining all repeated occurrences as a single window. Ignore seams and other constraints, so these products are necessary-event upper probabilities and exact lower costs for the full contract. T_LINEARforbids descending adjacent source ranks; H_CONTEXTforbids internal a,a preceded by r with1+r divisible by its3/4classsize; C/EADJ/RUN/PAIRfreeze at phase0under no emitted doubles and therefore forbid equal adjacent post49source letters. ECHO is not given this bound.',qualification='These costs are not added to the already joint sampled cost. They strengthen its lower endpoint. They never refute the design, and do not replace the iid17.8bit reference with an independence assumption.'))
 clock('source_prices_complete',costs={r['id']:r['necessary_price_bits'] for r in results})
if __name__=='__main__':main()
