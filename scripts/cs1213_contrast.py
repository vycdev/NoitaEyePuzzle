"""Four known-legal tail-swap contrasts for each newly admitted design."""
from cs1213_clock import *
from cs1213_null import independent_detect,pattern

def make():
 clock('stage2_legal_contrasts');names=read(R/'ADMISSION1213.json')['retained'];cfg={d['name']:d for d in designs()};rows=[]
 if names:
  x=wave([('build_contrast_detector',['/usr/bin/clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/cs1213_nullnative.cpp'),'-o',str(G/'independent.dylib')],120)],'contrast_detector_build');assert x['build_contrast_detector']['returncode']==0
 for ni,name in enumerate(names):
  c=cfg[name];base=read(G/f'answers/contract_{name}.json');pt=base['plaintext'];key=base['key'];sig=base['sigma'];ct=base['ciphertext'];assert encode(c,key,sig,pt)==ct and replay(c,key,sig,pt)==ct
  hits=independent_detect(ct);fixed=[set(range(49))for _ in L]
  for h in hits:
   for b,s in[(h['i'],h['s']),(h['j'],h['u'])]:fixed[b].update(range(max(0,s-1),min(L[b],s+h['n']+1)))
  inv={};free={b:[t for t in range(49,L[b])if t not in fixed[b]]for b in range(9)}
  for b,row in enumerate(pt):
   v=sum(a in(0,4,8,14,20,24)for a in row[:24])%7
   for t in free[b]:
    w=active(c,b,t,v,key['period']);h=(t-ALIGN[b]+key['offsets'][b]+2*w)%key['period']+key['period']*key['rank'];inv[b,t]={sig[chart(b)[rankperm(h)[(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83]]]:a for a in range(27)}
  for i in range(4):
   seed=1213300000+100*ni+i;rng=random.Random(seed);cc=[r.copy()for r in ct];pp=[r.copy()for r in pt];swaps=0;changes=0
   for z in range(100000):
    b=rng.randrange(9)
    if len(free[b])<2:continue
    t,u=rng.sample(free[b],2);x,y=cc[b][t],cc[b][u]
    if x==y or y not in inv[b,t]or x not in inv[b,u]:continue
    cc[b][t],cc[b][u]=y,x
    if any(cc[b][s]==cc[b][s+1]for s in{t-1,t,u-1,u}if 0<=s<L[b]-1):cc[b][t],cc[b][u]=x,y;continue
    pp[b][t]=inv[b,t][y];pp[b][u]=inv[b,u][x];swaps+=1;changes=sum(a!=b for a,b in zip(sum(cc,[]),sum(ct,[])))
    if changes>=40 and swaps>=30:break
   assert changes>=30 and encode(c,key,sig,pp)==cc and replay(c,key,sig,pp)==cc,(name,i,changes)
   checks=dict(first49=all(a[:49]==b[:49]for a,b in zip(ct,cc)),fixed=all(ct[b][t]==cc[b][t]for b in range(9)for t in fixed[b]),histograms=all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,cc)),isomorphs=all(pattern(cc[h['i']][h['s']:h['t']])==pattern(cc[h['j']][h['u']:h['v']])for h in hits),no_doubles=all(a!=b for r in cc for a,b in zip(r,r[1:])),not_global_rename=pattern(sum(cc,[]))!=pattern(sum(ct,[])))
   assert all(checks.values());tag=f'contrast_{name}_{i}';p=G/f'answers/{tag}.json';write(p,dict(config=c,key=key,sigma=sig,plaintext=pp,ciphertext=cc,seed=seed,source_base=pin(G/f'answers/contract_{name}.json')));rows.append(dict(name=name,index=i,tag=tag,seed=seed,changes=changes,swaps=swaps,checks=checks,answer=pin(p),physical_reencryption=True,known_SAT_witness=True))
 dump('CONTRAST1213',dict(utc=utc(),status='LEGAL_WITNESSES',n=len(rows),rows=rows,limitation='Each design has its own legal synthetic base/key. Locks match Eye-like geometry, not the literal Eye values. Positive contrast draws conditional on legalbase, not an unconditional random-null SAT rate. These contrasts are never reused from the old constant-detent host.',engine_SAT_required_before_recovery=True));clock('stage2_contrasts_complete');checkpoint('stage2 four physically legal tail-swap contrasts per admitted design')
if __name__=='__main__':make()
