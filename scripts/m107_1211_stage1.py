"""Frozen-filter ablations and fresh necessity tests; no target fitting."""
from m107_1211_common import *
from m107_1211_models import designs,draw,encode
from m107_1211_serialize import serialize
MODES={'FULL':0,'DROP_A27':1,'DROP_RESET_CONTEXT_EQUALITY':2,'DROP_FIRST49':4,'DROP_ISOMORPH_BORDER':8,'DROP_POST49_CHART_PHASE':16,'DROP_SEVEN_DETENT_CONSTANCY':32,'DROP_AF_SITE_MENU':64}
def data_text(spec,cap,skip=None):
 return serialize(spec,cap)+''.join(str(len(r))+' '+' '.join(map(str,r))+'\n'for r in (skip or [[]for _ in range(9)]))
def prep():
 clock('stage1_start');assert read(R/'SOURCES1211.json')['status']=='VALIDATED'
 src=ROOT/'generated/pfx1209/inputs';names=['Eye_PFXWORD7']+[f'Eye_{d}_parent{i}'for d in('PFXWORD7','PFXCOUNT7')for i in range(4)];packets={n:read(src/(n+'.json'))for n in names}
 # Border/isomorph coordinates are the exact fixed complement of the prior
 # builder's unlocked runs; first49 belongs to its separately ablated lock.
 cert=read(ROOT/'results/pfxsplit_1209_20261108/PARENT_CERT_Eye_PFXWORD7_parent0.json')['certificate'];runs=cert['runs'];skip=[[t for t in range(49,n)if not any(bb==b and s<=t<e for bb,s,e in runs)]for b,n in enumerate(L)]
 write(G/'inputs/core_packets.json',dict(packets=packets,skip_isomorph_border=skip))
 # 200 ordinary host plants plus 200 for each of three new deterministic
 # prefix laws. The latter are random 7-state transition maps, frozen at24.
 cfg=designs(2)[0];controls=[];rows=[]
 for family in range(4):
  c=json.loads(json.dumps(cfg));rng=random.Random(1211010000+family)
  if family:c.update(name=f'RANDOM_DFA_PREFIX_{family}',trans_early=[[rng.randrange(7)for _ in range(27)]for _ in range(7)])
  for i in range(200):
   seed=1211000000+1000*family+i;rng=random.Random(seed);pt=[[rng.randrange(27)for _ in range(n)]for n in L];key,sig=draw(seed+100000,c);ct=encode(c,key,sig,pt)
   for mode in (MODES.values()if family==0 else [0]):
    spec=dict(config=c,ct=ct,supplied=key,sigma=sig);controls.append(str(mode)+'\n'+data_text(spec,30,skip));rows.append(dict(family=family,case=i,mode=mode))
 write(G/'answers/necessity_index.json',rows);(G/'inputs/necessity.txt').write_text(str(len(controls))+'\n'+''.join(controls));write(G/'answers/random_prefix_laws.json',[dict(family=f,seed=1211010000+f,definition='Independent uniform transition table on seven numeric context states; late transitions and resets preserve state.')for f in range(1,4)])
 jobs=[('core_necessity',[str(G/'core'),str(G/'inputs/necessity.txt'),str(G/'outputs/necessity.jsonl'),'-1'],300)]
 for name,spec in packets.items():
  for label,mode in MODES.items():
   tag=name+'_'+label;pp=G/f'inputs/{tag}.txt';pp.write_text(data_text(spec,180,skip));jobs.append((tag,[str(G/'core'),str(pp),str(G/f'outputs/{tag}.json'),str(mode)],185))
 write(G/'inputs/stage1_jobs.json',jobs);dump('ABLATION_PROTOCOL1211',dict(utc=utc(),modes=MODES,packets={n:pin(src/(n+'.json'))for n in names},skipped_isomorph_border=skip,n_host_plants=200,n_random_prefix_each=200,random_laws=3,filter_only=True,full_menu_AF_tuples=6533760,variants_are_relaxations=True,cap_each=180,one_site_menu_relaxation='DROP_AF_SITE_MENU forgets cardinality as well as site membership; passing it is not proof that a legal27site alternative exists.',alphabet_relaxation='DROP_A27 permits arbitrary83letters and hence the full83site universe.'))
 return jobs

def run():
 clock('stage1');m=wave([('build_core',['/usr/bin/clang++','-O3','-std=c++17',str(ROOT/'scripts/m107_1211_core.cpp'),'-o',str(G/'core')],120)],'core_build');assert m['build_core']['returncode']==0
 jobs=prep();resources=wave(jobs,'core_ablations');write(G/'outputs/stage1_resources.json',resources)
 outs=[json.loads(s)for s in(G/'outputs/necessity.jsonl').read_text().splitlines()];idx=read(G/'answers/necessity_index.json');assert len(outs)==len(idx);failed=[a|b for a,b in zip(idx,outs)if b['status']!='SURVIVES'];assert not failed,failed[:1]
 result=[]
 for tag,cmd,cap in jobs[1:]:
  out=read(G/f'outputs/{tag}.json')if(G/f'outputs/{tag}.json').exists()else dict(status='CAPPED');result.append(dict(tag=tag,**out))
 dump('ABLATIONS1211',dict(utc=utc(),rows=result,necessity_tests=len(outs),all_plants_survive=True,full_filter_only_no_DFA=True,resources=pin(G/'outputs/stage1_resources.json')))
 clock('stage1_ablations_complete')
if __name__=='__main__':run()
