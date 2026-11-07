"""Frozen same-cell coincidence statistic, with geometry-matched controls."""
from cb1183_common import *
from cb1183_sources import source_packet
from cb1183_reference import encrypt,public_charts
from cb1183_tmodels import key_draw
import numpy as np
from functools import lru_cache
@lru_cache(None)
def design():
 cc,neq=union_geometry(copies=[]);neq=set(tuple(sorted(x))for x in neq)
 eligible=[];forced=[]
 for i,j,f in TREE:
  for t in range(f+1,49):
   if cc[i][t]==cc[j][t]:continue
   eligible.append((i,j,t))
   if tuple(sorted((cc[i][t],cc[j][t])))in neq:forced.append((i,j,t))
 return cc,neq,eligible,forced
def statistic(rows):
 _,_,ep,forced=design();ks=[0]*49;ns=[0]*49
 for i,j,t in ep:ks[t]+=int(rows[i][t]==rows[j][t]);ns[t]+=1
 return dict(K=sum(ks),pair_cells=sum(ns),rate=sum(ks)/sum(ns),per_cell_K=ks,per_cell_n=ns,forced_different_pair_cells=len(forced))
def random_packet(seed,q=83):
 cc,neq,_,_=design();rng=random.Random(seed);adj=collections.defaultdict(set)
 for x,y in neq:adj[x].add(y);adj[y].add(x)
 vals={}
 for row in cc:
  for c in row:
   if c not in vals:
    ban={vals[v]for v in adj[c]if v in vals};allowed=[a for a in range(q)if a not in ban];assert allowed
    vals[c]=rng.choice(allowed)
 return [[vals[c]for c in row]for row in cc]
def band(v):
 return dict(n=len(v),min=min(v),max=max(v),mean=float(np.mean(v)),q005=float(np.quantile(v,.005,method='inverted_cdf')),q995=float(np.quantile(v,.995,method='inverted_cdf')),q025=float(np.quantile(v,.025,method='inverted_cdf')),q975=float(np.quantile(v,.975,method='inverted_cdf')))
def overlap(a,b):
 ca=collections.Counter(a);cb=collections.Counter(b)
 return sum(min(ca[k]/len(a),cb[k]/len(b))for k in ca.keys()|cb.keys())
def protocol():
 cc,neq,ep,forced=design()
 write(R/'COLUMN_PROTOCOL1183.json',dict(statistic='K counts equal glyphs over body pairs i<j and cells t=0..48 with t>first_fork(i,j), excluding pairs joined by transitive public equality blocks at that cell. Fork cells themselves are excluded; forced-different E1/W1 mask positions remain in denominator.',pair_cells=len(ep),eligible_digest=digest(ep),forced_different_pair_cells=len(forced),replicates_per_arm=200,pilot_replicates_per_arm=100,pilot_rule='Empirical exact-K histogram overlap EN vs uniform83 <.05, and encrypted EN K identical to letter K. Separate seeds for pilot and main.',seeds=dict(pilotEN=[1183600000,1183600099],pilotRandom=[1183601000,1183601099],mainEN=[1183602000,1183602199],mainFI=[1183603000,1183603199],mainRandom=[1183604000,1183604199],bootstrap=1183605000),source_law='cb1183_sources.source_packet: independent word-boundary corpus suffix at each fork, literal imposed shared prefix and E1/W1 mask; no K conditioning. Segmented sources, no continuous-natural-message claim.',pilot_failure='COLUMN_UNPOWERED; retain descriptive bands, no LOW/HIGH exclusion label.',classification='If powered: COLUMN_LOW below both empirical .005 quantiles; COLUMN_HIGH above both .995 quantiles; otherwise COMPATIBLE. Ties compatible. Freeze bands before Eye packet access.',interval='95% percentile cluster bootstrap over clock cells with their full pair multiplicity; descriptive conditional sampling interval, not binomial independent-pair confidence. 20000 replicates. Effective uniform alphabet interval computed from rate CI with geometry forced-zero correction; report minimum integer q, also respecting maximum column class count. Does not assert independent letters.',scope='Statistical incompatibility with declared EN/FI A27 source priors for common text-blind injective per-cell maps. Not a logical exclusion of all language or plaintext-dependent clocks.',Eye_evaluation='Only after FREEZE1183 pushed; compute once from cached packet SHA. Public skeleton exposure only before freeze.'))
