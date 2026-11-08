"""Frozen JOINTFIT main criterion and source-only power pilot."""
from jf1190_common import *
from jf1190_model import *
from jf1190_sources import source_packet
from jf1190_profile import statistic,features,encode_profile
import numpy as np
TARGET=[50,3,8,12,16,9,2,28,22,4,29,17]
ORDER=['K','d1-4','d5-8','d9-16','d17-24','d25-36','d37-48','same_side','cross_side','A_A','B_B','A_B']
def mask(ct):return [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK

def protocol():
 designs=[]
 for name in DESIGN_LIST:
  c=config(name);designs.append(dict(name=name,table_entries=c['table_entries'],table_paid_bits=c['table_paid_bits'],mechanical_paid_bits=c['mechanical_paid_bits'],total_paid_bits=c['total_paid_bits'],counting_horizon=c['counting_horizon'],alias_scope=c['alias_scope'],state={'PAIR':'last two letters','RESET':'last two letters; clear both before public cells28,36 in every body','VOWEL':'previous letter and last vowel among aeiouy','SPACE':'previous letter and clipped distance from space','COUNT':'previous letter and cumulative vowel count mod27','WORD':'previous letter and current word initial'}[name[:-1]],clock='phase=(AFbase+tau[context])modP, context absent ->0; emit then update, reset at body start; nontrivial before49'))
 write(R/'JOINTFIT_PROTOCOL1190.json',dict(frozen_before_scoring=True,designs=designs,main_per_class_language=200,source='1186 PG1400/PG11940 segmented tree/mask/copy source; seeds1190600000+class*10000+lang*1000+i',profile_features=ORDER,exposed_target=TARGET,bands='class/language empirical .025/.975 inverted-CDF on200, frozen estimator; joint descriptive not calibrated p-value',joint='Exact ciphertext mask AND all12 packet features within own95% marginal bands AND all12 exposed target features inside the same class/language bands. Target incompatibility makes joint count0. Fork agreement reported separately.',selection='highest minimum EN/FI joint count among nominal counting_horizon>=400; ties fewer total paid bits then name; top2; <10each is JOINT_MISS1190. If unpowered select mask rates alone, retain target incompatibilities.',power='40newENeach T0/M1-6; nearest standardized1186centroids plus mask coordinate; >=32/40correct EACH. Prior marginal range/5.15 scale floor1; mask scale.5.',scope='All designs are outside pure1186M1 and outside binary/three-stepLP; packet/name aliases and measured flexibility remain separate.'))

def power():
 old=read(ROOT/'results/coldecay_1186_20261108/PROFILE_BANDS1186.json')['bands'];cent=[];scale=[]
 for f in ('T0','M1-6'):cent.append(np.array([x['mean'] for x in old[f]['EN']]+[1 if f=='T0'else .03]))
 scale=np.array([max(1,(old['T0']['EN'][j]['q995']-old['T0']['EN'][j]['q005']+old['M1-6']['EN'][j]['q995']-old['M1-6']['EN'][j]['q005'])/10.3)for j in range(12)]+[.5]);rows=[]
 for k,f in enumerate(('T0','M1-6')):
  correct=0;vv=[]
  for i in range(40):
   seed=1190690000+k*1000+i;pt,_=source_packet('EN',seed);ct=encode_profile(pt,f,seed+9000000);v=features(statistic(ct))+[int(mask(ct))];pred=int(sum(((np.array(v)-cent[1])/scale)**2)<sum(((np.array(v)-cent[0])/scale)**2));correct+=pred==k;vv.append(v)
  rows.append(dict(family=f,correct=correct,n=40,mask_pass=sum(v[-1]for v in vv)));write(G/f'outputs/power_{f}.json',vv)
 ok=all(x['correct']>=32 for x in rows);write(R/'POWER1190.json',dict(powered=ok,status='JOINT_POWERED'if ok else'JOINT_UNPOWERED',rows=rows));return ok

def main():
 clock('stage1_start');assert (R/'JOINTFIT_PROTOCOL1190.json').exists();powered=power();allrows=[]
 for fi,name in enumerate(DESIGN_LIST):
  cfg=config(name);rec=dict(name=name,counting_horizon=cfg['counting_horizon'],total_paid_bits=cfg['total_paid_bits'],languages={})
  for li,lang in enumerate(('EN','FI')):
   vv=[];mm=[];forks=[]
   for i in range(200):
    seed=1190600000+10000*fi+1000*li+i;pt,_=source_packet(lang,seed);key,sig=draw(seed+9000000,cfg);ct=encode(cfg,key,sig,pt);vv.append(features(statistic(ct)));mm.append(mask(ct));forks.append(sum(next((t for t,(a,b)in enumerate(zip(ct[x],ct[y]))if a!=b),49)==f for x,y,f in TREE))
   a=np.asarray(vv);lo=np.quantile(a,.025,axis=0,method='inverted_cdf');hi=np.quantile(a,.975,axis=0,method='inverted_cdf');compatible=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((a>=lo)&(a<=hi),axis=1);joint=int((inside&np.array(mm)).sum())if compatible else 0
   rec['languages'][lang]=dict(mask_pass=sum(mm),joint_pass=joint,all_forks_pass=sum(f==36 for f in forks),target_compatible=compatible,target_misses=[ORDER[j]for j in range(12)if not lo[j]<=TARGET[j]<=hi[j]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))),K_mean=float(a[:,0].mean()))
   write(G/f'outputs/main_{name}_{lang}.json',dict(features=vv,mask=mm,forks=forks));print(name,lang,rec['languages'][lang],flush=True)
  allrows.append(rec);write(R/'JOINTFIT1190.json',dict(powered=powered,rows=allrows))
 elig=[r for r in allrows if r['counting_horizon']>=400];metric='joint_pass'if powered else'mask_pass';ranking=sorted(elig,key=lambda r:(-min(r['languages'][l][metric]for l in ('EN','FI')),r['total_paid_bits'],r['name']));chosen=[r['name']for r in ranking[:2]];miss=not any(all(r['languages'][l]['joint_pass']>=10 for l in ('EN','FI'))for r in elig)
 write(R/'SELECTION1190.json',dict(selected=chosen,third=ranking[2]['name'],ranking=[r['name']for r in ranking],criterion=metric,status='JOINT_MISS1190'if miss else'JOINT_HIT1190',all_diagnostics_if_miss=miss,rows=allrows));clock('stage1_complete')
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='--freeze':protocol()
 else:main()
