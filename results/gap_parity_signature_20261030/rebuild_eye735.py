"""Independent Eye-placement consumer, aggregate receipts only; never opens the raw target."""
from common735 import P,G,load,save,stream,clock
import collections,pathlib,json,math
from fractions import Fraction

def ratio(c,gaps):
 O=0;V=0
 for g,n in zip(gaps,c):
  if g%2:O+=n
  else:V+=n
 return {'O':O,'V':V,'total':O+V,'Omega':O/(O+V) if O+V else None}
def rank(v,t):return {'n':len(v),'lower':(1+sum(t>=x for x in v))/(len(v)+1),'upper':(1+sum(t<=x for x in v))/(len(v)+1)}
def om(v,t,gaps):
 target=ratio(t,gaps);vals=[ratio(x,gaps) for x in v];good=[x for x in vals if x['total']]
 if not target['total']:return {'Eye':target,'target_undefined':True,'n':len(good),'undefined':len(vals)-len(good),'two_sided':None,'OUT':False}
 tf=Fraction(target['O'],target['total']);lo=sum(Fraction(x['O'],x['total'])<=tf for x in good);hi=sum(Fraction(x['O'],x['total'])>=tf for x in good);n=len(good);p=min(1.,2*(1+min(lo,hi))/(n+1))
 return {'Eye':target,'n':n,'undefined':len(vals)-n,'lower_inclusive':lo,'upper_inclusive':hi,'two_sided':p,'OUT':n>=1024 and p<=.002,'rule':'2*min(inclusive lower, inclusive upper), add one / (n+1), capped at 1; integer cross-products'}
def run():
 clock('eye_aggregate_rebuild_before');target=load(P/'EYE_RECEIPT.json');groups=collections.defaultdict(list);refs=list(stream(G/'census_rows.jsonl'))
 for r in stream(G/'main/rows.jsonl'):refs.append({'cohort':'735_fresh','role':r['id'],'language':r['language'],'corner':r['C5'],'raw':r['raw'],**r['opening']})
 for r in refs:
  for lang in ('all',r['language']):
   groups['/'.join((r['cohort'],r['role'],lang,'all'))].append(r)
   if r['corner']:groups['/'.join((r['cohort'],r['role'],lang,'own_C5'))].append(r)
 out={}
 for key,rr in sorted(groups.items()):
  d={}
  for mode in ('raw','removed','dedup'):
   v=target[mode];d[mode]={'gaps4_9':{str(g):{'Eye':v[g-2],**rank([r[mode][g-2] for r in rr],v[g-2])} for g in (4,9)},'Omega_2_12':om([r[mode][:11] for r in rr],v[:11],range(2,13)),'max_2_12':{'Eye':max(v[:11]),**rank([max(r[mode][:11]) for r in rr],max(v[:11]))}}
   if all(len(r[mode])==63 for r in rr):
    d[mode]['Omega_2_64']=om([r[mode] for r in rr],v,range(2,65));d[mode]['max_2_64']={'Eye':max(v),'all_winning_gaps':[g for g in range(2,65) if v[g-2]==max(v)],**rank([max(r[mode]) for r in rr],max(v))}
   else:
    why='Optional Stage3 reference spectra cover only gaps2..12.';d[mode]['Omega_2_64']={'status':'UNAVAILABLE_SHORT_REFERENCE','n':len(rr),'Eye':ratio(v,range(2,65)),'reason':why};d[mode]['max_2_64']={'status':'UNAVAILABLE_SHORT_REFERENCE','n':len(rr),'Eye':max(v),'reason':why}
  out[key]=d
 expected=load(P/'EYE_PLACEMENTS.json');assert out==expected
 base=G/'eye_aggregate_empty_rebuild';base.mkdir(exist_ok=False);save('EYE_PLACEMENTS.json',out,base)
 save('EYE_REPORT_REBUILD.json',{'status':'PASS','tables':len(out),'independent_fraction_rank_and_group_consumer':True,'counts_from':'EYE_RECEIPT.json aggregate spectrum only','raw_reads':0,'raw_hashes':0,'all_fields_canonical_equal':True,'overall_control_order_verdict':'FAILED_CONTROL; not repaired by this late check'});clock('eye_aggregate_rebuild_checkpoint')
if __name__=='__main__':run()
