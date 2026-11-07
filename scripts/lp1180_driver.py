"""Replace the monitored child PID with a single-thread compiled puzzle solver."""
from lp1180_common import *
def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def rows(v):return str(len(v))+'\n'+''.join(vec(r) for r in v)
if __name__=='__main__':
 if sys.argv[1]=='selftest':os.execv(str(G/'lp1180_selftest'),[str(G/'lp1180_selftest'),sys.argv[2]])
 if sys.argv[1]=='buildselftest':os.execv('/usr/bin/clang++',['clang++','-std=c++17','-O3',str(ROOT/'scripts/lp1180_selftest.cpp'),'-o',str(G/'lp1180_selftest')])
 if sys.argv[1]=='build':os.execv('/usr/bin/clang++',['clang++','-std=c++17','-O3',str(ROOT/'scripts/lp1180_solver.cpp'),'-o',str(G/'lp1180_solver')])
 x=read(sys.argv[1]);cfg=x['config'];key=x.get('supplied') or dict(period=cfg['periods'][0],rank=cfg['ranks'][0],multiplier=cfg['multipliers'][0],power=cfg['powers'][0],offsets=[v[0] for v in cfg['body_offsets']]);crib=[[(-1 if a is None else a) for a in r] for r in x.get('crib',[]) or []]
 txt=f"{x['seconds']} {int(x.get('first_death',False))} "+' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key['power'],*key['offsets']]))+'\n'+vec(cfg['steps'])+rows(x['ct'])+rows(crib)+vec(x.get('sigma',[]))+str(int('supplied' in x))+'\n'
 if 'supplied' in x:txt+=' '.join(map(str,key['steps']))+'\n'
 p=G/'tmp'/('solver_'+Path(sys.argv[1]).stem+'.txt');p.write_text(txt);os.execv(str(G/'lp1180_solver'),[str(G/'lp1180_solver'),str(p),sys.argv[2]])
