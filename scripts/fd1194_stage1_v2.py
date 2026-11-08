"""Pre-scoring census freeze and unchanged JOINTFIT1190 decisions."""
from fd1194_model import *
from fd1194_sources import source_packet
from fd1194_profile import statistic,features
import numpy as np
TARGET=[50,3,8,12,16,9,2,28,22,4,29,17]
ORDER=['K','d1-4','d5-8','d9-16','d17-24','d25-36','d37-48','same_side','cross_side','A_A','B_B','A_B']

def freeze():
 clock('stage1_design_freeze')
 write(R/'DESIGN_FREEZE1194_V2.json',dict(designs=designs(),model=pin('scripts/fd1194_model.py'),source=pin('scripts/fd1194_sources.py'),profile=pin('scripts/fd1194_profile.py'),scoring=pin('scripts/fd1194_stage1_v2.py'),old_rule=pin('results/jointfit_1190_20261108/JOINTFIT_PROTOCOL1190.json'),frozen_before_scoring=True,packets_each_language=200,target=TARGET,features=ORDER,criterion='Unchanged1190: own empirical .025/.975 inverted-CDF marginal bands, all12 target features inside; count packets inside all12 bands AND exact E1/W1 first49 mask.',selection='Top2 by descending minimum bilingual joint count, then total mask count, then fewer total paid bits, then name. Nonzero bilingual is admission; if none top2 DIAGNOSTIC.',counting='Drop horizon<300 as RIGID_BY_COUNTING; naming83! plus all27 injective readers drawn from B public coordinates and C reusable K-valued action slots. Public classes a mod C. No per-packet unused-slot discount.',framing='Emit from shared hidden injective readers, then right-compose ordered public action h[class[a]]. Reset naming each body. F24 makes no moves after cells0..23; emit cell24 from unchanged deck, then move.',seed_rule='1194600000+design_index*10000+language_index*1000+i; keys use1194800000+design_index*10000+language_index*1000+i.',flexibility='One iid83-glyph string of1027cells, global one-based first death. Probe49 at120s batch cap; skip census unless SAT. Then8strings,120s each, probe254 then exact bisection; FLEXIBLE median certified death lower>=255. A capped point never proves UNSAT.',aliases='Source-rank renaming inside each public class preserves the ciphertext when readers are permuted accordingly; it changes named plaintext and is NOT a key-encoding gauge. Paid count is legal encodings, a conservative first-moment bound. The common coordinate centralizer is trivial: every commutant of +1 is a rotation; the nonzero distinguished transposition fixes only rotation0. Subkeys using one action can have additional observational aliases, not quotiented.'))

def main():
 clock('stage1_scoring_start');f=read(R/'DESIGN_FREEZE1194_V2.json');assert f['model']==pin('scripts/fd1194_model.py');rows=[]
 for di,m in enumerate(f['designs']):
  r=dict(name=m['name'],total_paid_bits=m['total_paid_bits'],mechanism_bits=m['mechanism_bits'],counting_horizon=m['counting_horizon'],languages={})
  if m['counting_horizon']<300:r['status']='RIGID_BY_COUNTING';rows.append(r);continue
  for li,lang in enumerate(('EN','FI')):
   vv=[];mm=[]
   for i in range(200):
    seed=1194600000+di*10000+li*1000+i;pt,_=source_packet(lang,seed);key=draw(m,1194800000+di*10000+li*1000+i);prefix=[r[:49]for r in pt];ct=encode(m,key,prefix)
    if i==0:assert independent(m,key,prefix)==ct
    vv.append(features(statistic(ct)));mm.append([a==b for a,b in zip(ct[0],ct[1])]==MASK)
   a=np.asarray(vv);lo=np.quantile(a,.025,axis=0,method='inverted_cdf');hi=np.quantile(a,.975,axis=0,method='inverted_cdf');compatible=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);joint=int((inside&np.array(mm)).sum())if compatible else 0
   r['languages'][lang]=dict(mask=sum(mm),joint=joint,target_compatible=compatible,target_misses=[ORDER[j]for j in range(12)if not lo[j]<=TARGET[j]<=hi[j]],bands=[list(x)for x in zip(lo.tolist(),hi.tolist())],K_mean=float(a[:,0].mean()))
   write(G/f'outputs/census_v2_{m["name"]}_{lang}.json',dict(features=vv,mask=mm));print(m['name'],lang,r['languages'][lang],flush=True)
  r['status']='ADMITTED'if min(z['joint']for z in r['languages'].values())>0 else'JOINT_MISS';rows.append(r);write(R/'JOINTFIT1194_V2.json',dict(rows=rows))
 eligible=[r for r in rows if r['languages']];rank=sorted(eligible,key=lambda r:(-min(z['joint']for z in r['languages'].values()),-sum(z['mask']for z in r['languages'].values()),r['total_paid_bits'],r['name']))
 anypass=any(r['status']=='ADMITTED'for r in rows);chosen=[r['name']for r in rank[:2]]
 write(R/'SELECTION1194_V2.json',dict(selected=chosen,ranking=[r['name']for r in rank],status='JOINT_HIT'if anypass else'DIAGNOSTIC',nonzero_bilingual=sum(r['status']=='ADMITTED'for r in rows),designs=len(rows),rows=rows));clock('stage1_complete')
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='--freeze':freeze()
 else:main()
