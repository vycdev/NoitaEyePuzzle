import census649 as c,run649 as r
import json,collections,itertools,time
c.clock('independent_floor_start');begin=time.monotonic();qs=c.load();ids=set(json.loads((c.D/'VALIDATION.json').read_text())['distinct_blocks']);rows={(x['trial'],x['id']):x for x in json.loads((c.G/'rows.json').read_text())};err=[];cnt=0
for q in qs:
 if q['trial'] not in ids:continue
 H=q['H'];eds=[];offset=collections.defaultdict(set)
 for h in H:
  m=dict(h['arrows']);i,j=h['i'],h['j'];off=h['offset'];offset[i,j].add(off);eds += [(i,j,h['start'],h['end'],off,m),(j,i,h['other_start'],h['other_end'],-off,{v:k for k,v in m.items()})]
 adj=collections.defaultdict(list)
 for ix,e in enumerate(eds):adj[e[0]].append((ix,e))
 n=0;visited=0;stack=[]
 for root in range(9):
  for ix,e in adj[root]:
   if e[1]>root:stack.append((root,e[1],frozenset((root,e[1])),e[4],e[2],e[3],ix,ix,1))
 while stack and n<69 and visited<=20000000:
  root,at,seen,delta,lo,hi,first,prev,depth=stack.pop();visited+=1
  for ix,e in adj[at]:
   if ix==prev^1:continue
   l=max(lo,e[2]-delta);h=min(hi,e[3]-delta)
   if l>=h:continue
   if e[1]==root:
    if depth+1<=8 and delta+e[4]==0 and first<ix^1:n+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:stack.append((root,e[1],seen|{e[1]},delta+e[4],l,h,first,ix,depth+1))
   if n>=69:break
 status='UNKNOWN' if visited>20000000 else 'AT_LEAST' if n>=69 else 'EXACT';n=min(n,69)
 extras=[h for h in H if (h['i'],h['j'],h['start'],h['other_start'],h['length']) not in c.ANCHORS];nc=0
 for i,a in enumerate(H):
  for b in H[i+1:]:
   if a not in extras and b not in extras:continue
   x,y=dict(a['arrows']),dict(b['arrows'])
   for symbol in range(83):
    if symbol in x and symbol in y and y[symbol] in x and x[symbol] in y and x[y[symbol]]!=y[x[symbol]]:nc+=1
 fields={'passages':len(H),'extras':len(extras),'closures':n,'closure_status':status,'noncommuting':nc,'offset':max((len(z) for z in offset.values()),default=0)};old=rows[q['trial'],q['id']]
 for k,v in fields.items():
  if old[k]!=v:err.append([q['trial'],q['id'],k,v,old[k]])
 cnt+=1
c.save('INDEPENDENT_FLOORS.json',{'rows':cnt,'distinct_balanced_blocks':sorted(ids),'fields':['passages','extras','closure/status','noncommuting','offset'],'method':'independent stack traversal, explicit symbol iteration for noncommutation; independently enumerated triangle in full census','discrepancies':err,'seconds':time.monotonic()-begin,'discovery':'Regeneration invokes both historical canonical passage implementations; they are shared with 632, not newly independent discovery code.'});c.clock('independent_floor_complete');print(json.dumps({'rows':cnt,'errors':err[:5],'nerrors':len(err)}))
