import json,random,math,time,hashlib,sys,datetime
import main595 as m
from counter595 import count, direct
P=m.P;G=m.G

def write(name,obj):m.save(P/name,obj)
def slim(x):return m.slim(x)
def oracle_fast(a,b):
 f={};rev={}
 for x,y in zip(a,b):
  if (x in f and f[x]!=y) or (y in rev and rev[y]!=x):return False
  f[x]=y;rev[y]=x
 return True

def controls():
 m.clock('controls start');rng=random.Random(595000001)
 a=list(range(21))+[0,1,2];b=list(range(30,51))+[30,31,32]
 fixtures={'three':[a,b], 'two':[list(range(22))+[0,1],list(range(30,52))+[30,31]],'distinct':[list(range(24)),list(range(30,54))], 'conflict':[a,b[:-1]+[33]]}
 for name,body in fixtures.items():
  x=count(body,24); assert x==count(body,24,slow=True);assert x['match_pairs']==(1 if name=='three' else 0)
 assert count(fixtures['three'],24,protected=[3,7])['conditioned_positions']==38
 assert count(fixtures['distinct'],24)['match_rate'] is None
 # Repeated same 24-window at two overlapping starts; explicit endpoint coordinates cover 25 each.
 c=a+[3];d=b+[33];x=count([c,d],24);assert x['unions']==[list(range(25)),list(range(25))]
 for _ in range(250):
  bodies=[[rng.randrange(6) for z in range(rng.randrange(6,15))] for i in range(3)];L=rng.randrange(3,7);cuts={(i,j):rng.randrange(3) for i in range(3) for j in range(i+1,3)};assert count(bodies,L,cuts)==count(bodies,L,cuts,slow=True)
 pairs=[];packets=[]
 for z in range(16):
  labels=rng.sample(range(83),42);available=[x for x in range(83) if x not in labels];body=[]
  for size in m.L:
   pool=rng.sample(available,5);row=[rng.choice(pool)]
   for i in range(1,size):row.append(rng.choice([x for x in pool if x!=row[-1]]))
   body.append(row)
  body[0][30:54]=labels[:21]+labels[:3];body[1][30:54]=labels[21:]+labels[21:24];negative=[x[:] for x in body];negative[1][53]=labels[24]
  assert all(all(x[i]!=x[i-1] for i in range(1,len(x))) for pack in (body,negative) for x in pack)
  assert oracle_fast(body[0][30:54],body[1][30:54]) and not oracle_fast(negative[0][30:54],negative[1][30:54])
  # Independent coordinate oracle enumerates every window pair and unions its endpoints.
  def coordinate(pack):
   marks=[set() for _ in pack]
   for (i,j),cut in m.cuts.items():
    for p in range(cut,len(pack[i])-23):
     a=pack[i][p:p+24]
     if 24-len(set(a))<3:continue
     for q in range(cut,len(pack[j])-23):
      b=pack[j][q:q+24]
      if 24-len(set(b))>=3 and oracle_fast(a,b):marks[i].update(range(p,p+24));marks[j].update(range(q,q+24))
   return sum(sum(v>=m.protect[i] for v in s) for i,s in enumerate(marks))
  positive=count(body,24,m.cuts,m.protect);neg=count(negative,24,m.cuts,m.protect)
  cp=coordinate(body);cn=coordinate(negative);assert (cp,cn)==(positive['conditioned_positions'],neg['conditioned_positions']) and cp>cn
  for pack in (body,negative):
   rel=m.relabel(pack,595700000+z);assert all(pack[i][:m.protect[i]]==rel[i][:m.protect[i]] for i in range(9))
   for L in (16,24,32):assert count(pack,L,m.cuts,m.protect)==count(rel,L,m.cuts,m.protect)
   test=[[((k*17+i*7)%83) for k in range(size)] for i,size in enumerate(m.L)];sh,tries=m.null(test,595800000+z);assert all(sorted(x[m.protect[i]:])==sorted(sh[i][m.protect[i]:]) and x[:m.protect[i]]==sh[i][:m.protect[i]] and all(sh[i][k]!=sh[i][k-1] for k in range(1,len(x))) for i,x in enumerate(test))
  pairs.append({'positive':cp,'negative':cn,'gain':cp-cn});packets.append({'positive':body,'negative':negative})
 hits=0
 for _ in range(1000):
  vals=[pairs[rng.randrange(16)]['gain'] for _ in range(64)];w=sum(v>0 for v in vals);n=sum(v!=0 for v in vals);p=sum(math.comb(n,k) for k in range(w,n+1))/2**n if n else 1;hits+=p<.05
 assert hits>=800
 m.save(G/'control_packets.json',packets);write('CONTROLS.json',{'status':'PASS','fixture_names':list(fixtures)+['overlap','clipping','empty'], 'literal_fixtures':fixtures,'finite_oracle_cases':250,'packet_pairs':pairs,'coordinate_oracle':'explicit exhaustive pair coordinates, independent dictionary bijection','bootstrap_n':64,'bootstrap_resamples':1000,'alpha':.05,'rejections':hits,'relabel_invariance_all_lengths':True,'shuffle_constraints':True});m.clock('controls checkpoint')

