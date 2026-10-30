import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import sys,json,pathlib,hashlib,datetime,time,subprocess,itertools,collections,statistics,random
sys.dont_write_bytecode=True
D=pathlib.Path(__file__).resolve().parent; R=D.parents[1]; G=D/'generated'; START=datetime.datetime.fromisoformat('2026-10-30T08:17:33+00:00')
from second523 import verify

def save(name,obj): (D/name).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); t=(now-START).total_seconds()
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),awake_seconds=t))+'\n')
 assert t<10800
 return t

def win(h):
 i,j,a,b,n=h['i'],h['j'],h['start'],h['other_start'],h['length']
 return (i,j,a,b,n) if i<j else (j,i,b,a,n)
def distinct(a,b):
 for body in set(a[:2]) & set(b[:2]):
  x=a[2+list(a[:2]).index(body)];y=b[2+list(b[:2]).index(body)]
  if max(x,y)<min(x+a[4],y+b[4]):return False
 return True
def bfs(edges):
 adj=[set() for _ in range(83)]
 for a,b in edges:adj[a].add(b);adj[b].add(a)
 unseen=set(range(83));largest=0
 while unseen:
  q=[unseen.pop()]; n=0
  while q:
   x=q.pop(); n+=1
   for y in adj[x]&unseen: unseen.remove(y);q.append(y)
  largest=max(largest,n)
 return largest
def measure(H, flags=None):
 supports=collections.defaultdict(set)
 for h in H:
  for x,y in h['arrows']:supports[tuple(sorted((x,y)))].add(win(h))
 A=set(supports);B={e for e,s in supports.items() if len(s)>1};F={e for e,s in supports.items() if any(distinct(a,b) for a,b in itertools.combinations(s,2))}
 sets={'A':A,'B':B,'F':F}; out={}
 for name,edges in sets.items():
  row={'component':bfs(edges),'edges':len(edges)}
  if flags is not None:
   for flag in ('cross','guaranteed','local_equal'):row[flag]=sum(e in flags[flag] for e in edges)
  out[name]=row
 return out,sets,supports
def oracle(H):
 # Literal window-pair scan, separately expressed interval test and BFS.
 windows={};
 for h in H: windows.setdefault(win(h),set()).update(tuple(sorted(x)) for x in h['arrows'])
 pairs=list(windows.items()); A=set().union(*windows.values()) if windows else set();B=set();F=set()
 for ix,(a,ea) in enumerate(pairs):
  for b,eb in pairs[ix+1:]:
   common=ea&eb
   if not common:continue
   B.update(common); legal=True
   for body in a[:2]:
    if body in b[:2]:
     sa=a[2] if body==a[0] else a[3];sb=b[2] if body==b[0] else b[3]
     if sa<sb+b[4] and sb<sa+a[4]:legal=False;break
   if legal:F.update(common)
 result={'A':A,'B':B,'F':F}; sizes={}
 for typ,es in result.items():
  remaining=set(range(83));best=0
  while remaining:
   frontier={remaining.pop()}; seen=set(frontier)
   while frontier:
    nextset=set()
    for x,y in es:
     if x in frontier and y in remaining:nextset.add(y)
     if y in frontier and x in remaining:nextset.add(x)
    remaining-=nextset;seen|=nextset;frontier=nextset
   best=max(best,len(seen))
  sizes[typ]=best
 return result,sizes

def states(k,pt):
 deck=k['deck'][:] if k['id']=='K0' else [k['D'][g['offset']+p] for j,g in enumerate(k['voices']) for p in g['mul'][k['initial'][j]]]
 out=[]
 for a in pt:out.append(deck);deck=[deck[z] for z in k['actions'][a]]
 return out
def cov(a,b):return dict(zip(a,b))
def classify(q):
 k=q['key'];P=q['pt'];S=q['S'];ss=[states(k,p) for p in P];blocks=[0]*83
 if k['id']!='K0':
  for j,g in enumerate(k['voices']):
   for x in range(g['n']):blocks[k['D'][g['offset']+x]]=j
 flags={x:set() for x in ('cross','guaranteed','local_equal')}; detail=[]
 for h in q['H']:
  i,j,a,b,n=h['i'],h['j'],h['start'],h['other_start'],h['length'];c0=cov(ss[i][a],ss[j][b]);local=set();strict=set()
  for t in range(n):
   x,y=S[i][a+t],S[j][b+t]
   if P[i][a+t]==P[j][b+t]:
    c=cov(ss[i][a+t],ss[j][b+t]);assert c[x]==y;local.add((x,y))
    if c==c0:strict.add((x,y))
  entries=[]
  for x,y in h['arrows']:
   e=tuple(sorted((x,y)));g=c0[x]==y and (x,y) in strict;l=(x,y) in local;c=blocks[x]!=blocks[y]
   assert not (g and c)
   for key,val in [('guaranteed',g),('local_equal',l),('cross',c)]:
    if val:flags[key].add(e)
   entries.append({'x':x,'y':y,'guaranteed':g,'cross_block':c,'equal_input_witness':l})
  detail.append(entries)
 return flags,detail

