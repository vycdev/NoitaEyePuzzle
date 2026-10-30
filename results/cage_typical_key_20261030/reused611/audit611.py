"""Independent slow passage/floor/occupancy recount and empty report rebuild."""
from common599 import *
import collections,itertools,math
import study599 as T
from second599 import verify
from run611 import export

def slow_detect(S):
 cuts=[]
 for i,a in enumerate(S):
  vals=[0]
  for b in S[:i]:
   d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   vals.append(d)
  cuts.append(max(vals))
 out=[]
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j]
   for off in range(1-len(a),len(b)):
    lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(a),len(b)-off)
    if hi-lo<24:continue
    previous=-1
    for start in range(lo,hi):
     f={};rev={};end=start;eq=0
     while end<hi:
      x,y=a[end],b[end+off]
      if (x in f and f[x]!=y) or(y in rev and rev[y]!=x):break
      f[x]=y;rev[y]=x;eq+=x==y;end+=1
     length=end-start
     if end!=previous and length>=24 and 4*eq<=length and length-len(f)>=3:
      out.append(dict(i=i,j=j,start=start,end=end,other_start=start+off,other_end=end+off,offset=off,length=length,strength=length-len(f),distinct=len(f),literal_equalities=eq,arrows=[list(x) for x in sorted(f.items())]))
     previous=end
 return out

