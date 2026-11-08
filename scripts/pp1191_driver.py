"""Export only a puzzle specification, then replace the monitored child."""
from pp1191_common import *
def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def rows(v):return str(len(v))+'\n'+''.join(vec(r) for r in v)
if __name__=='__main__':
 x=read(sys.argv[1]);engine=x.get('engine','A')
 if engine=='B':os.execv(PY,[PY,str(ROOT/'scripts/pp1191_cpsat.py'),sys.argv[1],sys.argv[2]])
 m=x['model'];ct=x['ct'];cr=x.get('crib') or [[-1]*len(r) for r in ct];B=len(ct)
 base=f"{m['n']} {m['A']} {B} 0 {m['P']} {x['seconds']} {x.get('lookahead',2)} {int(x.get('first_death',False))} {int(x.get('enumerate',False))} 0 0"
 if engine=='BINACT':
  assert m.get('reset',49)==49 and m.get('K',2)==2
  txt=base+'\n';binary=ROOT/'generated/bk1184/bk1184_solver'
 else:
  txt=base+f" {m.get('K',2)} {m.get('reset',49)} 0 0 0"
  if engine in ('A','A0'):txt+=f" {int(engine=='A0')} {x.get('over_a',-1)}"
  txt+='\n'+vec([])
  if engine in ('A','A0'):
   from pp1191_anchors import hints
   txt+=vec(sum(([r['i'],r['s'],r['j'],r['u'],r['n']] for r in hints(ct,m)),[]))
  binary=ROOT/'generated/mf1188/mf1188_probe' if engine=='LPFRONT' else G/'pp1191_solver'
 txt+=rows(ct)+rows(cr)+vec(x.get('sigma',[]))+vec(x.get('h',[]))+vec(m['align'][:B])+''.join(vec(j) for b in m['maps'][:B] for p in b for j in p)
 p=G/'tmp'/(Path(sys.argv[1]).stem+'.txt');p.write_text(txt);os.execv(str(binary),[str(binary),str(p),sys.argv[2]])
