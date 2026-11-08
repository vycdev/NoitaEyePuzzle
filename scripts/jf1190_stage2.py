"""Sealed exposed ladder and iid flexibility; synthetic only."""
from jf1190_common import *
from jf1190_model import *
from jf1190_sources import source_packet
from jf1190_harness import call
from jf1190_independent import check,replay
from concurrent.futures import ThreadPoolExecutor

def plant(seed,name,tag,lang):
 cfg=config(name);pt,prov=source_packet(lang,seed);key,sig=draw(seed+7000000,cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
 a=dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct,provenance=prov,seed=seed,language=lang);ap=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json';write(ap,a);write(ip,dict(ct=ct));return dict(answer=pin(ap),packet=pin(ip),name=name,seed=seed)
def grade(o,a):
 assert o['status']!='UNSAT','Known legal synthetic plant rejected'
 check(o,a['config'],a['ciphertext']);correct=sum(x==y for row,rr in zip(o.get('plaintext',[]),a['plaintext'])for x,y in zip(row,rr))if o['status']=='SAT'else None
 return dict(status=o['status'],correct=correct,exact=correct==1027,equivalent=o['status']=='SAT',gate_success=correct is not None and correct>=1007,seconds=o.get('seconds'))
def spec(a,rung,ct=None):
 s=dict(config=a['config'],ct=a['ciphertext']if ct is None else ct)
 if rung!='R':s['crib']=[[v if t<int(rung.replace('NH','').replace('C',''))else -1 for t,v in enumerate(row)]for row in a['plaintext']]
 return s

def batch(jobs,seal):
 with ThreadPoolExecutor(max_workers=2)as ex:outs=list(ex.map(lambda j:call(j[0],j[1],j[2]),jobs))
 write(R/seal,dict(outputs=outs,all_sealed_before_grading=True));return outs

def main():
 clock('stage2_development_start');names=read(R/'SELECTION1190.json')['selected'];pp={name:[plant(1190100000+2*k+i,name,f'dev_{name}_{i}','EN'if i==0 else'FI')for i in range(2)]for k,name in enumerate(names)};write(R/'DEV_INPUT_SEAL1190.json',dict(packets=pp,cap=300,rungs=['NH24','C12','R']))
 rows=[];alternatives=[]
 for rung in ('NH24','C12','R'):
  for name in names:
   aa=[read(ROOT/p['answer']['path'])for p in pp[name]];jobs=[(spec(a,rung),300,f'dev_{name}_{rung}_{i}')for i,a in enumerate(aa)];outs=batch(jobs,f'DEV_SEAL_{name}_{rung}1190.json');gs=[grade(o,a)for o,a in zip(outs,aa)];rows.append(dict(name=name,rung=rung,grades=gs,powered=any(g['gate_success']for g in gs)));write(R/'DEVELOPMENT1190.json',dict(rows=rows,criterion='At least1of2>=1007with independent exact re-encryption; fresh ladder must subsequently pass both plants and both matchednulls.'))
   if rung=='C12':
    for i,(o,a,g)in enumerate(zip(outs,aa,gs)):
     if o['status']=='SAT'and g['correct']<1007:
      assert all(o['plaintext'][b][:12]==a['plaintext'][b][:12]for b in range(9));alternatives.append(dict(name=name,status='UNIDENTIFIABLE',plant=i,differences=1027-g['correct'],C12_preserved=True,legal_full_reencryption=True,original_key_is_legal=True,alternative_key=pin(G/f'outputs/dev_{name}_{rung}_{i}.json')))
 flex=[]
 for k,name in enumerate(names):
  jobs=[]
  for i in range(8):
   rng=random.Random(1190615000+k*1000+i);ct=[[rng.randrange(83)for _ in range(n)]for n in L];jobs.append((dict(config=config(name),ct=ct,first_death=True),60,f'flex_{name}_{i}'))
  outs=batch(jobs,f'FLEX_SEAL_{name}1190.json');br=[]
  for j,o in zip(jobs,outs):
   check(o,config(name),j[0]['ct']);lo=1028 if o['status']=='SAT'else o.get('solved_horizon',0)+1;hi=o.get('first_death_cell',1028);br.append([lo,hi])
  lower=statistics.median(x[0]for x in br);upper=statistics.median(x[1]for x in br);label='FLEXIBLE'if lower>=255 else'RIGID'if upper<255 else'UNRESOLVED_CAPPED';flex.append(dict(name=name,intervals=br,median_interval=[lower,upper],status=label,cap_each=60,exact=sum(a==b for a,b in br)));write(R/'FLEXIBILITY1190.json',dict(rows=flex,first_death='one-based body-major;1028means no demonstrated death within1027; CAPPED upper bound1028isuninformative'))
 write(R/'IDENTIFIABILITY1190.json',dict(alternatives=alternatives,status='UNIDENTIFIABLE'if alternatives else'NO_ALTERNATIVE_YET',scope='C12 independent full reencryption witnesses; named plaintext ambiguity includes changed >2% with C12 fixed. Additional blocked search runs if none returned.'))
 write(R/'STAGE2_STATUS1190.json',dict(development=rows,flexibility=flex,packets=pp));clock('stage2_development_complete')
if __name__=='__main__':main()
