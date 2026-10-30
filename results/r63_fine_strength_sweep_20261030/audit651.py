import pathlib,sys,json,collections
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D/'generated/closure/reused611'))
from second599 import verify
from reducers651 import slow_lags
from discovery651 import slow_detect
from graph_audit651 import graph

def inspect(packets,rows,slow_trials):
 by={(r['trial'],r['id']):r for r in rows};groups=collections.defaultdict(list);chars=0;discovered=0
 for p in packets:
  r=by[p['trial'],p['id']];chars+=verify(p);groups[p['trial']].append(p)
  # Independent raw array recount, using index combinations and first mismatch.
  hits=[0]*64;opp=[0]*64
  for i in range(9):
   for j in range(i+1,9):
    x,y=p['S'][i],p['S'][j];dif=next((a for a,(b,c) in enumerate(zip(x,y)) if b!=c),min(len(x),len(y)))
    if dif>0:
     for t in range(dif+1,min(len(x),len(y),dif+65)):
      opp[t-dif-1]+=1;hits[t-dif-1]+=x[t]==y[t]
  assert hits==r['lag_counts'] and opp==r['opportunities']
  if p['trial'] in slow_trials:
   assert slow_detect(p['S'])==p['H'];g=graph(p['S'],p['H']);assert all(r[k]==v for k,v in g.items());discovered+=1
 for trial,ps in groups.items():
  assert len(ps)==7 and len({p['source_hash'] for p in ps})==1
  k0=next(p for p in ps if p['id']=='K0');assert all(p['pt']==k0['pt'] and p['key']['deck']==k0['key']['deck'] for p in ps)
  rails=sorted((p for p in ps if p['id']!='K0'),key=lambda p:p['key']['dose'])
  for p in rails:
   k=p['key'];n=k['dose'];rail=set(k['rail']);assert all(len(set(sum(t,[])))==2*n and sum(x in rail for x,y in t)==round(20*n/41) and all((x in rail)==(y in rail) for x,y in t) for t in k['tapes'])
   assert all(t==order[:n] for t,order in zip(k['tapes'],k['pair_orders']))
  assert all(a['key']['pair_orders']==b['key']['pair_orders'] and all(x==y[:len(x)] for x,y in zip(a['key']['tapes'],b['key']['tapes'])) for a,b in zip(rails,rails[1:]))
 return {'independent_codec_characters':chars,'raw_array_recounts':len(packets),'slow_discovery_packets':discovered,'blocks':len(groups)}
