import json,collections,time,pathlib,ctypes as C,math
import rebuild892 as r
import reference892 as ref
from clock892 import clock,P
from study892 import summary,write
G=P/'generated'

def reference_main(n):
 clock('reference_main_before',n=n);tables={};folder=G/'reference_main';folder.mkdir(exist_ok=True)
 for law in ['C1','G3L']:
  clock('reference_main_cell_before',cell=law);start=time.monotonic();rows=[];cross_disagree=[]
  with (folder/(law+'.jsonl')).open('w') as f:
   for i in range(n):
    if time.monotonic()-start>2700:raise TimeoutError('reference main cell45minutes')
    s,attempts=ref.source(law,i,'reference-main');texts=ref.texts(s);m,ws=ref.count(s['pt']);m.update(confined=m['confinement']==1)
    w=[(a,b,start,start+d,end-start) for a,b,d,start,end in ws]
    source=dict(s,texts=texts,proposals=attempts,source_rejections=attempts-1,framing_retries=0)
    ownm,_=r.count(texts)
    if r.passes(ownm)!=ref.counter.card(m):cross_disagree.append(i)
    row={'cell':law,'namespace':'reference_main','index':i,'language':s['language'],'book':s['book'],'metrics':m,'windows':w,'MAPW':ref.counter.card(m),'minus_conf':ref.counter.card(m,False),'minus_RJ':ref.counter.card(m,True,False),'minus_both':ref.counter.card(m,False,False),'source':source,'proposals':attempts,'source_rejections':attempts-1}
    rows.append(row);f.write(json.dumps(row,separators=(',',':'))+'\n')
    if (i+1)%512==0:clock('reference_main_progress',cell=law,n=i+1,seconds=time.monotonic()-start)
  tables[law]=summary(rows,time.monotonic()-start);tables[law]['rebuild_counter_MAPW_disagreements']=cross_disagree
  clock('reference_main_cell_complete',cell=law,MAPW=tables[law]['MAPW'],n=n,seconds=tables[law]['seconds'])
 result={'n':n,'tables':tables,'comparison_to875':{law:r.two_proportion(v['MAPW'],n,*r.REFERENCE[law]) for law,v in tables.items()},'status':'COMPLETE','role':'extra fresh original-code calibration; original sources and original counter domain'}
 write('REFERENCE_MAIN.json',result);clock('reference_main_complete')
 return result

# No production counter/union-find is used below. Diagonal scan and BFS.
LIB=None
def independent(texts,original=False):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'independent892.dylib'));LIB.recount892.argtypes=[C.POINTER(C.c_int),C.POINTER(C.c_int),C.POINTER(C.c_int),C.c_int,C.POINTER(C.c_int),C.c_int]
 ints=[ord(c) for t in texts for c in t];xs=(C.c_int*len(ints))(*ints);ln=(C.c_int*9)(*map(len,texts));forks=(C.c_int*81)()
 for a,b,k in r.TREE:forks[a*9+b]=k
 capacity=512
 while True:
  out=(C.c_int*(capacity*5))();n=LIB.recount892(xs,ln,forks,int(original),out,capacity)
  if n>=0:break
  capacity*=2
 ws=sorted(tuple(out[k*5:k*5+5]) for k in range(n));adj=collections.defaultdict(set)
 for a,b,i,j,k in ws:
  for z in range(k):adj[a,i+z].add((b,j+z));adj[b,j+z].add((a,i+z))
 hist=collections.Counter();used=set();seen=set();confined=True;R=J=0
 for first in adj:
  if first in seen:continue
  todo=[first];seen.add(first);size=0;bodies=set()
  while todo:
   pos=todo.pop();size+=1;bodies.add(pos[0]);used.add(pos[0])
   for q in adj[pos]:
    if q not in seen:seen.add(q);todo.append(q)
  J+=1;R+=size;hist[str(size)]+=1
  confined &= bodies<=set([0,1,2]) or bodies<=set([4,6,7,8])
 return {'M':len(ws),'R':R,'J':J,'largest':max(map(int,hist),default=0),'hist':dict(hist),'confined':bool(confined),'unused':9-len(used)},ws

