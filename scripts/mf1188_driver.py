"""Export a puzzle packet, then exec the directly monitored native solver."""
from mf1188_common import *
def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def rows(v):return str(len(v))+'\n'+''.join(vec(r) for r in v)
if __name__=='__main__':
 x=read(sys.argv[1]);m=x['model'];ct=x['ct'];cr=x.get('crib') or [[-1]*len(r) for r in ct];B=len(ct)
 if x.get('binact'):
  assert m.get('reset',49)==49 and m.get('K',2)==2
  txt=f"{m['n']} {m['A']} {B} 0 {m['P']} {x['seconds']} {x.get('lookahead',2)} {int(x.get('first_death',False))} {int(x.get('enumerate',False))} 0 0\n"
  binary=ROOT/'generated/bk1184/bk1184_solver'
 else:
  txt=f"{m['n']} {m['A']} {B} 0 {m['P']} {x['seconds']} {x.get('lookahead',2)} {int(x.get('first_death',False))} {int(x.get('enumerate',False))} {int(x.get('noninjective_mutant',False))} {int(x.get('hmutant',False))} {m.get('K',2)} {m.get('reset',49)} {int(x.get('mutant',False))} {x.get('resetfault',0)} {x.get('hybrid',0)}\n"+vec(x.get('prior',[]))
  binary=G/('mf1188_probe' if x.get('first_death') and (G/'mf1188_probe').exists() else 'mf1188_solver')
 txt+=rows(ct)+rows(cr)+vec(x.get('sigma',[]))+vec(x.get('h',[]))+vec(m['align'][:B])+''.join(vec(j) for b in m['maps'][:B] for p in b for j in p)
 p=G/'tmp'/(Path(sys.argv[1]).stem+'.txt');p.write_text(txt);os.execv(str(binary),[str(binary),str(p),sys.argv[2]])
