"""Independent curve certificates, physical replay and strict-null seed replay."""
from m90_1108_stage2 import *

def literal_profile(profile,t):
 if profile=='arc':return[(t+j)%83 for j in range(83)]
 r=list(range(83));random.Random(171711080000+t).shuffle(r)
 return list(range(27))+[s for s in r if s>=27]if t==0 else r

def domain_sets(packet,widths,profile):
 dom=[set(range(83))for _ in range(83)]
 for row in packet:
  for t,g in enumerate(row):dom[g].intersection_update(literal_profile(profile,t)[:widths[t]])
 return dom

def check_Hall(dom,cert):
 glyphs=cert['glyphs'];sites=set().union(*(dom[g]for g in glyphs));assert sites==set(cert['sites'])and len(sites)<len(glyphs)

def literal_null(parent,seed,cert):
 rng=random.Random(seed);rejected=[]
 for attempt in range(cert['attempt']+1):
  child=[r[:]for r in parent]
  for b,s,e in cert['runs']:
   chunks=[parent[b][t:min(t+4,e)]for t in range(s,e,4)];rng.shuffle(chunks);child[b][s:e]=[v for block in chunks for v in block]
  reason='boundary_double'if any(a==b for row in child for a,b in zip(row,row[1:]))else'rename_or_unchanged'if pattern(sum(parent,[]))==pattern(sum(child,[]))else'too_few_changes'if sum(a!=b for a,b in zip(sum(parent,[]),sum(child,[])))<30 else None
  if reason:rejected.append(dict(attempt=attempt,reason=reason));continue
  assert attempt==cert['attempt']and rejected==cert['rejections'];break
 else:raise AssertionError('Noacceptednullatrecordedattempt')
 assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,child))
 assert all(child[b][t]==parent[b][t]for b,positions in enumerate(cert['fixed_positions'])for t in positions)
 assert all(lcp(child[i],child[j])==f for i,j,f in TREE)
 assert[a==b for a,b in zip(child[0][:49],child[1][:49])]==MASK
 assert all(v for v in cert['checks'].values())
 return child