def rank(d):
 v=[x for x in d if x];w=[2*sum(abs(y)<abs(x) for y in v)+sum(abs(y)==abs(x) for y in v)+1 for x in v];obs=sum(r for x,r in zip(v,w) if x>0);dp={0:1}
 for r in w:
  t=collections.Counter()
  for n,c in dp.items():t[n]+=c;t[n+r]+=c
  dp=t
 count=sum(c for n,c in dp.items() if n>=obs);return {'numerator':count,'denominator':2**len(v),'p':count/2**len(v),'nonzero':len(v),'positive_rank_doubled':obs}
def verdict(control,pilot,main):
 if not control:return 'FAILED_CONTROL'
 if not pilot:return 'NOT_SEPARABLE_AT_PILOT'
 if main is None:return 'MISSING_MAIN'
 return 'FILTER_REPLICATES' if main<=.01 else 'FILTER_NOT_REPLICATED'
def finalizer(control,pilot,rows):
 if rows is None:return {'verdict':verdict(control,pilot,None),'rank':None,'ratio':None}
 diff=[b['F']['component']-a['F']['component'] for a,b in zip(rows[::2],rows[1::2])];den=sum(a['A']['guaranteed'] for a in rows[::2]);num=sum(a['F']['guaranteed'] for a in rows[::2]);rr=rank(diff)
 return {'verdict':verdict(control,pilot,rr['p']),'rank':rr,'ratio':num/den if den else None}

def controls():
 clock('controls_before');pins=json.loads((D/'INPUTS.json').read_text());bad=[]
 for f in pins['files']:
  path=R/f['path'];bad += [f['path']] if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest()!=f['sha256'] else []
 assert not bad,bad
 def h(i,j,a,b,n=10,edge=(0,1)):return {'i':i,'j':j,'start':a,'other_start':b,'length':n,'arrows':[list(edge)]}
 cases={'overlap':[h(0,1,0,0),h(0,1,5,5)],'disjoint':[h(0,1,0,0),h(0,1,10,10)],'shared_overlap':[h(0,1,0,0),h(0,2,5,0)],'different_bodies':[h(0,1,0,0),h(2,3,0,0)],'reverse_duplicate':[h(0,1,0,0),h(1,0,0,0)],'multiple':[h(0,1,0,0),h(0,1,2,2),h(0,1,4,4),h(0,1,14,14)],'loop':[h(0,1,0,0,edge=(2,2))]}
 expected=json.loads((D/'EXPECTED_FIXTURES.json').read_text());results={}
 for name,H in cases.items():
  out,sets,_=measure(H);oracle_sets,sizes=oracle(H)
  for typ in sets:assert sets[typ]==oracle_sets[typ]=={tuple(x) for x in expected['tiny'][name][typ]};assert out[typ]['component']==sizes[typ]
  rel=[dict(z,arrows=[[(7*x+3)%83,(7*y+3)%83] for x,y in z['arrows']]) for z in H]; assert [measure(rel)[0][t]['component'] for t in sets]==[out[t]['component'] for t in sets]
  results[name]=out
 assert bfs(set())==1 and bfs({(2,2)})==1
 for sample in ([0,0],[1,-1,2],[1,1,-2,0],[-3,-3,2,0],[1,2,3,4]):
  vals=[abs(x) for x in sample if x]; r=rank(sample); weights=[2*sum(y<x for y in vals)+sum(y==x for y in vals)+1 for x in vals];observed=sum(w for x,w in zip([x for x in sample if x],weights) if x>0);count=sum(sum(w for b,w in zip(bits,weights) if b)>=observed for bits in itertools.product((0,1),repeat=len(vals)));assert count==r['numerator']
 dummy=lambda n,g:{'F':{'component':n,'guaranteed':g},'A':{'guaranteed':g}}
 assert finalizer(True,True,[dummy(1,0),dummy(2,0)])['ratio'] is None
 assert finalizer(True,True,[dummy(1,1),dummy(2,1)]*8)['verdict']=='FILTER_REPLICATES'
 assert finalizer(True,True,[dummy(2,1),dummy(1,1)]*8)['verdict']=='FILTER_NOT_REPLICATED'
 assert finalizer(True,True,None)['verdict']=='MISSING_MAIN'
 assert finalizer(False,True,None)['verdict']=='FAILED_CONTROL'
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'fixtures585.cjs'),str(G/'fixtures.json')],cwd=R,check=True)
 f=json.loads((G/'fixtures.json').read_text());fixture_results={}
 for name,v in f.items():
  out,sets,_=measure(v['H']);o,sz=oracle(v['H']);assert sets==o and all(out[k]['component']==sz[k] for k in sets)
  exp=expected[name];assert [out[k]['component'] for k in ('A','B','F')]==[exp[k] for k in ('A','B','F')];assert out['A']['edges']==exp['edges_A'] and out['F']['edges']==exp['edges_F'];fixture_results[name]=out
 # Recheck two completed 585 carriers against stored classifications.
 old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/disjoint_passage_support_filter_20261030/generated/main/packets.jsonl'); comparisons=[]
 with old.open() as f:
  for _ in range(2):
   q=json.loads(next(f));chars=verify(q);flags,detail=classify(q);assert all(x==y['edges'] for x,y in zip(detail,q['details']));out,sets,_=measure(q['H'],flags);o,s=oracle(q['H']);assert sets==o and all(out[k]['component']==s[k] for k in sets);comparisons.append({'id':q['id'],'trial':q['trial'],'characters':chars,'result':out})
 save('CONTROLS.json',{'status':'PASS','closure_files_authenticated':len(pins['files']),'tiny':results,'546':fixture_results,'585_comparisons':comparisons,'exact_rank_exhaustive':'PASS','finalizer_branches':'PASS','oracle':'PASS'});clock('controls_checkpoint')