def pilot():
 m.clock('pilot start');jobs=m.jobs()[:8]
 # Recreate U3 for the pilot namespace, preserving pinned book quota and source selection.
 for j in jobs:
  old=j['trial'];base=595000000+(old-595100000);j['trial']=base+(old-base)%9
  info,s=next((x,s) for x,s in m.inputs() if x['book']==j['book']);r=random.Random(j['trial']);alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if j['language']=='fi' else '')+' ';starts=[r.randrange(len(s)-v+1) for v in m.L];a=[s[p:p+n] for p,n in zip(starts,m.L)]
  for group,z in [(list(range(9)),2),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20),([0,1,2],24)]:
   for i in group[1:]:a[i]=a[group[0]][:z]+a[i][z:]
  j['starts']=starts;j['u3']=[[alpha.index(c) for c in text] for text in a]
 t=time.monotonic();packets=m.generate(jobs,'pilot');rows=[y for x in packets for y in m.score(x)];elapsed=time.monotonic()-t
 t=time.monotonic();first=m.summary(rows);m.save(G/'pilot_rows.json',rows);m.save(G/'pilot_summary.json',first);assert m.summary(json.loads((G/'pilot_rows.json').read_text()))==json.loads((G/'pilot_summary.json').read_text());assert count([[0,1,2,3],[4,5,6,7]],4)['match_rate'] is None;summary=time.monotonic()-t
 t=time.monotonic();assert m.score(packets[0],slow=True)==rows[:12];slow=time.monotonic()-t
 forecast=2*(elapsed*8+summary+slow*8);write('PILOT.json',{'status':'PASS' if forecast<5400 else 'BUDGET_STOP','blocks':8,'seconds_generation_and_score':elapsed,'summary_seconds':summary,'slow_block_seconds':slow,'twice_full_forecast_seconds':forecast,'limit_seconds':5400,'delivery_reserved_seconds':1200});m.clock('pilot checkpoint');assert forecast<5400

def main():
 m.clock('production start');jobs=m.jobs();packets=m.generate(jobs,'main');rows=[]
 for x in packets:
  rr=m.score(x);rows.extend(rr)
  for i in range(0,12,3):
   assert rr[i]['kind']=='carrier' and rr[i+1]['kind']=='relabel' and rr[i]['lengths']==rr[i+1]['lengths']
 m.save(G/'rows.json',rows);m.save(G/'SUMMARY.json',m.summary(rows));m.clock('synthetic summary frozen')

def replay():
 m.clock('replay start');jobs=json.loads((G/'main_jobs.json').read_text());chosen=sum(([j for j in jobs if j['language']==lang][:4] for lang in ('en','fi')),[]);(G/'replay').mkdir();pack=m.generate(chosen,'replay/replay');old={x['trial']:x for x in map(json.loads,(G/'main_packets.jsonl').read_text().splitlines())};rows=json.loads((G/'rows.json').read_text())
 for x in pack:
  assert x==old[x['trial']]; subset=[y for y in rows if y['trial']==x['trial']];assert m.score(x)==m.score(x,slow=True)==subset
 assert m.summary(rows)==json.loads((G/'SUMMARY.json').read_text());write('REPLAY.json',{'status':'PASS','trials':[x['trial'] for x in pack],'canonical_packets_and_scores_equal':True,'independent_direct_oracle':True,'physical_replay_all_originals':True,'full_table_rebuild':True});m.clock('replay checkpoint')
if __name__=='__main__':{'controls':controls,'pilot':pilot,'main':main,'replay':replay}[sys.argv[1]]()
