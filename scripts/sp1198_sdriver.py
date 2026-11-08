"""Export a tree specification only; no evaluator answers enter the native child."""
from sp1198_common import *
from sp1198_driver import vec,rows
if __name__=='__main__':
 x=read(sys.argv[1]);m=x['model'];ct=x['ct'];B=len(ct);a=m['A'];order=x.get('order',list(range(a)));bi=x.get('bigram',[order]*a);co=[]
 for j in range(m['P']):
  for t in order:
   q=m['maps'][0][0][j][t]
   if q not in co:co.append(q)
 co += [t for t in range(m['n']) if t not in co]
 fields=[m['n'],a,B,0,m['P'],x['seconds'],2,int(x.get('enumerate',False)),m.get('K',2),m.get('reset',49),x.get('B',0),int(x.get('sharing',True)),int(x.get('undo_mutant',False)),int(x.get('reverse',False)),x.get('depth',12),x.get('group',[0,3])[0],x.get('group',[0,3])[1],x.get('mode',0),x.get('F_MAX',0),x.get('max_nogoods',20000),int(x.get('minimize',True)),x.get('start_depth',0),x.get('cursor',0),x.get('stop_nodes',0)]
 vowels=sum(1<<ABC.index(c) for c in 'aeiouy' if ABC.index(c)<a);space=(1<<26) if a==27 else 0;cons=((1<<a)-1)&~(vowels|space);groups=[v for v in (space,vowels,cons) if v]
 txt=' '.join(map(str,fields))+'\n'+vec(co)+vec(order)+rows(bi)+rows(x.get('words',[]))+vec(x.get('walk',[]))+rows(x.get('frontier',[]))+rows(x.get('pending',[]))+str(len(x.get('nogoods',[])))+'\n'+''.join(vec(sum(ng,[])) for ng in x.get('nogoods',[]))+vec(groups)+rows(ct)+rows(x.get('crib') or [[-1]*len(r) for r in ct])+vec(x.get('sigma',[]))+vec(x.get('h',[]))+vec(m['align'][:B])+''.join(vec(j) for b in m['maps'][:B] for p in b for j in p)
 p=G/'tmp'/(Path(sys.argv[1]).stem+'.txt');p.write_text(txt);binary=G/'sp1198_solver';os.execv(str(binary),[str(binary),str(p),sys.argv[2]])