def balanced(base,n):
 # Round-robin over three English and six Finnish books separately.
 groups=[]
 for lang,count,mods in [('en',n//2,range(3)),('fi',n//2,range(3,9))]:
  for i in range(count):
   mod=list(mods)[i%len(mods)]; first=base+(mod-base%9)%9; groups.append(first+9*(i//len(mods)))
 return [x for pair in zip(groups[:n//2],groups[n//2:]) for x in pair]
def generate(stage,base,n,dest, trials=None):
 clock(stage+'_before');dest.mkdir(); trials=trials or balanced(base,n)
 jobs=[dict(id=a,trial=t,stage=stage) for t in trials for a in ('DICE24','K0')];(dest/'jobs.json').write_text(json.dumps(jobs));env=os.environ.copy();env.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(R),EDIT_NAMESPACE='523000000')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker593.cjs'),str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(START.timestamp()+10500)],cwd=R,env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 clock(stage+'_generated');return jobs

def process(dest):
 rows=[];prov=[];chars=0
 for line in (dest/'packets.jsonl').read_text().splitlines():
  q=json.loads(line);chars+=verify(q);flags,detail=classify(q);out,sets,support=measure(q['H'],flags);o,s=oracle(q['H']);assert sets==o and all(out[k]['component']==s[k] for k in sets)
  rows.append(dict(id=q['id'],trial=q['trial'],language=q['language'],book=q['book'],**out));prov.append({'edges':[{'edge':e,'windows':sorted(ws),'retained':[t for t in sets if e in sets[t]],'cross':e in flags['cross'],'guaranteed':e in flags['guaranteed'],'local_equal':e in flags['local_equal']} for e,ws in sorted(support.items())],'classifications':detail})
 (dest/'rows.json').write_text(json.dumps(rows,sort_keys=True));(dest/'provenance.json').write_text(json.dumps(prov,sort_keys=True));return rows,chars

def pilot():
 t=time.monotonic();d=G/'pilot';generate('pilot',593000000,16,d);rows,chars=process(d);r=rank([b['F']['component']-a['F']['component'] for a,b in zip(rows[::2],rows[1::2])]);elapsed=time.monotonic()-t;forecast=elapsed*8;now=clock('pilot_processed');status='NOT_SEPARABLE_AT_PILOT' if r['p']>.05 else 'BUDGET_STOP' if now+forecast+1200>min(5400,10800) else 'PASS'
 save('PILOT_ROWS.json',rows);save('PILOT_GATE.json',{'status':status,'rank':r,'seconds':elapsed,'twice_main_and_full_rebuild_forecast_seconds':forecast,'characters':chars});clock('pilot_checkpoint')
def main():
 assert json.loads((D/'PILOT_GATE.json').read_text())['status']=='PASS';d=G/'main';generate('main',593100000,64,d);rows,chars=process(d);save('MAIN_ROWS.json',rows);save('MAIN_RESULT.json',dict(**finalizer(True,True,rows),characters=chars));clock('main_checkpoint')
if __name__=='__main__':
 {'controls':controls,'pilot':pilot,'main':main}[sys.argv[1]]()
