"""Exec replaces the supervised child; no unmonitored solver grandchild."""
from bk1184_common import *
def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def rows(v):return str(len(v))+'\n'+''.join(vec(r) for r in v)
if __name__=='__main__':
 if sys.argv[1]=='build':os.execv('/usr/bin/clang++',['clang++','-std=c++17','-O3',str(ROOT/'scripts/bk1184_solver.cpp'),'-o',str(G/'bk1184_solver')])
 x=read(sys.argv[1]);m=x['model'];ct=x['ct'];cr=x.get('crib') or [[-1]*len(r) for r in ct];B=len(ct)
 if x.get('legacy_lp'):
  txt=f"{x['seconds']} 0 13 0 1 5 "+' '.join(['0']*9)+'\n'+vec([1,2])+rows(ct)+rows(cr)+vec([])+'0\n';p=G/'tmp'/('legacy_'+Path(sys.argv[1]).stem+'.txt');p.write_text(txt);binary=ROOT/'generated/lp1180/lp1180_solver';os.execv(str(binary),[str(binary),str(p),sys.argv[2]])
 txt=f"{m['n']} {m['A']} {B} {m['kind']} {m.get('P',1)} {x['seconds']} {x.get('lookahead',2)} {int(x.get('first_death',False))} {int(x.get('enumerate',False))} {int(x.get('mutant',False))} {int(x.get('hmutant',False))}\n"+rows(ct)+rows(cr)+vec(x.get('sigma',[]))+vec(x.get('h',[]))
 if m['kind']:txt+=vec(m['bank'])+vec(m['actions'][0])+vec(m['actions'][1])
 else:txt+=vec(m['align'][:B])+''.join(vec(j) for b in m['maps'][:B] for p in b for j in p)
 p=G/'tmp'/(Path(sys.argv[1]).stem+'.txt');p.write_text(txt);binary=G/('bk1184_solver_guard' if x.get('guard_engine') else 'bk1184_solver');os.execv(str(binary),[str(binary),str(p),sys.argv[2]])