def main():
 from cb1183_harness import checkpoint
 clock('stage1_before');protocol()
 pen=[];pr=[];eq=[]
 for i in range(100):
  pt,prov=source_packet('EN',1183600000+i);k=statistic(pt)['K'];pen.append(k)
  rng=random.Random(1183600000+i);sigma=list(range(83));rng.shuffle(sigma)
  ct=encrypt(pt,key_draw('TOFFOLI19',1183600000+i),sigma,public_charts());eq.append(statistic(ct)['K']==k)
  pr.append(statistic(random_packet(1183601000+i))['K'])
 powered=overlap(pen,pr)<.05 and all(eq)
 write(R/'COLUMN_PILOT1183.json',dict(powered=powered,label='COLUMN_POWERED'if powered else'COLUMN_UNPOWERED',overlap=overlap(pen,pr),English=band(pen),uniform83=band(pr),encryption_equal=sum(eq),encryption_trials=len(eq)))
 arms={}
 for lang,base in [('EN',1183602000),('FI',1183603000),('uniform83',1183604000)]:
  v=[]
  for i in range(200):
   pt= random_packet(base+i)if lang=='uniform83'else source_packet(lang,base+i)[0];v.append(statistic(pt)['K'])
  arms[lang]=v
 write(G/'outputs/column_samples.json',dict(pilotEN=pen,pilotRandom=pr,arms=arms))
 write(R/'COLUMNCARD1183.json',dict(Eye='DEFERRED_UNTIL_FREEZE1183',powered=powered,pair_cells=len(design()[2]),bands={k:band(v)for k,v in arms.items()},pilot=pin(R/'COLUMN_PILOT1183.json'),samples=pin(G/'outputs/column_samples.json'),protocol=pin(R/'COLUMN_PROTOCOL1183.json')))
 clock('stage1_complete');checkpoint('stage1 frozen synthetic column bands and pilot')
def evaluate(ct):
 assert not(R/'COLUMN_EYE1183.json').exists(),'single Eye statistic evaluation'
 x=statistic(ct);c=read(R/'COLUMNCARD1183.json');en=c['bands']['EN'];fi=c['bands']['FI']
 verdict='COLUMN_UNPOWERED'if not c['powered']else'COLUMN_LOW'if x['K']<min(en['q005'],fi['q005'])else'COLUMN_HIGH'if x['K']>max(en['q995'],fi['q995'])else'COMPATIBLE'
 rng=np.random.default_rng(1183605000);ix=rng.integers(0,49,(20000,49));num=np.array(x['per_cell_K'])[ix].sum(1);den=np.array(x['per_cell_n'])[ix].sum(1);lo,hi=map(float,np.quantile(num/den,[.025,.975]));factor=(x['pair_cells']-x['forced_different_pair_cells'])/x['pair_cells'];qmin=math.ceil(factor/hi)if hi else None;qmax=math.floor(factor/lo)if lo else None
 maxclasses=max(len(set(row[t]for row in ct))for t in range(49));qmin=max(qmin or 0,maxclasses)
 if x['K']==0:qmin=read(R/'UNIFORM_ZERO_AUX1183.json')['minimum_uniform_alphabet95'];qmax=None
 x.update(pair_cells_including_forced_forks=x['pair_cells']+len(TREE),rate_including_forced_forks=x['K']/(x['pair_cells']+len(TREE)),fork_convention='Primary t>fork. Including t=f adds36 forced-zero pair-cells, changes no K or frozen K band.',verdict=verdict,cluster_bootstrap95=[lo,hi],effective_uniform_alphabet_min=qmin,effective_uniform_alphabet_max=qmax,max_observed_column_classes=maxclasses,bands=c['bands'],geometry_factor=factor,scope=read(R/'COLUMN_PROTOCOL1183.json')['scope'],not_logical_language_exclusion=True)
 write(R/'COLUMN_EYE1183.json',x);return x
if __name__=='__main__':main()
