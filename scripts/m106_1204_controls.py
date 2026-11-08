"""Exact finite puzzle key sets, physical controls, faults and selector audit."""
from m106_1204_models import *
from m106_1204_engine import *
from m106_1204_selector import freeze as freeze_selector

def main():
 began=time.monotonic();clock('stage3_start');worker_policy('stage3_controls');adm=read(R/'ADMISSION1204_R2.json');names=adm['admitted'];ds={d['name']:d for d in designs()+designs(2)};audits=freeze_selector([ds[n]for n in names]);rows=[]
 for ni,name in enumerate(names):
  cfg=ds[name];ip=G/f'inputs/selftest_{name}.txt';op=G/f'outputs/selftest_{name}.json';fixed=cfg.get('tau_fixed',[])
  ip.write_text(modeltext(cfg)+str(int(bool(fixed)))+'\n'+str(len(fixed))+' '+' '.join(map(str,fixed))+'\n')
  with(G/f'logs/selftest_{name}.log').open('w')as f:m=run([str(G/'m106_1204_selftest'),str(ip),str(op)],180,G/f'logs/selftest_{name}.resource.json',stdout=f)
  if m['reason']!='EXIT':
   rows.append(dict(name=name,status='DROPPED',reason='complete_keyset_control_failure',resource=m));dump('CONTROLS1204',dict(rows=rows));continue
  finite=read(op);assert finite['status']=='PASS'
  rng=random.Random(1204006000+ni);pt=[[rng.randrange(27)for _ in range(n)]for n in L];key,sig=draw(1204007000+ni,cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct;answer=dict(key=key,sigma=sig,plaintext=pt,ciphertext=ct);ap=G/f'answers/control_{name}.json';write(ap,answer)
  spec=dict(config=cfg,ct=ct,supplied=key,tau=key['tau'],sigma=sig);o=call(spec,30,f'fullkey_{name}');g=grade(o,cfg,answer);assert g['correct']==1027,(g,o)
  faults=[]
  for fi,(cc,cr,proof)in enumerate([([[5],[6]],[[0],[0]],'Both bodies reset atBOS, same source letter and same AF key force the same pre-naming site; two different glyphs cannot name one site under a bijection.'),([[5],[5]],[[0],[1]],'Both bodies reset atBOS. Distinct source letters map to distinct AFsites and bijective rank entries, so one glyph cannot have both sites as its inverse naming.')]):
   q=call(dict(config=cfg,ct=cc,crib=cr,supplied=key),15,f'fault_{name}_{fi}');assert q['status']=='UNSAT';faults.append(dict(status='UNSAT',independent_proof=proof))
  mutants=[]
  for j,(b,t)in enumerate([(0,0),(0,23),(1,28),(2,36),(3,49),(8,60)]):
   broken=[r.copy()for r in ct];broken[b][t]=(broken[b][t]+1)%83;q=call(spec|dict(ct=broken,crib=pt),10,f'corrupt_{name}_{j}');assert q['status']=='UNSAT';mutants.append(dict(kind='ciphertext_corruption',body=b,cell=t,status='UNSAT'))
  for kind,bad in [('remove_state',cfg|dict(trans_early=[[cfg['initial']]*27 for _ in range(cfg['S'])],trans_late=[[cfg['initial']]*27 for _ in range(cfg['S'])])),('continue_after23',cfg|dict(trans_late=cfg['trans_early']))]:
   q=call(spec|dict(config=bad,crib=pt),15,f'mutant_{name}_{kind}');assert q['status']=='UNSAT';mutants.append(dict(kind=kind,status='UNSAT',fullkey_and_plaintext_sensitive=True))
  symmetry=dict(status='PASS',complete_normalized_keysets=12,cross49_cases=sum(x['cross49']for x in finite['cases']),all_keys=sum(x['complete_keys']for x in finite['cases']),identity_text_keys=sum(x['identity_text_keys']for x in finite['cases']),other_finite_trace_keys=sum(x['other_finite_trace_keys']for x in finite['cases']),all_keys_classified_and_literal_reencrypted=True,global_reflection_audit=audits[name],selector_members=['identity']if not audits[name]['legal']else['identity','certified_reflection'],scope='All reduced paid AFshift0/1tuples, allowed tau values and all unknown active-letter strings; observed inverse naming maps complete, unused naming completions quotiented. Finite-trace alternatives are reported, never promoted to universal transforms or discarded. S1199scores only globally proved transforms. Full27-letter reflection check rules out the inherited unsupported reflection.')
  rows.append(dict(name=name,status='PASS',finite=finite,fullkey=g,mutants=mutants,faults=faults,symmetry=symmetry,answer_pin=pin(ap),seconds=time.monotonic()-began));dump('CONTROLS1204',dict(utc=utc(),rows=rows,passing=[r['name']for r in rows if r['status']=='PASS'],Eye_bytes_read=False))
 clock('stage3_complete');assert time.monotonic()-began<3000;checkpoint('stage3 exact DFA decoder complete keysets faults mutants and full replay')
if __name__=='__main__':main()