def main():
 clock('stage5_seed_replay_before');families=read(R/'FREEZE1108.json')['families'];chars=0;plants=0;checks=[]
 for fi,fam in enumerate(FAMILIES):
  for case in range(2):
   old=read(G/f'controls_{fam}_{case}.json');new=synthetic(model(fam,case*7),1108210000+fi*100+case);assert new==old
   assert independent_physical(old['model'],old['plaintext'],old['naming'])==old['ciphertext'];chars+=sum(L);plants+=1
 for i in range(4):
  old=read(G/f'curve_plant{i}.json');new=synthetic(model('LACED_SHUTTLE',i),1108100000+i);assert new==old;assert independent_physical(old['model'],old['plaintext'],old['naming'])==old['ciphertext'];chars+=sum(L);plants+=1
 import m90_1108_stage2 as metric_source
 metric_source.init_metrics();screen=read(G/'screens.json')['rows'];screenchecks=0;copy_pairs=0
 for fi,fam in enumerate(FAMILIES):
  for k in range(16):
   m=model(fam,k);r=next(q for q in screen if q['family']==fam and q['key']==k)
   for i in range(2):
    x=synthetic(m,1108220000+fi*10000+k*10+i);ct=independent_physical(m,x['plaintext'],x['naming']);assert ct==x['ciphertext'];assert metric_source.invariant_facts(ct,0)==r['invariants'][i];screenchecks+=1;plants+=1;chars+=sum(L)
    for b,s,c,t,n in COPIES:
     assert x['plaintext'][b][s:s+n]==x['plaintext'][c][t:t+n]
     arrows={};inverse={}
     for y,z in zip(ct[b][s:s+n],ct[c][t:t+n]):
      assert arrows.get(y,z)==z and inverse.get(z,y)==y;arrows[y]=z;inverse[z]=y
     copy_pairs+=1
 eye=read(G/'Eye.json')['ciphertext'];nullchecks=[]
 for i in range(4):
  cert=read(G/f'Eye_null{i}_certificate.json');child=literal_null(eye,1108300000+i,cert);assert child==read(G/f'Eye_null{i}.json')['ciphertext'];nullchecks.append(dict(seed=1108300000+i,changes=cert['changes'],literal_replay=True))
 # Recheckthealreadysealed1107nullsusedonlyforStage1curves.
 for i in range(4):
  cert=read(ROOT/f'generated/df1107/Eye_null{i}_certificate.json');child=literal_null(eye,1107300000+i,cert);assert child==read(G/f'curve_null{i}.json')['ciphertext'];nullchecks.append(dict(seed=1107300000+i,changes=cert['changes'],literal_replay=True))
 for fi,fam in enumerate(families):
  x=read(G/f'price_{fam}.json');seed=1108230000+FAMILIES.index(fam);m=next(m for m in read(G/'frozen_members.json')if m['family']==fam);assert synthetic(m,seed)==x['plant'];assert independent_physical(m,x['plant']['plaintext'],x['plant']['naming'])==x['plant']['ciphertext'];chars+=sum(L);plants+=1;child=literal_null(x['plant']['ciphertext'],1108231000+FAMILIES.index(fam),x['null_certificate']);assert child==x['null'];nullchecks.append(dict(seed=1108231000+FAMILIES.index(fam),literal_replay=True))
 packets={'Eye':eye}
 for i in range(4):packets['null'+str(i)]=read(G/f'curve_null{i}.json')['ciphertext'];packets['plant'+str(i)]=read(G/f'curve_plant{i}.json')['ciphertext']
 curvechecks=[]
 for r in read(G/'curves_full.json')['rows']:
  packet=packets[r['packet']];w=r['widths'];assert len(w)==max(L)and all(27<=x<=83 for x in w)and all(x<=y for x,y in zip(w,w[1:]));dom=domain_sets(packet,w,r['profile']);mate=r['final_matching'];assert sorted(mate)==list(range(83))and all(mate[g]in dom[g]for g in range(83))
  jumps={c['clock']:c for c in r['lexicographic_minimality_certificates']}
  for t,x in enumerate(w):
   if x>(w[t-1]if t else 27):
    c=jumps[t];trial=w[:t]+[x-1]+[83]*(len(w)-t-1);check_Hall(domain_sets(packet,trial,r['profile']),c['previous_width_fails'])
  v=r['minimum_integer_linear_rate'];dom2=domain_sets(packet,[min(83,27+v*t)for t in range(len(w))],r['profile']);assert naive_match(dom2,83)['status']=='OPEN'
  if v:check_Hall(domain_sets(packet,[min(83,27+(v-1)*t)for t in range(len(w))],r['profile']),r['preceding_linear_rate_certificate'])
  curvechecks.append(dict(packet=r['packet'],profile=r['profile'],jumps=len(jumps),final_bijection=True,all_preceding_width_certificates=True,minimum_linear_rate=v))
 write(R/'SEED_REPLAY1108.json',dict(status='PASS',synthetic_plants_regenerated=plants,independent_reencrypted_characters=chars,screen_packets=screenchecks,copied_rank_passages=copy_pairs,null_seed_replays=nullchecks,raw_Eye_reads=0,fresh_Eye_legality_calls=0))
 write(R/'CURVE_RECHECK1108.json',dict(status='PASS',curves=len(curvechecks),rows=curvechecks,implementation='Independentliteralprofileorders,sets,bijectionandHallsubsetchecks; no productioncurveoptimizerimported.'))
 clock('stage5_seed_replay_complete',plants=plants,characters=chars,curves=len(curvechecks));checkpoint('stage5 replay all synthetic seeds nulls and exact curve certificates')
if __name__=='__main__':main()
