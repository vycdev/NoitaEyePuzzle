"""Frozen column decay profiles and fresh classifier power pilot."""
from cd1186_common import *
from cd1186_sources import source_packet
import numpy as np
BINS=[(1,4),(5,8),(9,16),(17,24),(25,36),(37,48)]
FAMILIES=['T0','M1-2','M1-3','M1-6','DK-1','DK-3','DK-10','RK']
@lru_cache(None)
def design():
 cc,neq=union_geometry(copies=[]);eligible=[]
 for i,j,f in TREE:
  for t in range(f+1,49):
   if cc[i][t]!=cc[j][t]:eligible.append((i,j,t,t-f))
 return eligible

def statistic(rows):
 ks=[0]*6;ns=[0]*6;pair={};side={x:[0,0]for x in ('same_side','cross_side')};sub={x:[0,0]for x in ('A_A','B_B','A_B')};per=[0]*49;den=[0]*49
 for i,j,t,d in design():
  eq=int(rows[i][t]==rows[j][t]);bi=next(k for k,(a,b)in enumerate(BINS)if a<=d<=b);ks[bi]+=eq;ns[bi]+=1;per[t]+=eq;den[t]+=1
  pc=NAMES[i]+'/'+NAMES[j];pair.setdefault(pc,[0,0]);pair[pc][0]+=eq;pair[pc][1]+=1
  s='same_side'if i%2==j%2 else'cross_side';side[s][0]+=eq;side[s][1]+=1
  s='A_A'if j<3 else'B_B'if i>=3 else'A_B';sub[s][0]+=eq;sub[s][1]+=1
 return dict(K=sum(ks),n=sum(ns),bins_K=ks,bins_n=ns,side=side,subtree=sub,body_pair=pair,per_cell_K=per,per_cell_n=den)

def features(x):return [x['K'],*x['bins_K'],*[x['side'][s][0]for s in ('same_side','cross_side')],*[x['subtree'][s][0]for s in ('A_A','B_B','A_B')]]
@lru_cache(None)
def rank(h):
 order=sorted(range(83),key=lambda x:((x+(7*h+5)%83)%83).bit_count()%(1+h%6),) if False else sorted(range(83),key=lambda x:(((x+7*h+5)%83).bit_count()%(1+h%6),(x+7*h+5)%83))
 inv=[0]*83
 for i,x in enumerate(order):inv[x]=i
 return inv

def encode_profile(pt,family,seed):
 rng=random.Random(seed);q=max(max(row)for row in pt)+1
 if family=='T0':return pt # Exact injective-map invariant, independently checked below.
 if family.startswith('M1'):
  r=int(family.split('-')[1]);P=rng.choice([13,17,19,23]);k=rng.randrange(6);u=rng.randrange(1,83);e=rng.choice([x for x in range(1,82)if math.gcd(x,82)==1]);c=rng.randrange(83);tau=[rng.randrange(r)for _ in range(q)];sites=[(u*pow(a+1,e,83)+c)%83 for a in range(q)]
  return [[rank(((t+(tau[row[t-1]]if t else 0))%P)+P*k)[sites[a]]for t,a in enumerate(row)]for row in pt]
 init=list(range(83));rng.shuffle(init);readers=rng.sample(range(83),q)
 if family=='RK':
  actions=[]
  for a in range(q):v=list(range(83));rng.shuffle(v);actions.append(v)
 else:
  s=int(family.split('-')[1]);actions=[[rng.sample(range(83),2)for _ in range(s)]for a in range(q)]
 out=[]
 for row in pt:
  deck=init.copy();rr=[]
  for a in row:
   rr.append(deck[readers[a]])
   if family=='RK':deck=[deck[x]for x in actions[a]]
   else:
    for x,y in actions[a]:deck[x],deck[y]=deck[y],deck[x]
  out.append(rr)
 return out

def band(v):
 a=np.asarray(v);return dict(n=len(a),min=int(a.min()),max=int(a.max()),mean=float(a.mean()),q005=float(np.quantile(a,.005,method='inverted_cdf')),q995=float(np.quantile(a,.995,method='inverted_cdf')))
def summarize(v):
 a=np.asarray(v);return [band(a[:,j])for j in range(a.shape[1])]
