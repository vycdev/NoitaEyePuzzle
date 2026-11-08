"""Replace monitored Python PID with one exact native puzzle solver."""
from m104_1193_common import *
def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
if __name__=='__main__':
 x=read(sys.argv[1]);cfg=x['config'];key=x.get('supplied');tau=x.get('tau');fd=2 if x.get('first_death_mode')=='DIRECT'else int(x.get('first_death',False));txt=f"{x['seconds']} {fd} {cfg['r']}\n"+''.join(vec(cfg[k])for k in ('periods','ranks','multipliers','powers','shifts'))+''.join(vec(v)for v in cfg['body_offsets'])+rows(x['ct'])+rows(x.get('crib',[]))+vec(x.get('sigma',[]))+str(int(key is not None))+'\n'
 if key:txt+=' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key['power'],key['shift'],*key['offsets']]))+'\n'
 txt+=str(int(tau is not None))+'\n'
 if tau is not None:txt+=' '.join(map(str,tau))+'\n'
 p=G/'tmp'/('solver_'+Path(sys.argv[1]).stem+'.txt');p.write_text(txt);os.execv(str(ROOT/'generated/cd1186/cd1186_solver'),[str(ROOT/'generated/cd1186/cd1186_solver'),str(p),sys.argv[2]])
