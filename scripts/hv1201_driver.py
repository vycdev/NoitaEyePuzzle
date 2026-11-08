from hv1201_common import *
def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
if __name__=='__main__':
 x=read(sys.argv[1]);c=x['config'];k=x.get('supplied');tau=x.get('tau');ct=x['ct'];crib=x.get('crib',[])
 if c['reverse']:ct=[r[::-1]for r in ct];crib=[r[::-1]for r in crib]
 txt=f"{x['seconds']} 0 3 {c['alphabet']} {int(c['carry'])}\n"+''.join(vec(c[k])for k in('periods','ranks','multipliers','powers','shifts'))+''.join(vec(v)for v in c['body_offsets'])+rows(ct)+rows(crib)+vec(x.get('sigma',[]))+str(int(k is not None))+'\n'
 if k:txt+=' '.join(map(str,[k['period'],k['rank'],k['multiplier'],k['power'],k['shift'],*k['offsets']]))+'\n'
 txt+=str(int(tau is not None))+'\n'
 if tau is not None:txt+=' '.join(map(str,tau+[0]*(30-len(tau))))+'\n'
 ip=G/'tmp'/(Path(sys.argv[1]).stem+'.native.txt');ip.write_text(txt)
 # exec keeps the native solver the monitored direct child; postprocessing is done by caller.
 os.execv(str(G/'solver'),[str(G/'solver'),str(ip),sys.argv[2]])
