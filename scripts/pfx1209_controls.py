"""Fresh independent finite enumeration and supplied-key puzzle controls."""
from pfx1209_models import *
from pfx1209_engine import build,wave,calls,modeltext
def main():
 clock('stage2_controls_start');build(['solver','selftest']);cfgs={x['name']:x for x in designs(2)};rows=[]
 jobs=[]
 for name in ('PFXWORD7','PFXCOUNT7'):
  cfg=cfgs[name];fixed=cfg['tau_fixed'];ip=G/f'inputs/selftest_{name}.txt';op=G/f'outputs/selftest_{name}.json';ip.write_text(modeltext(cfg)+'1\n'+str(len(fixed))+' '+' '.join(map(str,fixed))+'\n');jobs.append(('finite_'+name,[str(G/'pfx1209_selftest'),str(ip),str(op)],180))
 resources=wave(jobs,'finite_controls')
 assert all(x['returncode']==0 for x in resources.values()),resources
 for ni,name in enumerate(('PFXWORD7','PFXCOUNT7')):
  cfg=cfgs[name];finite=read(G/f'outputs/selftest_{name}.json');rng=random.Random(1209001000+ni);pt=[[rng.randrange(27)for _ in range(n)]for n in L];key,sigma=draw(1209002000+ni,cfg);ct=encode(cfg,key,sigma,pt);assert replay(cfg,key,sigma,pt)==ct
  ans=dict(key=key,sigma=sigma,plaintext=pt,ciphertext=ct);write(G/f'answers/control_{name}.json',ans);spec=dict(config=cfg,ct=ct,supplied=key,tau=key['tau'],sigma=sigma)
  entries=[('fullkey_'+name,spec,30)];checks=['fullkey']
  for fi,(cc,cr)in enumerate([([[5],[6]],[[0],[0]]),([[5],[5]],[[0],[1]])]):entries.append((f'fault_{name}_{fi}',dict(config=cfg,ct=cc,crib=cr,supplied=key),15));checks.append('fault')
  for j,(b,t)in enumerate([(0,0),(0,23),(1,28),(2,36),(3,49),(8,60)]):
   cc=[r.copy()for r in ct];cc[b][t]=(cc[b][t]+1)%83;entries.append((f'corrupt_{name}_{j}',spec|dict(ct=cc,crib=pt),15));checks.append('corrupt')
  for kind,bad in [('remove_state',cfg|dict(trans_early=[[cfg['initial']]*27 for _ in range(cfg['S'])],trans_late=[[cfg['initial']]*27 for _ in range(cfg['S'])])),('continue_after23',cfg|dict(trans_late=cfg['trans_early']))]:entries.append((f'mutant_{name}_{kind}',spec|dict(config=bad,crib=pt),15));checks.append('mutant')
  outs=calls(entries,'physical_controls_'+name)
  full=grade(outs[0],cfg,ans,30);assert full['correct']==1027 and full['exact_reencryption'],full
  assert all(o['status']=='UNSAT'for o in outs[1:]),[(k,o['status'])for k,o in zip(checks,outs)]
  rows.append(dict(name=name,finite=finite,fullkey=full,checks=[dict(tag=e[0],kind=k,status=o['status'],seconds=o['seconds'])for e,k,o in zip(entries,checks,outs)],BOS_proofs=['Identical reset letter and shared key must have the same glyph.','Distinct reset letters have distinct AF sites and distinct names.']))
  dump('CONTROLS1209',dict(utc=utc(),status='PASS',rows=rows,no_Eye_access=True))
 clock('stage2_controls_complete');checkpoint('stage2 sound acceleration and independent controls')
if __name__=='__main__':
 try:main()
 except Exception as e:
  dump('FAILED_CONTROL1209',dict(utc=utc(),error=repr(e)));raise
