from fs1182_controls import *
import statistics

def one(arg):
 name,h,i=arg;seed=1182615000+1000*NAMES.index(name)+i;tag=f'hpilot_{name}_{h}_{i}';ct=prefix(random_packet(seed),h)
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(name=name,ct=ct,seconds=60,tag=tag));mon=child('scripts/fs1182_hybrid.py',[ip,op],64,tag);rr=read(op) if op.exists() else dict(status='CAPPED',seconds=mon['seconds'],reason=mon['reason'])
 return dict(name=name,horizon=h,seed=seed,status=rr['status'],seconds=rr['seconds'],input=pin(ip),output=pin(op) if op.exists() else None,monitor=mon['reason'],trace=rr.get('trace'))

def main():
 clock('stage1_hybrid_speed_pilot_start');rows=[]
 with ThreadPoolExecutor(max_workers=2) as pool:
  for row in pool.map(one,[(n,h,i) for h in (255,98) for n in NAMES for i in range(2)]):
   rows.append(row);write(R/'HYBRID_PILOT1182.json',dict(rows=rows,complete=False));print(row['name'],row['horizon'],row['status'],row['seconds'],flush=True)
 summary=[]
 for n in NAMES:
  d={str(h):dict(median_seconds=statistics.median(r['seconds'] for r in rows if r['name']==n and r['horizon']==h),statuses=dict(collections.Counter(r['status'] for r in rows if r['name']==n and r['horizon']==h))) for h in (98,255)};summary.append(dict(name=n,**d))
 decided=sum(all(r['status'] in ('SAT','UNSAT') for r in rows if r['name']==n and r['horizon']==255) for n in NAMES)
 write(R/'HYBRID_PILOT1182.json',dict(rows=rows,summary=summary,complete=True,designs_deciding255_within60=decided,success=decided>=8))
 clock('stage1_hybrid_complete',decided255=decided);checkpoint('stage1 CDCL exact companion fresh exhaustive controls and new speed pilot')
if __name__=='__main__':main()
