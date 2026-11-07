"""Exec the one-thread exact compiled decoder in the monitored child PID."""
from pw1176_common import *
def emitvec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def emitrows(v):return str(len(v))+'\n'+''.join(emitvec(row) for row in v)
if __name__=='__main__':
 if sys.argv[1]=='build':
  os.execv('/usr/bin/clang++',['clang++','-std=c++17','-O3',str(ROOT/'scripts/pw1176_solver.cpp'),'-o',str(G/'pw1176_solver')])
 if sys.argv[1]=='selftest':os.execv(str(G/'pw1176_solver'),[str(G/'pw1176_solver'),'--selftest',sys.argv[2]])
 spec=read(sys.argv[1]);cfg=spec['config'];ct=spec['ct'];crib=spec.get('crib') or [];crib=[[(-1 if x is None else x) for x in row] for row in crib];key=spec.get('supplied');text0=f"{list(DESIGNS).index(cfg['base'])} {spec.get('seconds',895)} {int(spec.get('first_death',False))}\n"+emitvec(cfg['periods'])+emitvec(cfg['multipliers'])+emitvec(cfg.get('powers',[5]))
 if key:
  from pw1176_wide import legal
  assert legal(cfg,key)
 if spec.get('sigma') is not None:assert sorted(spec['sigma'])==list(range(83))
 text0+=''.join(emitvec(v) for v in cfg.get('body_offsets',[cfg['offsets']]*9))+emitrows(ct)+emitrows(crib)+emitvec(spec.get('sigma') or [])+str(int(key is not None))+'\n'
 if key:text0+=' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key.get('power',5),*key['offsets']]))+'\n'
 p=G/'tmp'/('cpp_'+Path(sys.argv[1]).stem+'.txt');p.write_text(text0);os.execv(str(G/'pw1176_solver'),[str(G/'pw1176_solver'),str(p),str(sys.argv[2])])
