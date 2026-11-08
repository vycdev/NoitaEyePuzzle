"""Serialize exact puzzle inputs, then exec the owned native solver."""
from sk1205_common import *
def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
if __name__=='__main__':
 x=read(sys.argv[1]);c=x['config'];k=x.get('supplied');tau=x.get('tau');ism16=c['host']=='M1-6';N=27 if ism16 else 30
 txt=f"{x['seconds']} 0 {c['r']}"+(''if ism16 else f" {c['alphabet']} {int(c['carry'])}")+'\n'+''.join(vec(c[k])for k in('periods','ranks','multipliers','powers','shifts'))+''.join(vec(v)for v in c['body_offsets'])+rows(x['ct'])+rows(x.get('crib',[]))+vec(x.get('sigma',[]))+str(int(k is not None))+'\n'
 if k:txt+=' '.join(map(str,[k['period'],k['rank'],k['multiplier'],k['power'],k['shift'],*k['offsets']]))+'\n'
 txt+=str(int(tau is not None))+'\n'
 if tau is not None:txt+=' '.join(map(str,tau+[0]*(N-len(tau))))+'\n'
 ties=x.get('ties',[]);txt+=str(len(ties))+'\n'
 for cl in ties:txt+=str(len(cl))+' '+' '.join(str(v)for cell in cl for v in cell)+'\n'
 ip=G/'tmp'/(Path(sys.argv[1]).stem+'.native.txt');ip.write_text(txt);binary=G/('solver_m16'if ism16 else'solver_host');os.execv(str(binary),[str(binary),str(ip),sys.argv[2]])
