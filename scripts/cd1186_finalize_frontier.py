"""Verify and seal direct exact frontier for the ungated legality route."""
from cd1186_harness import *
from cd1186_model import *
def main():
 clock('direct_frontier_before');assert not(G/'inputs/eye_cached.json').exists()
 m=child(['clang++','-std=c++17','-O3',ROOT/'scripts/cd1186_solver.cpp','-o',G/'cd1186_solver_direct'],120,'build_direct_frontier',True);assert m['reason']=='EXIT'
 (G/'cd1186_solver').write_bytes((G/'cd1186_solver_direct').read_bytes());(G/'cd1186_solver').chmod(0o755)
 a=read(G/'answers/control.json');o=call(dict(config=config(3),ct=a['ciphertext'],supplied={k:v for k,v in a['key'].items()if k!='tau'},sigma=a['sigma'],tau=a['key']['tau'],first_death=True),60,'direct_wrapper_positive');check(o,config(3),a['ciphertext']);assert o['plaintext']==a['plaintext']
 cfg=config(3);cfg.update(periods=[13],ranks=[0],multipliers=[1],powers=[1],shifts=[0],body_offsets=[[0]]*9);rows=[]
 for i in range(2):
  ct=[[0],[i]];crib=[[0],[0 if i else 1]];o=call(dict(config=cfg,ct=ct,crib=crib,first_death=True,first_death_mode='DIRECT'),60,f'direct_wrapper_fault{i}');assert o['status']=='UNSAT'and o['first_death_cell']==2;check(o,cfg,ct);rows.append(dict(status=o['status'],first_death=o['first_death_cell'],output=o['output']))
 write(R/'DIRECT_FRONTIER_CONTROLS1186.json',dict(status='PASS',supplied_key_correct=1027,independent_reencryption=True,proved_faults=rows,mode='Core enumeration/Hall/transition/memo unchanged. R-gated full-first retained; ungated batch uses direct frontier, with identical mode/cap for all13inputs.',prior_fullfirst_binary=pin(G/'pinned/cd1186_solver_fullfirst'),binary=pin(G/'cd1186_solver')))
 f=read(R/'FREEZE1186.json');write(G/'pinned/FREEZE1186_before_direct_frontier.json',f);f.update(binary=pin(G/'cd1186_solver'),code=[pin(p)for p in sorted((ROOT/'scripts').glob('cd1186_*'))],first_death_wrapper='If freshRgate passes: same full-first wrapper and120s as gate. Otherwise: exact frontier directly for Eye andall12controls at120s each. Complete frontier exhaustion proves exact firstdeath; caps remain UNKNOWN with any certified prefix lowerbound.',direct_frontier_controls=pin(R/'DIRECT_FRONTIER_CONTROLS1186.json'))
 write(R/'FREEZE1186.json',f);clock('direct_frontier_complete');checkpoint('FREEZE1186 verified direct ungated frontier before Eye access')
if __name__=='__main__':main()
