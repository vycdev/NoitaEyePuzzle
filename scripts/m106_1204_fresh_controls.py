"""Exact controls for newly admitted replacement-source clock; no Eye calls."""
from m106_1204_models import *
from m106_1204_engine import call,modeltext
from m106_1204_supervisor import run

def main():
 clock('replacement_decoder_controls_start');worker_policy('replacement_decoder_controls');names=read(R/'REPLACEMENT_ADMISSION1204.json')['carried'];allcfg={d['name']:d for d in designs()+designs(2)};old=read(R/'CONTROLS1204.json');folder=G/'fresh_selector';folder.mkdir(exist_ok=False);write(folder/'SOURCES1204.json',read(R/'SOURCES1204_V2.json'))
 import m106_1204_selector as selector
 selector.R=folder;selector.G=folder;selector.dump=lambda n,x:write(folder/(n+'.json'),x);audits=selector.freeze([allcfg[n]for n in names]);dump('SELECTOR1204_V2',read(folder/'SELECTOR1204.json')|dict(replacement_sources=pin(R/'SOURCES1204_V2.json'),original_selector_preserved=True))
 dump('REPLACEMENT_CONTROL_FREEZE1204',dict(utc=utc(),names=names,solver=pin(G/'m106_1204_solver'),selftest=pin(G/'m106_1204_selftest'),selector=pin(R/'SELECTOR1204_V2.json'),caps=dict(selftest=180,fullkey=30,fault=15,mutant=15),tests='Same12 complete reduced key sets, six crossing49; independent literal ranks, two proved BOS UNSAT faults, six ciphertext corruptions, two state mutants, injectivity mutant,1027-key-only replay. Unchanged original controls may carry over by exact model equality.',no_Eye_calls=True,no_gate_credit=True));checkpoint('replacement decoder controls frozen with replacement selector')
 rows=[]
 for ni,name in enumerate(names):
  cfg=allcfg[name]
  if name in old['passing']:
   assert cfg==next(d for d in read(R/'DESIGNS1204_R2.json')['designs']if d['name']==name);rows.append(dict(name=name,status='PASS_REUSED_UNCHANGED_MODEL',original=pin(R/'CONTROLS1204.json'),reflection_audit=audits[name],selector_members=['identity'],reason='Full-A27 reflection remains invalid. Changing calibration cannot change selection from the singleton identity orbit.'));continue
  ip=G/f'inputs/v2_selftest_{name}.txt';op=G/f'outputs/v2_selftest_{name}.json';fixed=cfg.get('tau_fixed',[]);ip.write_text(modeltext(cfg)+str(int(bool(fixed)))+'\n'+str(len(fixed))+' '+' '.join(map(str,fixed))+'\n')
  with(G/f'logs/v2_selftest_{name}.log').open('w')as f:resource=run([str(G/'m106_1204_selftest'),str(ip),str(op)],180,G/f'logs/v2_selftest_{name}.resource.json',stdout=f)
  assert resource['reason']=='EXIT';finite=read(op);assert finite['status']=='PASS'
  seed=1204796000+ni*100;rng=random.Random(seed);pt=[[rng.randrange(27)for _ in range(n)]for n in L];key,sigma=draw(seed+9000000,cfg);ct=encode(cfg,key,sigma,pt);assert replay(cfg,key,sigma,pt)==ct;answer=dict(key=key,sigma=sigma,plaintext=pt,ciphertext=ct);ap=G/f'answers/v2_control_{name}.json';write(ap,answer);spec=dict(config=cfg,ct=ct,supplied=key,tau=key['tau'],sigma=sigma);o=call(spec,30,f'v2_fullkey_{name}');q,selected=selector.select(o,cfg,ct);g=grade(q,cfg,answer);assert g['correct']==1027
  faults=[]
  for fi,(cc,cr,proof)in enumerate([([[5],[6]],[[0],[0]],'Identical BOS plaintext/key maps to one site, which cannot have two glyph names.'),([[5],[5]],[[0],[1]],'Distinct BOS letters map to distinct sites, which cannot share a glyph under a permutation.')]):
   out=call(dict(config=cfg,ct=cc,crib=cr,supplied=key),15,f'v2_fault_{name}_{fi}');assert out['status']=='UNSAT';faults.append(dict(status='UNSAT',independent_proof=proof))
  mutants=[]
  for j,(b,t)in enumerate([(0,0),(0,23),(1,28),(2,36),(3,49),(8,60)]):
   broken=[r.copy()for r in ct];broken[b][t]=(broken[b][t]+1)%83;out=call(spec|dict(ct=broken,crib=pt),15,f'v2_corrupt_{name}_{j}');assert out['status']=='UNSAT';mutants.append(dict(kind='ciphertext_corruption',body=b,cell=t,status='UNSAT'))
  for kind,bad in [('remove_state',cfg|dict(trans_early=[[cfg['initial']]*27 for _ in range(cfg['S'])],trans_late=[[cfg['initial']]*27 for _ in range(cfg['S'])])),('continue_after23',cfg|dict(trans_late=cfg['trans_early']))]:
   out=call(spec|dict(config=bad,crib=pt),15,f'v2_mutant_{name}_{kind}');assert out['status']=='UNSAT';mutants.append(dict(kind=kind,status='UNSAT'))
  rows.append(dict(name=name,status='PASS',finite=finite,fullkey=g,fullkey_selection=selected,answer_pin=pin(ap),faults=faults,mutants=mutants,reflection_audit=audits[name],selector_members=['identity']if not audits[name]['legal']else['identity','certified_reflection']))
 dump('CONTROLS1204_V2',dict(utc=utc(),status='PASS',rows=rows,passing=names,no_new_R_pilot=True,no_gate_credit=True,no_new_Eye_call=True));clock('replacement_decoder_controls_complete');checkpoint('replacement PFXWORD7 exact keysets faults mutants and physical replay')

if __name__=='__main__':main()