def main():
 clock('stage1_before');ep=design();old=read(ROOT/'results/colbeam_1183_20261107/COLUMN_EYE1183.json');assert len(ep)==1471 and sum(old['per_cell_K'])==50 and sum(old['per_cell_n'])==1471
 # Aggregate receipt check cannot reconstruct unreported pair/distance allocation.
 assert [sum(1 for i,j,t,d in ep if t==k)for k in range(49)]==old['per_cell_n']
 write(R/'STATISTIC_CHECK1186.json',dict(eligible=1471,committed_receipt_K=sum(old['per_cell_K']),per_cell_denominators_exact=True,pair_distance_allocation='UNEXAMINED_UNTIL_FREEZE1186',packet_bytes_read=False))
 train={};pilot={};bands={};geometry=None
 for fi,f in enumerate(FAMILIES):
  train[f]={};pilot[f]={};bands[f]={}
  for li,lang in enumerate(('EN','FI')):
   vs=[];ps=[];mismatches=[]
   for z in range(220):
    seed=1186600000+10000*fi+1000*li+(z if z<200 else 500+z-200);pt,_=source_packet(lang,seed);ct=encode_profile(pt,f,seed+9000000);x=statistic(ct);geometry=x;v=features(x)
    (vs if z<200 else ps).append(v)
    mismatches.append(dict(forks=sum(next((t for t,(a,b)in enumerate(zip(ct[i],ct[j]))if a!=b),49)==ff for i,j,ff in TREE),mask=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK))
    if f=='T0' and z<20:
     sig=rngsig(seed);enc=[[sig[(a+17*t)%83]for t,a in enumerate(row)]for row in pt];assert statistic(enc)['K']==x['K']
   train[f][lang]=vs;pilot[f][lang]=ps;bands[f][lang]=summarize(vs)
   write(G/f'outputs/profile_{f}_{lang}.json',dict(features=vs,pilot=ps,structure=mismatches))
   print('PROFILE',f,lang,bands[f][lang][0],flush=True)
 power={}
 for f in FAMILIES[1:4]+['RK']:
  a=np.array(sum(train['T0'].values(),[]));b=np.array(sum(train[f].values(),[]));scale=np.std(np.concatenate([a,b]),axis=0).clip(1);ma=a.mean(0);mb=b.mean(0);scores={}
  for lang in ('EN','FI'):
   t=np.array(pilot['T0'][lang]);u=np.array(pilot[f][lang]);pred=lambda v:((v-mb)**2/scale**2).sum(1)<((v-ma)**2/scale**2).sum(1)
   scores[lang]=dict(T0_correct=int((~pred(t)).sum()),other_correct=int(pred(u).sum()),each_n=20)
  passed=all(s['T0_correct']>=16 and s['other_correct']>=16 for s in scores.values());power[f]=dict(pass80=passed,scores=scores,centroid_T0=ma.tolist(),centroid_other=mb.tolist(),scale=scale.tolist())
 robustness={}
 for ai,(arm,mode,form,langs)in enumerate([('form','A27',True,['EN','FI']),('A26','A26',False,['EN','FI']),('A30','A30',False,['FI'])]):
  robustness[arm]={}
  for li,lang in enumerate(langs):
   v=[features(statistic(source_packet(lang,1186800000+10000*ai+1000*li+i,mode,form)[0]))for i in range(200)];robustness[arm][lang]=summarize(v);write(G/f'outputs/robustness_{arm}_{lang}.json',v)
 powered=all(x['pass80']for x in power.values());write(R/'POWER1186.json',dict(status='POWERED1186'if powered else'POWER_FAIL1186',powered=powered,classifiers=power,required='>=16/20each class per language for every M1-r and RK'))
 write(R/'PROFILE_BANDS1186.json',dict(feature_order=['K']+[f'd{a}-{b}'for a,b in BINS]+['same_side','cross_side','A_A','B_B','A_B'],bands=bands,robustness=robustness,geometry={k:geometry[k]for k in ('n','bins_n','side','subtree')},empirical_band='.005/.995 inverted CDF of200; joint compatibility descriptive only',all_synthetic=True))
 clock('stage1_complete');checkpoint('stage1 frozen synthetic family bands and fresh power pilot')
def rngsig(seed):
 v=list(range(83));random.Random(seed).shuffle(v);return v
if __name__=='__main__':main()
