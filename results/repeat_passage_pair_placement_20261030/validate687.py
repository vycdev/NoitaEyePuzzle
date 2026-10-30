import os
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import pathlib,sys,json,time,collections,subprocess,datetime,re
from placement687 import *
sys.path.insert(0,str(BASE/'reused611'))
# Only canonical discovery and independently implemented physical codec are shared.
from audit611 import slow_detect
from second599 import verify
EX={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def rebuilt_corner(s,h):
 isextra=lambda z:(z['i'],z['j'],z['start'],z['other_start'],z['length']) not in EX
 maps=[dict(z['arrows']) for z in h];nc=0
 for i,f in enumerate(maps):
  for j,g in enumerate(maps[:i]):
   if not isextra(h[i]) and not isextra(h[j]):continue
   nc+=sum(f[g[x]]!=g[f[x]] for x in f.keys()&g.keys() if g[x] in f and f[x] in g)
 arcs=[]
 for n,z in enumerate(h):
  f=maps[n];arcs.append((z['i'],z['j'],z['start'],z['end'],z['offset'],f,2*n));arcs.append((z['j'],z['i'],z['other_start'],z['other_end'],-z['offset'],{v:k for k,v in f.items()},2*n+1))
 adj=collections.defaultdict(list)
 for edge in arcs:adj[edge[0]].append(edge)
 best=bad=0
 for a in arcs:
  for b in adj[a[1]]:
   if b[1]==a[0]:continue
   for c in adj[b[1]]:
    if c[1]!=a[0] or a[4]+b[4]+c[4]!=0:continue
    lo=max(a[2],b[2]-a[4],c[2]-a[4]-b[4]);hi=min(a[3],b[3]-a[4],c[3]-a[4]-b[4]);labels=set(s[a[0]][lo:hi]) if lo<hi else set()
    errors=sum(c[5][b[5][a[5][x]]]!=x for x in labels);bad+=errors
    if not errors:best=max(best,len(labels))
 closures=0
 for root in range(9):
  stack=[(e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1) for e in reversed(adj[root]) if e[1]>root]
  while stack and closures<69:
   node,seen,offset,lo,hi,first,last,depth=stack.pop(); new=[]
   for e in adj[node]:
    if e[6]==(last^1):continue
    left=max(lo,e[2]-offset);right=min(hi,e[3]-offset)
    if left>=right:continue
    if e[1]==root:
     if depth+1<=8 and offset+e[4]==0 and first<(e[6]^1):closures+=1
     if closures>=69:break
    elif depth+1<8 and e[1]>root and e[1] not in seen:new.append((e[1],seen|{e[1]},offset+e[4],left,right,first,e[6],depth+1))
   stack.extend(reversed(new))
  if closures>=69:break
 hits=[0]*64;opp=[0]*64
 for i in range(9):
  for j in range(i):
   a,b=s[i],s[j];d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   if not 0<d<min(len(a),len(b)):continue
   for pos in range(d+1,min(len(a),len(b),d+65)):
    k=pos-d-1;opp[k]+=1;hits[k]+=a[pos]==b[pos]
 floors=(len(h)>=18,sum(isextra(z) for z in h)>=13,closures>=69,nc>=119,best>=25 and bad==0)
 return dict(floors=floors,S2=sum(hits[:32]),occ1=sum(hits[:4])/sum(opp[:4]),occ2=sum(hits[4:8])/sum(opp[4:8]),corner=all(floors) and 45<=sum(hits[:32])<=95 and sum(hits[:4])/sum(opp[:4])<=6/144 and sum(hits[4:8])/sum(opp[4:8])>=8/144)
def main():
 clock('validation_before');jobs=load(BASE/'generated/main/jobs.json');rr={(r['id'],r['trial']):r for r in rows(BASE/'generated/main/rows.jsonl')};full=[t for t in dict.fromkeys(q['trial'] for q in jobs) if (t,'R_4_3') in rr];chosen=[];langs=collections.Counter();books=set()
 for t in full:
  r=rr['K0',t];lang=r['language'];book=r['book']['id']
  if book not in books:chosen.append(t);langs[lang]+=1;books.add(book)
  if len(books)==9:break
 for t in full:
  lang=rr['K0',t]['language']
  if t not in chosen and langs[lang]<8:chosen.append(t);langs[lang]+=1
  if len(chosen)==16:break
 assert len(chosen)==16 and len(books)==9 and langs=={'en':8,'fi':8}
 packets=[]
 for line in open(BASE/'generated/main/packets.jsonl'):
  m=re.search(r'\"trial\":(\d+)',line);assert m
  if int(m.group(1)) in chosen:packets.append(json.loads(line))
  if len(packets)==80:break
 assert len(packets)==80
 timings=collections.Counter();audits=[]
 for p in packets:
  t=time.monotonic();h=slow_detect(p['S']);timings['independent_discovery']+=time.monotonic()-t;assert h==p['H'];assert direct(h)==alternate(h)==direct(p['H'])
  t=time.monotonic();physical=verify(p);timings['physical']+=time.monotonic()-t
  t=time.monotonic();corner=rebuilt_corner(p['S'],h);timings['corner']+=time.monotonic()-t;r=rr[p['id'],p['trial']];assert corner['corner']==r['group_corner'],(p['trial'],p['id'],corner,r['group_corner']);assert corner['S2']==r['S2'] and corner['occ1']==r['occupancy_1_4'] and corner['occ2']==r['occupancy_5_8']
  audits.append(dict(trial=p['trial'],id=p['id'],language=p['language'],book=p['book']['id'],characters=physical,corner=corner))
 clock('validation_replay_before');replay=[];counts=collections.Counter()
 for t in chosen:
  lang=rr['K0',t]['language']
  if counts[lang]<4:replay.append(t);counts[lang]+=1
 owned=G/'seed_replay';owned.mkdir(exist_ok=False);subjobs=[q for q in jobs if q['trial'] in replay];save(owned/'jobs.json',subjobs)
 env=os.environ.copy();env.update(EDIT_NAMESPACE='661000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G),XDG_CACHE_HOME=str(G))
 st=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'worker661.cjs'),str(owned/'jobs.json'),str(owned/'packets.jsonl'),str(datetime.datetime.fromisoformat('2026-10-30T14:19:32+00:00').timestamp())],env=env,check=True,timeout=600);timings['regeneration']=time.monotonic()-st
 regenerated=list(rows(owned/'packets.jsonl'));original=[p for p in packets if p['trial'] in replay];assert regenerated==original and all(direct(p['H'])==alternate(p['H']) for p in regenerated)
 save(D/'VALIDATION.json',dict(status='PASS',blocks=chosen,books=sorted(books),packets=audits,regenerated_blocks=replay,regenerated_packets=len(regenerated),full_objects_and_pair_tables_equal=True,seconds=dict(timings),disclosure='Shared authenticated slow canonical discovery and independent physical codec; independently written pair and corner counters.'))
 clock('validation_checkpoint')
if __name__=='__main__':main()