def recount():
 clock('main_recount_before');start=time.monotonic();tables={};failures=[];passing=0
 with (G/'passing_recount.jsonl').open('w') as pf:
  for namespace in ['main','reference_main']:
   for path in sorted((G/namespace).glob('*.jsonl')):
    cell=path.stem;count=0;sample=[];pass_count=0
    for line in path.open():
     row=json.loads(line)
     if row['index']>=16 and not row['MAPW']:continue
     original=namespace=='reference_main';m,ws=independent(row['source']['texts'],original)
     base=row['metrics'];good=all(m[k]==base[k] for k in m) and ws==sorted(map(tuple,row['windows']))
     # Original empty confinement is None; its bool interpretation is false,
     # while empty BFS is vacuously true. MAPW is already false with M=0.
     if original and m['J']==0:
      good=all(m[k]==base[k] for k in m if k!='confined') and ws==sorted(map(tuple,row['windows']))
     event=m['M']>=12 and m['largest']<=5 and m['unused']>=2 and m['confined'] and 327<=m['R']<=399 and 100<=m['J']<=122
     good &= event==row['MAPW'];count+=1
     if not good:failures.append([namespace,cell,row['index']])
     if row['index']<16:sample.append({'index':row['index'],'language':row['language'],'MAPW':event,'match':bool(good)})
     if row['MAPW']:
      pass_count+=1;passing+=1;pf.write(json.dumps({'namespace':namespace,'cell':cell,'index':row['index'],'metrics':m,'windows':ws,'match':bool(good)},separators=(',',':'))+'\n')
    tables[namespace+':'+cell]={'separately_recounted':count,'balanced_sample':sample,'passing_rows_recounted':pass_count}
    clock('main_recount_cell_complete',namespace=namespace,cell=cell,rows=count,pass_rows=pass_count)
 result={'status':'PASS' if not failures else 'FAILED_CONTROL','tables':tables,'failures':failures,'passing_window_lists':'generated/passing_recount.jsonl','passing_rows':passing,'seconds':time.monotonic()-start,'method':'separately written C++ diagonal maximal runs and Python adjacency BFS, all16 balanced blocks/cell plus every MAPW row'}
 write('RECOUNT.json',result);clock('main_recount_complete',status=result['status'],seconds=result['seconds'])
 if failures:raise RuntimeError('independent recount failed')
 return result

def sensitivity():
 clock('sensitivity_before');rows={}
 for cell in ['C1','G3L']:
  rows[cell]=[json.loads(line)['metrics'] for line in (G/'main'/(cell+'.jsonl')).open()]
 options={'M11':{'M':11},'M13':{'M':13},'largest4':{'largest':4},'largest6':{'largest':6},'unused1':{'unused':1},'unused3':{'unused':3}}
 for band,lo,hi in [('R',327,399),('J',100,122)]:
  for name,factor in [('shift_down',.95),('shift_up',1.05)]:options[band+'_'+name]={band+'lo':math.ceil(lo*factor),band+'hi':math.floor(hi*factor)}
  mid=(lo+hi)/2;half=(hi-lo)/2
  for name,factor in [('narrower',.95),('wider',1.05)]:options[band+'_'+name]={band+'lo':math.ceil(mid-half*factor),band+'hi':math.floor(mid+half*factor)}
 results={}
 for name,params in options.items():
  results[name]={'thresholds':params,'counts':{cell:sum(r.passes(m,**params) for m in rr) for cell,rr in rows.items()}}
 base={cell:sum(r.passes(m) for m in rr) for cell,rr in rows.items()}
 tighten=['M13','largest4','unused3','R_narrower','J_narrower'];halves=[name for name in tighten if all(results[name]['counts'][c]<=base[c]/2 for c in rows)]
 for v in results.values():v['ratios']={c:v['counts'][c]/base[c] if base[c] else None for c in rows}
 sharpness=sorted(tighten,key=lambda name:sum(results[name]['ratios'].values()))
 out={'status':'COMPLETE','n':len(rows['C1']),'baseline_counts':base,'variants':results,'genuine_tightenings':tighten,'halves_both':halves,'label':'SHARP' if len(halves)>=2 else 'BROAD','sharpest':sharpness,'shifted_bands_are_report_only':True,'nesting':'5% half-width contraction/expansion about midpoint','all_cells':{}}
 # Requested report-only sensitivity on every main cell, not only the laws.
 for path in sorted((G/'main').glob('*.jsonl')):
  rr=[json.loads(l)['metrics'] for l in path.open()]
  out['all_cells'][path.stem]={'baseline':sum(r.passes(m) for m in rr),**{name:sum(r.passes(m,**params) for m in rr) for name,params in options.items()}}
 # Supplemental alternate reading: move each endpoint inward/outward by5%
 # of that endpoint, rather than change half-width by5%. Report-only; the
 # primary interpretation above was pinned before reconciliation.
 endpoint={}
 for band,lo,hi in [('R',327,399),('J',100,122)]:
  for name,lower,upper in [('narrower',1.05,.95),('wider',.95,1.05)]:
   params={band+'lo':math.ceil(lo*lower),band+'hi':math.floor(hi*upper)}
   endpoint[band+'_'+name]={'thresholds':params,'counts':{c:sum(r.passes(m,**params) for m in rr) for c,rr in rows.items()}}
 out['supplemental_endpoint_nested_reading']={'status':'REPORT_ONLY_ALTERNATE_READING','variants':endpoint,'halves_both':[name for name,v in endpoint.items() if name.endswith('narrower') and all(v['counts'][c]<=base[c]/2 for c in rows)]}
 write('SENSITIVITY.json',out);clock('sensitivity_complete',label=out['label'],halves_both=halves)
 return out
if __name__=='__main__':
 import sys
 if sys.argv[1]=='reference':reference_main(int(sys.argv[2]))
 elif sys.argv[1]=='recount':recount()
 else:sensitivity()
