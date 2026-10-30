"""All occupancy/floor curves and same-block original/null contrasts."""
from runner731 import *
from consumer731 import interval,quant,dump

def build(rs,alloc):
 by={(r['trial'],r['id']):r for r in rs};out={}
 for scope in ('all','en','fi'):
  out[scope]={}
  for arm in ARMS:
   ids=[t for t,v in alloc.items() if scope=='all' or v['language']==scope];pairs=[t for t in ids if (t,arm) in by and (t,arm+'_NULL') in by];v=[by[t,arm] for t in ids if (t,arm) in by]
   q={}
   for f in ['R','J','M','S2']:
    q[f]=[quant([r[f] for r in v],x) for x in (.025,.25,.5,.75,.975)]
   for i in range(5):q['occupancy_'+str(i+1)]=[quant([r['occupancy'][i] for r in v],x) for x in (.025,.25,.5,.75,.975)]
   occ=[statistics.median([by[t,arm]['occupancy'][i]-by[t,arm+'_NULL']['occupancy'][i] for t in pairs]) if pairs else None for i in range(5)]
   floors={f:dict(original=sum(by[t,arm]['hits'][f] for t in pairs),null=sum(by[t,arm+'_NULL']['hits'][f] for t in pairs)) for f in ('passages','extras','closures','noncommuting','triangle_agreements')}
   out[scope][arm]=dict(allocated=len(ids),completed=len(v),common_null_pairs=len(pairs),occupancy_paired_median_differences=occ,floor_common_pairs=floors,quantiles=q,closure_UNKNOWN=sum(r['closure_status']=='UNKNOWN' for r in v),triangle_conflicts=sum(bool(r['triangle_failures']) for r in v))
 return out

def table(z):
 out=['|Scope|Arm|Allocated/completed|P/X/C/NC/T on common null pairs (original / null)|Five pooled occupancy bins|Five median paired occupancy differences vs own null|Closure UNKNOWN / triangle conflicts|','|---|---|---:|---|---|---|---|']
 main=load(D/'MAIN_SUMMARY.json')
 for scope,arms in z.items():
  for a,v in arms.items():
   floors='; '.join(f"{v['floor_common_pairs'][f]['original']}/{v['floor_common_pairs'][f]['null']}" for f in ('passages','extras','closures','noncommuting','triangle_agreements'))
   out.append('|'+ '|'.join(map(str,[scope,a,str(v['completed'])+'/'+str(v['allocated']),floors,main[scope][a]['occupancy'],v['occupancy_paired_median_differences'],str(v['closure_UNKNOWN'])+'/'+str(v['triangle_conflicts'])]))+'|')
 return '\n'.join(out)+'\n'
if __name__=='__main__':
 clock('supplement_before');g=G/'main';alloc={int(k):v for k,v in load(g/'allocation.json').items()};rs=list(rows(g/'rows.jsonl'));out=build(rs,alloc);(D/'MAIN_SUPPLEMENT.json').write_text(dump(out));(D/'MAIN_SUPPLEMENT.md').write_text(table(out));clock('supplement_checkpoint')
