#!/usr/bin/env python3
import driver as D,census as C
import collections,datetime,json,math,statistics
from scipy.stats import beta

def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0,float(beta.ppf(.975,k+1,n-k)) if k<n else 1]
def dist(xs):
 a=sorted(x for x in xs if isinstance(x,(int,float)) and math.isfinite(x));n=len(a)
 return {'n':n,'missing':sum(x is None for x in xs),'infinite':sum(x=='inf' for x in xs),'median':statistics.median(a) if n else None,'central95':[a[math.ceil(.025*n)-1],a[math.ceil(.975*n)-1]] if n else None}
def table(rows):
 C.audit_identity(rows,D.expected());groups=collections.defaultdict(list)
 for r in rows:groups[(r['identity']['stage'],r['identity']['id'],r['identity']['language'])].append(r)
 out={}
 for key,rr in sorted(groups.items()):
  result={};n=len(rr)
  for mask in ('general','d24','dropped'):
   values=[r if mask=='general' else r[mask] for r in rr];lag=[sum(z['lag_counts'][i] for z in values) for i in range(64)];opp=[sum(z['opportunities'][i] for z in values) for i in range(64)];bins=[sum(lag[a:b]) for a,b in C.BINS];o=[sum(opp[a:b]) for a,b in C.BINS];hist=collections.Counter()
   for z in values:hist.update({int(k):v for k,v in z['run_hist'].items()})
   event={'exact13':sum(z['run_exact13']>0 for z in values),'atleast13':sum(z['run_atleast13']>0 for z in values)}
   result[mask]={'n':n,'lag_counts':lag,'lag_opportunities':opp,'lag_occupancy':[a/b if b else None for a,b in zip(lag,opp)],'bin_counts':bins,'bin_opportunities':o,'bin_occupancy':[a/b if b else None for a,b in zip(bins,o)],'S2_total':sum(bins[:4]),'pooled_E8':sum(bins[:2])/sum(bins[:4]) if sum(bins[:4]) else None,'packet_distributions':{k:dist([z[k] for z in values]) for k in ('S2','E8','Lmax','N4','N8','RF')},'marginals_155':[dist([z['marginals'][i] for z in values]) for i in range(4)],'histogram':dict(sorted(hist.items())),'group_max_run':max(z['Lmax'] for z in values),'event':{k:{'count':v,'n':n,'conditional_interval95':interval(v,n)} for k,v in event.items()}}
  result['scalars']={k:dist([z[k] for z in rr]) for k in ('b','C6')};result['floor_events']={k:{'count':(c:=sum(z['floor']['hits'][k] for z in rr)),'n':n,'conditional_interval95':interval(c,n)} for k in C.NAMES};j=sum(z['floor']['joint'] for z in rr);m=sum(z['mask_template'] for z in rr);result['joint']={'count':j,'n':n,'conditional_interval95':interval(j,n)};result['mask']={'count':m,'n':n,'conditional_interval95':interval(m,n)};out['/'.join(key)]=result
 return out
if __name__=='__main__':
 D.clock('detailed tables before');records=D.loadclosed(D.GEN/'records.jsonl');a=table(records);D.write(D.GEN/'detailed_tables.json',a);b=table(D.loadclosed(D.GEN/'records.jsonl'));D.write(D.GEN/'clean'/'detailed_tables.json',b);assert (D.GEN/'detailed_tables.json').read_bytes()==(D.GEN/'clean'/'detailed_tables.json').read_bytes()
 D.write(D.O/'DETAILED_TABLES_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'table':D.hashfile(D.GEN/'detailed_tables.json'),'clean_reconstruction_identical':True,'chronology':'Supplementary d24, dropped-pair and interval tables derived from already sealed records after historical score comparison.'});D.clock('detailed tables checkpoint')