def slow_floors(S,H):
 AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 isae=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
 maps=[dict(h['arrows']) for h in H];nc=0;offsets=collections.defaultdict(set);edges=[]
 for i,h in enumerate(H):
  f=maps[i];offsets[h['i'],h['j']].add(h['offset'])
  for j in range(i):
   if isae(h) and isae(H[j]):continue
   g=maps[j]
   for x in range(83):
    if x in f and x in g and g[x] in f and f[x] in g:nc+=f[g[x]]!=g[f[x]]
  edges.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{y:x for x,y in f.items()},2*i+1)])
 adj=collections.defaultdict(list)
 for e in edges:adj[e[0]].append(e)
 best=bad=0
 for e in edges:
  a,b,s,t,d,f,code=e
  for z in adj[b]:
   if z[1]==a:continue
   for q in adj[z[1]]:
    if q[1]!=a or d+z[4]+q[4]:continue
    left=max(s,z[2]-d,q[2]-d-z[4]);right=min(t,z[3]-d,q[3]-d-z[4])
    labels=set(S[a][left:right]) if left<right else set()
    failures=sum(q[5][z[5][f[x]]]!=x for x in labels);bad+=failures
    if not failures:best=max(best,len(labels))
 # Iterative simple-cycle enumeration; root is least vertex and orientation counted once.
 closures=0;nodes=0
 for root in range(9):
  stack=[]
  for e in reversed(adj[root]):
   if e[1]>root:stack.append((e[1],frozenset((root,e[1])),e[4],e[2],e[3],e[6],e[6],1))
  while stack and closures<69:
   at,seen,d,lo,hi,first,last,depth=stack.pop();nodes+=1
   more=[]
   for e in adj[at]:
    if e[6]==(last^1):continue
    left=max(lo,e[2]-d);right=min(hi,e[3]-d)
    if left>=right:continue
    if e[1]==root:
     if depth+1<=8 and d+e[4]==0 and first<(e[6]^1):closures+=1
     if closures>=69:break
    elif depth+1<8 and e[1]>root and e[1] not in seen:more.append((e[1],seen|{e[1]},d+e[4],left,right,first,e[6],depth+1))
   stack.extend(reversed(more))
  if closures>=69:break
 r=dict(passages=len(H),extras=sum(not isae(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=closures,closure_status='AT_LEAST' if closures>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
 r['hits']={f:r[f]>=v and not(f=='triangle_agreements' and bad) for f,v in T.FLOORS.items()};r['joint']=all(r['hits'].values());return r

def slow_lags(S):
 hits=[0]*64;opp=[0]*64
 for i in range(9):
  for j in range(i):
   a,b=S[i],S[j];d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   if not 0<d<min(len(a),len(b)):continue
   for pos in range(d+1,min(len(a),len(b),d+65)):
    k=pos-d-1;opp[k]+=1;hits[k]+=a[pos]==b[pos]
 return hits,opp

def main():
 clock('validation_before');checkseal('FREEZE.json');checkseal('MAIN_FREEZE.json')
 receipt=[];totalchars=0;replaydir=G/'replay';replaydir.mkdir(exist_ok=False)
 for stage in ('physical','pilot','main'):
  src=G/stage/'packets.jsonl';jobs=G/stage/'jobs.json';dst=replaydir/(stage+'.jsonl')
  node('worker599.cjs',jobs,dst,START.timestamp()+CAP-RESERVE,timeout=clock('replay_'+stage+'_before'))
  assert src.read_bytes()==dst.read_bytes();qs=T.rows(dst);by={(q['trial'],q['id']):q for q in qs};chars=0
  for q in qs:
   if q['control']:T.S.null_verify(q,by[q['trial'],q['parent_id']])
   else:chars+=verify(q)
  totalchars+=chars;receipt.append(dict(stage=stage,packets=len(qs),independent_roundtrip_characters=chars,replay=pin(dst)));clock('replay_'+stage+'_checkpoint')
 qs=T.rows(G/'main/packets.jsonl');ss=T.rows(G/'main/scores.jsonl');by={(r['id'],r['trial']):r for r in ss}
 # First two complete groups include at least16 original/null blocks and every encoder.
 trials=list(dict.fromkeys(q['trial'] for q in qs))[:2];sample=[q for q in qs if q['trial'] in trials];assert len(sample)>=16
 audits=[]
 for i,q in enumerate(sample):
  H=slow_detect(q['S']);assert H==q['H'];r=slow_floors(q['S'],H);saved=by[q['id'],q['trial']]
  for k,v in r.items():assert saved[k]==v,(q['id'],k,saved[k],v)
  lag,opp=slow_lags(q['S']);assert saved['lag_counts']==lag and saved['opportunities']==opp
  for name,(a,b) in zip(T.BINS,((0,4),(4,8),(8,16),(16,32),(32,64))):assert saved['occupancy_'+name]==sum(lag[a:b])/sum(opp[a:b])
  audits.append(dict(id=q['id'],trial=q['trial'],passages=len(H),floor_hits=r['hits'],joint=r['joint']))
  clock('slow_recount_'+str(i+1))
 # Empty rebuild from saved score rows; compare every saved table and full aggregate JSON.
 rebuilt=[]
 for stage in ('pilot','main'):
  n=16 if stage=='pilot' else json.loads((D/'MAIN_SIZE_FREEZE.json').read_text())['n'];rows=T.rows(G/stage/'scores.jsonl')
  paths=[D/(stage.upper()+x) for x in ('_TABLE.md','_LANGUAGE_TABLES.md','_SUMMARY.json','_LANGUAGES.json','_FEATURES.csv')]
  expected={p:p.read_bytes() for p in paths}
  for p in paths:p.unlink()
  z=export(stage,rows,n)
  for p in paths:assert p.read_bytes()==expected[p],str(p)
  assert T.table(json.loads(json.dumps(z,sort_keys=True)))==(D/(stage.upper()+'_TABLE.md')).read_text();rebuilt.append(stage)
 gate=json.loads((D/'PILOT_GATE.json').read_text());cells=gate['selection']['kept'];z=json.loads((D/'MAIN_SUMMARY.json').read_text())
 if cells:
  v=T.finish(ss,z,cells);v['pilot_kills']=gate['selection']['kills'];assert v==json.loads((D/'VERDICT.json').read_text())
 assert T.guard_report(ss)==json.loads((D/'GUARD_VERDICT.json').read_text());assert T.structural_contrasts(ss,cells)==json.loads((D/'STRUCTURAL_CONTRASTS.json').read_text())
 save('REPLAY.json',dict(status='PASS',cohorts=receipt,roundtrip_characters=totalchars,slow_recount_blocks=len(audits),slow_recount_passages=sum(a['passages'] for a in audits),audits=audits,empty_tables_rebuilt=rebuilt,all_verdicts_rebuilt=True,scope='All supplied-key originals independently physically re-encrypted and decoded; all null constraints checked; every saved cohort deterministically byte-replayed; independent slow detector/iterative graph/lag recount on first2main groups including every encoder/null. Shared source priors remain.'))
 clock('validation_checkpoint')
if __name__=='__main__':main()
