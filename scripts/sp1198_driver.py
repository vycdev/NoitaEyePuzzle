"""Only the frozen puzzle specification is exported into the timed solver child."""
from sp1198_common import *
def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def rows(v):return str(len(v))+'\n'+''.join(vec(r) for r in v)
def coordinate_order(m):
 order=read(ROOT/'results/namefirst_1192_20261108/NAMING_RULE1192.json')['letter_order'];aa=[a for a in order if a<m['A']];out=[]
 for j in range(m['P']):
  for a in aa:
   x=m['maps'][0][0][j][a]
   if x not in out:out.append(x)
 out.extend(x for x in range(m['n']) if x not in out);assert sorted(out)==list(range(m['n']));return out
if __name__=='__main__':
 x=read(sys.argv[1]);engine=x.get('engine','A');m=x['model'];ct=x['ct'];cr=x.get('crib') or [[-1]*len(r) for r in ct];B=len(ct)
 base=f"{m['n']} {m['A']} {B} 0 {m['P']} {x['seconds']} {x.get('lookahead',2)} 0 {int(x.get('enumerate',False))} 0 0 {m.get('K',2)} {m.get('reset',49)} 0 0 0 0 -1"
 if engine=='N':
  txt=base+f" 1 {int(x.get('reverse_order',False))}\n"+vec(coordinate_order(m))+vec([]);binary=active_binary()
 else:
  assert engine=='A';txt=base+'\n'+vec([]);binary=ROOT/'generated/pp1191/pp1191_solver'
 from sp1198_anchors import hints
 txt+=vec(sum(([r['i'],r['s'],r['j'],r['u'],r['n']] for r in hints(ct,m)),[]))
 txt+=rows(ct)+rows(cr)+vec(x.get('sigma',[]))+vec(x.get('h',[]))+vec(m['align'][:B])+''.join(vec(j) for b in m['maps'][:B] for p in b for j in p)
 p=G/'tmp'/(Path(sys.argv[1]).stem+'.txt');p.write_text(txt);os.execv(str(binary),[str(binary),str(p),sys.argv[2]])
