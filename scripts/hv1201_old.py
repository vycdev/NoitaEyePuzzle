"""Read-only protocol adapter for frozen 1199 native engine; outputs owned1201."""
from hv1201_common import *
def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
def launch(x,op):
 c=x['config'];key=x.get('supplied');tau=x.get('tau');fd=x.get('first_death',0)
 txt=f"{x['seconds']} {fd} 3\n"+''.join(vec(c[k])for k in('periods','ranks','multipliers','powers','shifts'))+''.join(vec(v)for v in c['body_offsets'])+rows(x['ct'])+rows(x.get('crib',[]))+vec(x.get('sigma',[]))+str(int(key is not None))+'\n'
 if key:txt+=' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key['power'],key['shift'],*key['offsets']]))+'\n'
 txt+=str(int(tau is not None))+'\n'
 if tau is not None:txt+=' '.join(map(str,tau))+'\n'
 ip=G/'tmp'/(Path(op).stem+'.native.txt');ip.write_text(txt);os.execv(str(G/'old'),[str(G/'old'),str(ip),str(op)])
if __name__=='__main__':launch(read(sys.argv[1]),sys.argv[2])
