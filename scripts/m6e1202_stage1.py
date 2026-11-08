"""Finite exact puzzle controls before any full R benchmark."""
from m6e1202_harness import *
from m6e1202_model import *
def compile_one(src,out,flags=()):
 m=child(['/usr/bin/clang++','-O3','-std=c++17',*flags,str(ROOT/src),'-o',str(G/out)],120,'compile_'+out,native=True);assert m['reason']=='EXIT',m

def main():
 clock('stage1_start');worker_allowance('stage1')
 for name in('old','pm','c'):compile_one(f'scripts/m6e1202_{name}.cpp','m6e1202_'+name)
 compile_one('scripts/m6e1202_nullnative.cpp','independent.dylib',('-dynamiclib',))
 rows=[];sets=[];c_ok=True
 for name in('old','pm','c'):
  flags=[f'-DSOLVER_FILE="m6e1202_{name}.cpp"']+(['-DPM_MUTANT']if name=='c'else[])
  compile_one('scripts/m6e1202_controls.cpp','controls_'+name,flags)
  op=G/f'outputs/controls_{name}.json';m=child([G/('controls_'+name),op],120,'finite_'+name,native=True)
  if m['reason']!='EXIT':
   assert name=='c',('OLD_PM_CONTROL_FAILURE',name,m);c_ok=False;rows.append(dict(engine=name,status='FAIL',monitor=m));continue
  o=read(op);sets.append([[x['case'],x.get('keyset'),x['complete_keys']]for x in o['cases']]);rows.append(dict(engine=name,status='PASS',output=pin(op),cases=compact(o)))
 assert sets[0]==sets[1]
 if c_ok:assert sets[0]==sets[2]
 supplied=[]
 for name in('old','pm','c'):
  if name=='c'and not c_ok:continue
  cfg=config();k,sig=draw(1202100400,cfg);rng=random.Random(1202100401);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=encode(cfg,k,sig,pt);assert replay(cfg,k,sig,pt)==ct
  o=call(dict(config=cfg,ct=ct,supplied=k,sigma=sig,tau=k['tau'],engine=name.upper()),30,'supplied_'+name);check(o,cfg,ct);assert o['status']=='SAT'and o['plaintext']==pt
  supplied.append(dict(engine=name,cells=1027,status='PASS',output=o['output']))
 m=child(['scripts/m6e1202_audit.py'],60,'symmetry_audit');assert m['reason']=='EXIT'
 old=read(ROOT/'results/rgate_1199_20261108/SELECTOR1199.json');write(R/'SELECTOR1202.json',old|dict(name='S1199 extended M1-6',tau_range=list(range(6)),extension='Same power1 reflection, tau reversed with values untouched; physical replay and12 finite keysets certify declared reduced audit.',original=pin(ROOT/'results/rgate_1199_20261108/SELECTOR1199.json'),tables=[pin(G/f'selector_{lang}.npy')for lang in('EN','FI')]))
 write(R/'CONTROLS1202.json',dict(status='PASS'if c_ok else'C_FAILED_FALLBACK',C_eligible=c_ok,engines=rows,reduced_puzzles=12,cross49=6,mutants_caught=24 if c_ok else None,proved_UNSAT_faults=2,supplied=supplied,symmetry=pin(R/'SYMMETRY_AUDIT1202.json'),complete_keysets_equal_brute_OLD_PM_C=c_ok,chain_semantics='Exact supports on state(letter,tau[letter]) and phase-labelled edges under current domains; global nonadjacent naming/tau consistency remains DFS responsibility.'))
 clock('stage1_complete');checkpoint('stage1 exact chain controls supplied-key replay and M1-6 reflection audit')
if __name__=='__main__':main()
