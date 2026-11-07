"""Replace the monitored child PID with a single-thread compiled puzzle solver."""
from lp1180_common import *
def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
def rows(v):return str(len(v))+'\n'+''.join(vec(r) for r in v)
if __name__=='__main__':
 if sys.argv[1]=='afselftest':os.execv(str(G/'lp1180_affine'),[str(G/'lp1180_affine'),'--selftest',sys.argv[2]])
 if sys.argv[1]=='buildalias':os.execv('/usr/bin/clang++',['clang++','-std=c++17','-O3',str(ROOT/'scripts/lp1180_aliasaudit.cpp'),'-o',str(G/'lp1180_aliasaudit')])
 if sys.argv[1]=='aliasaudit':os.execv(str(G/'lp1180_aliasaudit'),[str(G/'lp1180_aliasaudit'),sys.argv[2]])
 if sys.argv[1]=='selftest':os.execv(str(G/'lp1180_selftest'),[str(G/'lp1180_selftest'),sys.argv[2]])
 if sys.argv[1]=='buildselftest':os.execv('/usr/bin/clang++',['clang++','-std=c++17','-O3',str(ROOT/'scripts/lp1180_selftest.cpp'),'-o',str(G/'lp1180_selftest')])
 if sys.argv[1]=='build':os.execv('/usr/bin/clang++',['clang++','-std=c++17','-O3',str(ROOT/'scripts/lp1180_solver.cpp'),'-o',str(G/'lp1180_solver')])
 x=read(sys.argv[1]);cfg=x['config']
 if cfg['family']=='LP' and len(cfg['steps'])==1:
  from lp1180_static import decode
  write(sys.argv[2],decode(x));sys.exit(0)
 if cfg['family']=='AF':
  crib=[[(-1 if a is None else a) for a in r] for r in x.get('crib',[]) or []];key=x.get('supplied')
  txt=f"3 {x['seconds']} {int(x.get('first_death',False))}\n"+vec(cfg['periods'])+vec(cfg['ranks'])+vec(cfg['multipliers'])+vec(cfg['powers'])+vec(cfg['shifts'])+''.join(vec(v) for v in cfg['body_offsets'])+rows(x['ct'])+rows(crib)+vec(x.get('sigma',[]))+str(int(key is not None))+'\n'
  if key:txt+=' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key['power'],key['shift'],*key['offsets']]))+'\n'
  p=G/'tmp'/('af_'+Path(sys.argv[1]).stem+'.txt');p.write_text(txt);os.execv(str(G/'lp1180_affine'),[str(G/'lp1180_affine'),str(p),sys.argv[2]])
 key=x.get('supplied') or dict(period=cfg['periods'][0],rank=cfg['ranks'][0],multiplier=cfg['multipliers'][0],power=cfg['powers'][0],offsets=[v[0] for v in cfg['body_offsets']]);crib=[[(-1 if a is None else a) for a in r] for r in x.get('crib',[]) or []]
 txt=f"{x['seconds']} {int(x.get('first_death',False))} "+' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key['power'],*key['offsets']]))+'\n'+vec(cfg['steps'])+rows(x['ct'])+rows(crib)+vec(x.get('sigma',[]))+str(int('supplied' in x))+'\n'
 if 'supplied' in x:txt+=' '.join(map(str,key['steps']))+'\n'
 p=G/'tmp'/('solver_'+Path(sys.argv[1]).stem+'.txt');p.write_text(txt);os.execv(str(G/'lp1180_solver'),[str(G/'lp1180_solver'),str(p),sys.argv[2]])
