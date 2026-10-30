#!/usr/bin/env python3
import collections, itertools, json, math, sys, time
from pathlib import Path
P=Path(__file__).resolve().parent
SOURCE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main')
T={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def norm(x):return json.dumps(json.loads(json.dumps(x,allow_nan=False)),sort_keys=True,separators=(',',':'))
def eq(a,b):return norm(a)==norm(b)
def save(path,x):path.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def decide(g,threshold=T):
 out={}
 for name,minimum in threshold.items():
  if name=='closures' and (g['closure_status']=='UNKNOWN' or (g['closure_status']=='AT_LEAST' and g[name]<minimum)):out[name]=None
  else:out[name]=g[name]>=minimum and (name!='triangle_agreements' or g['triangle_failures']==0)
 joint=False if False in out.values() else None if None in out.values() else True
 return {'hits':out,'joint':joint}
def truth():
 rows=[]; base=dict(T,closure_status='EXACT',triangle_failures=0)
 for name,t in T.items():
  for d in (-1,0,1):
   g=dict(base);g[name]=t+d; expected={n:(False if n==name and d==-1 else True) for n in T}
   rows.append({'case':f'{name} {d:+}', 'input':g,'expected':{'hits':expected,'joint':d>=0}})
 for name,updates,expect in [('unknown',{'closure_status':'UNKNOWN'},None),('lower_bound',{'closure_status':'AT_LEAST','closures':68},None),('conflict',{'triangle_failures':1},False)]:
  g=dict(base,**updates); e={n:True for n in T};e['closures' if name!='conflict' else 'triangle_agreements']=expect
  rows.append({'case':name,'input':g,'expected':{'hits':e,'joint':expect}})
 for row in rows:
  row['actual']=decide(row['input']);assert eq(row['actual'],row['expected']),row
 mutations=[]
 for a,b in itertools.combinations(T,2):
  mutated=dict(T);mutated[a],mutated[b]=T[b],T[a]
  detected=any(not eq(decide(r['input'],mutated),r['expected']) for r in rows)
  mutations.append({'swap':[a,b],'expected':True,'actual':detected});assert eq(detected,True)
 return {'rows':rows,'mutations':mutations,'expected_rows':21,'expected_mutations_detected':15}
def count(S,H):
 maps=[dict(h['arrows']) for h in H]; offsets=collections.defaultdict(set); adj=collections.defaultdict(list); directed=[]
 extra=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCHORS for h in H]
 for i,(h,m) in enumerate(zip(H,maps)):
  offsets[h['i'],h['j']].add(h['offset'])
  f=(h['i'],h['j'],h['start'],h['end'],h['offset'],m,2*i)
  b=(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in m.items()},2*i+1)
  for edge in (f,b):adj[edge[0]].append(edge);directed.append(edge)
 nc=0
 for i,f in enumerate(maps):
  for j in range(i):
   g=maps[j]
   if not (extra[i] or extra[j]):continue
   for x in f.keys() & g.keys():
    if g[x] in f and f[x] in g: nc+=f[g[x]]!=g[f[x]]
 best=bad=0
 for e in directed:
  a,b,lo,hi,d,f,_=e
  for v in adj[b]:
   if v[1]==a:continue
   for w in adj[v[1]]:
    if w[1]!=a or d+v[4]+w[4]!=0:continue
    l=max(lo,v[2]-d,w[2]-d-v[4]);h=min(hi,v[3]-d,w[3]-d-v[4])
    if l>=h:continue
    values=[w[5][v[5][f[x]]]==x for x in set(S[a][l:h])]
    bad+=sum(not x for x in values)
    if all(values):best=max(best,len(values))
 # Enumerate simple cycles once, with root as smallest vertex and directed-edge reversal deduplication.
 found=0; nodes=0; unknown=False
 def visit(root,vertex,seen,shift,low,high,first,previous,depth):
  nonlocal found,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for e in adj[vertex]:
   if e[6]==(previous^1):continue
   l=max(low,e[2]-shift); h=min(high,e[3]-shift)
   if l>=h:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):found+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:
    visit(root,e[1],seen|{e[1]},shift+e[4],l,h,first,e[6],depth+1)
   if unknown or found>=70:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if unknown or found>=70:break
  if unknown or found>=70:break
 return {'passages':len(H),'extras':sum(extra),'max_offsets':max(map(len,offsets.values()),default=0),'closures':found,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if found>=70 else 'EXACT','noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad}
def run(n):
 scores=[json.loads(x) for x in (SOURCE/'scores.jsonl').open()]; result=[]; discrepancies=[]
 for i,line in enumerate((SOURCE/'raw.jsonl').open()):
  if i>=n:break
  q=json.loads(line);s=scores[i];g=count(q['S'],q['H']);d=decide(g)
  for key,a,b in [('identity',[q['trial'],q['cohort']],[s['trial'],s['cohort']]),('graph',g,s['graph']),('decision',d,{'hits':s['hits'],'joint':s['joint']})]:
   if not eq(a,b):discrepancies.append({'index':i,'trial':q['trial'],'field':key,'actual':a,'expected':b})
  result.append({k:q[k] for k in ('trial','cohort','language','book')}|{'graph':g,**d,'margins':{name:g[name]-t for name,t in T.items()}})
 return result,discrepancies
def aggregate(rows):
 def quant(xs,p):return sorted(xs)[math.ceil(p*len(xs))-1]
 names=list(T); passes={n:sum(r['hits'][n] is True for r in rows) for n in names};joint=sum(r['joint'] is True for r in rows)
 bands={n:{'q025':quant([r['graph'][n] for r in rows],.025),'median':quant([r['graph'][n] for r in rows],.5),'q975':quant([r['graph'][n] for r in rows],.975)} for n in names}
 pairs=[]
 for a,b in itertools.combinations(names,2):
  # Unknown values are excluded pairwise and separately reported.
  cells=[[sum(r['hits'][a] is x and r['hits'][b] is y for r in rows) for y in (False,True)] for x in (False,True)]
  n00,n01=cells[0];n10,n11=cells[1];den=(n00+n01)*(n10+n11)*(n00+n10)*(n01+n11)
  pairs.append({'floors':[a,b],'rows_false_true_columns_false_true':cells,'excluded_unknown':len(rows)-sum(map(sum,cells)),'phi':(n11*n00-n10*n01)/math.sqrt(den) if den else None})
 leave={n:sum(all(r['hits'][k] is True for k in names if k!=n) for r in rows) for n in names}
 def group(key):
  out={}
  for r in rows:
   v=str(key(r));out.setdefault(v,{'n':0,'joint':0});out[v]['n']+=1;out[v]['joint']+=r['joint'] is True
  for x in out.values():x['rate']=x['joint']/x['n']
  return out
 nested={}
 for size in (8,16):
  counts=[sum(r['joint'] is True for r in rows[i:i+size]) for i in range(0,len(rows),size)]
  nested[str(size)]={'joint_counts':counts,'at_least_k':{str(k):sum(x>=k for x in counts) for k in range(size+1)},'cohorts':len(counts)}
 return {'n':len(rows),'pass_counts':passes,'joint':joint,'bands_nearest_rank':bands,'pairs':pairs,'leave_one_out':leave,'language':group(lambda r:r['language']),'book':group(lambda r:r['book']['id']),'nested':nested,'closure_status':dict(collections.Counter(r['graph']['closure_status'] for r in rows)),'triangle_conflicts':sum(r['graph']['triangle_failures']>0 for r in rows)}
def main():
 mode=sys.argv[1];dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True);start=time.monotonic()
 if mode=='truth':save(dest/'truth.json',truth());print('truth PASS')
 elif mode in ('pilot','main'):
  rows,errors=run(24 if mode=='pilot' else 384);save(dest/(mode+'_rows.json'),rows);save(dest/(mode+'_comparison.json'),{'expected_discrepancies':0,'actual_discrepancies':len(errors),'examples':errors[:20]})
  if errors:print('FLOOR_DEFINITION_MISMATCH',len(errors));sys.exit(2)
  if mode=='main':
   summary=aggregate(rows);save(dest/'summary.json',summary);print(json.dumps({'counts':summary['pass_counts'],'joint':summary['joint']}))
  else:print('pilot PASS',len(rows))
 print('seconds',time.monotonic()-start)
if __name__=='__main__':main()
