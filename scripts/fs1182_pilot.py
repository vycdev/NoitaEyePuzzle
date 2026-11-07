from fs1182_controls import *
import statistics

def one(arg):
 name,h,i=arg;seed=1182600000+1000*NAMES.index(name)+i;ct=prefix(random_packet(seed),h);tag=f'pilot_{name}_{h}_{i}'
 rr,row=execute(dict(name=name,ct=ct,seconds=60,tag=tag),tag,60)
 return row|dict(name=name,horizon=h,seed=seed,nodes=rr.get('trace',[{}])[0].get('nodes'))

def main():
 clock('stage1_speed_pilot_start');rows=[]
 with ThreadPoolExecutor(max_workers=2) as pool:
  for row in pool.map(one,[(n,h,i) for h in (255,98) for n in NAMES for i in range(2)]):
   rows.append(row);write(R/'PILOT1182.json',dict(rows=rows,complete=False));print(row['name'],row['horizon'],row['status'],row['seconds'],flush=True)
 summary=[]
 for n in NAMES:
  d={str(h):dict(median_seconds=statistics.median(r['seconds'] for r in rows if r['name']==n and r['horizon']==h),statuses=dict(collections.Counter(r['status'] for r in rows if r['name']==n and r['horizon']==h))) for h in (98,255)}
  summary.append(dict(name=n,**d))
 decided=sum(all(r['status'] in ('SAT','UNSAT') for r in rows if r['name']==n and r['horizon']==255) for n in NAMES)
 write(R/'PILOT1182.json',dict(rows=rows,summary=summary,complete=True,designs_deciding255_within60=decided,success=decided>=8))
 clock('stage1_complete',decided255=decided);checkpoint('stage1 exact native engine exhaustive controls and speed pilot')
if __name__=='__main__':main()
