#!/usr/bin/env python3
import collections,json,math,pathlib,statistics,sys
from continuation_consumer import ARMS,FLOORS,digest,dump,SRC

def check(rows,trials):
 expected={(a+('_NULL' if c else ''),t,c) for t in trials for a in ARMS for c in (False,True)}
 keys=[(x['id'],x['trial'],x['control']) for x in rows]
 if len(keys)!=len(expected) or set(keys)!=expected:raise ValueError('missing, duplicate, or wrong control')
 for x in rows:
  if x['control'] != x['id'].endswith('_NULL'):raise ValueError('wrong control')

def cell(rows):
 return {'n':len(rows),'six':{k:sum(x['hits'][k] for x in rows) for k in FLOORS},'joint':sum(x['joint'] for x in rows),'triangle_conflicts':sum(x['triangle_failures']>0 for x in rows),'unknown_closure':sum(x['closure_status']=='UNKNOWN' for x in rows),'E8_missing':sum(x['E8'] is None for x in rows),'S2_median':statistics.median(x['S2'] for x in rows),'E8_median':(statistics.median(es) if (es:=[x['E8'] for x in rows if x['E8'] is not None]) else None),'doubles':sum(x['doubles'] for x in rows)}
def aggregate(rows,trials):
 check(rows,trials);by={(r['id'],r['trial']):r for r in rows};cells={}
 for a in ARMS:
  for ctrl in ('','_NULL'):
   rs=[by[a+ctrl,t] for t in trials];cells[a+ctrl]={'all':cell(rs),**{lang:cell([r for r in rs if r['language']==lang]) for lang in ('en','fi')}}
 return cells

def compare_with(rows,other):
 diff=[]
 fields=['lag_counts','opportunities','S2','E8','passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures','hits','joint','doubles','flatness','b','bc','T_b','T_bc','EW_b','C6','counts','bin_opportunities','P8','median_onset','pairs_with_returns','F_early','F_late','log_rate_slope','R_early_over_R_flat','D66']
 for r in rows:
  s=other[r['id'],r['trial']]
  for k in fields:
   a,b=r[k],s[k];same=abs(a-b)<=1e-9 if isinstance(a,float) and isinstance(b,(int,float)) else a==b
   if not same:diff.append([r['id'],r['trial'],k,a,b])
  if r['closure_status']=='UNKNOWN' or s['closure_status']=='UNKNOWN':
   if r['closure_status']!=s['closure_status']:diff.append([r['id'],r['trial'],'closure_status',r['closure_status'],s['closure_status']])
  elif r['closure_status']=='EXACT' and s['closure_status']=='EXACT':
   if r['closures']!=s['closures']:diff.append([r['id'],r['trial'],'closures',r['closures'],s['closures']])
  elif (r['closures']>=69)!=(s['closures']>=69):diff.append([r['id'],r['trial'],'closure_threshold',r['closures'],s['closures']])
 return diff

def compare(rows):
 ent=next(x for x in json.loads((SRC/'GENERATED_MANIFEST.json').read_text())['files'] if x['path']=='generated/main_scores.jsonl');path=SRC/ent['path'];assert digest(path)=={k:ent[k] for k in ('bytes','sha256')}
 other={(x['id'],x['trial']):x for x in map(json.loads,path.open())};return compare_with(rows,other)

def sign(values):
 pos=sum(v>0 for v in values);neg=sum(v<0 for v in values);n=pos+neg
 return {'positive':pos,'negative':neg,'ties':len(values)-n,'p':sum(math.comb(n,k) for k in range(pos,n+1))/2**n if n else 1.0}
def holm(p):
 order=sorted(p,key=lambda k:p[k]);last=0;out={}
 for i,k in enumerate(order):last=max(last,min(1,(len(order)-i)*p[k]));out[k]=last
 return out

def candidate(rows,tc7):
 by={(r['id'],r['trial']):r for r in rows};trials=list(dict.fromkeys(r['trial'] for r in rows));by.update({(r['id'],r['trial']):r for r in tc7});arms=('TC5','TC6','TC7');tests={};lift={}
 for a in arms:
  lift[a]=sign([by[a,t]['S2']-by['LF4',t]['S2'] for t in trials])
  for k in FLOORS:tests[a+':'+k]=sign([int(by['LF4',t]['hits'][k])-int(by[a,t]['hits'][k]) for t in trials])
 adj=holm({k:v['p'] for k,v in tests.items()});lh=holm({k:v['p'] for k,v in lift.items()})
 cells=aggregate(rows,trials);gates={}
 for a in ('TC5','TC6'):
  c=cells[a]['all'];gates[a]={'S2_band':55<=c['S2_median']<=80,'E8':c['E8_missing']==0 and c['E8_median'] is not None and c['E8_median']<=.227,'joint_floors':c['joint']>=4,'floors_vs_LF4':all(adj[a+':'+k]>=.05 for k in FLOORS),'zero_doubles':c['doubles']==0}
 return {'gates':gates,'floor_tests':{k:{**v,'Holm_p':adj[k]} for k,v in tests.items()},'S2_tests':{k:{**v,'Holm_p':lh[k]} for k,v in lift.items()},'multiplicity':'18 floor and 3 S2 tests; TC7 producer scores shared'}

def bootstrap(rows,draws):
 by={(r['id'],r['trial']):r for r in rows};out={}
 def quant(v,p):
  v=sorted(v);t=(len(v)-1)*p;i=int(t);return v[i]+(v[min(i+1,len(v)-1)]-v[i])*(t-i)
 for a in ARMS:
  # paired within group, original minus own null; re-use producer's group draws
  vals={k:[] for k in ['S2','E8',*FLOORS,'joint']}
  for draw in draws:
   for k in vals:
    x=[by[a,t] for t in draw];y=[by[a+'_NULL',t] for t in draw]
    def stat(z):
     if k in ('S2','E8'):
      v=[r[k] for r in z if r[k] is not None];return statistics.median(v) if v else None
     return sum(r['joint'] if k=='joint' else r['hits'][k] for r in z)/len(z)
    sx,sy=stat(x),stat(y)
    if sx is not None and sy is not None:vals[k].append(sx-sy)
  out[a]={k:[quant(v,.025),quant(v,.975)] if v else None for k,v in vals.items()}
 return out
if __name__=='__main__':
 dest=pathlib.Path(sys.argv[1]);rows=json.loads((dest/'metrics_256.json').read_text()); trials=json.loads((SRC/'MAIN_PROTOCOL.json').read_text())['trials'];z=aggregate(rows,trials);dump(dest/'aggregate.json',z)
 if len(sys.argv)>2 and sys.argv[2]=='compare':
  dump(dest/'discrepancies.json',compare(rows))
  tc7=[x for x in map(json.loads,(SRC/'generated/main_scores.jsonl').open()) if x['id']=='TC7'];dump(dest/'candidate.json',candidate(rows,tc7))
  draws=json.loads((SRC/'generated/main_bootstrap.json').read_text())['draws'];dump(dest/'paired_bootstrap.json',bootstrap(rows,draws))
