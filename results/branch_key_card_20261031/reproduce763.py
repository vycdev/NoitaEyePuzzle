print('REPRODUCE763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
# Reproduction uses exactly the frozen scientific functions and seeds. It never calls
# eyestage or reads the raw Eye. Original bulk is preserved; output is exclusive-create.
stage=sys.argv[1]if len(sys.argv)>1 else'main';assert stage in('pilot','main')
n,null_n,base=(256,64,763120000)if stage=='pilot'else(3072,1536,763220000)
out=G/'reproduce'/stage;out.mkdir(parents=True,exist_ok=False)
for src,dst in [(ROOT/'results/map_corner_redteam_20261031/core759.cpp',G/'core759.dylib'),(ROOT/'results/flat_arm_redteam_20261030/core751.cpp',G/'core751.dylib'),(P/'extra763.cpp',G/'extra763.dylib')]:
 if not dst.exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(dst)],check=True)
native();began=time.monotonic();rs=[]
with Keys()as keys,(out/'packets.jsonl').open('x')as pf,(out/'sources.jsonl').open('x')as sf,(out/'rows.jsonl').open('x')as rf:
 for i in range(n):
  assert time.monotonic()-began<3600,'frozen one-hour stage cap'
  s=S.generate(base+i,i,2);sf.write(canon(s)+'\n');kk=keys.call(s['A'],s['trial'])
  for arm in('K0','K0_BRANCH','R_6_3'):
   q=packet(s,kk[arm],arm,stage);physical(q);r=measured(q);pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');rs.append(r)
   if arm=='K0_BRANCH'and i<null_n:
    qn=ownnull(q);rn=measured(qn);pf.write(canon(qn)+'\n');rf.write(canon(rn)+'\n');rs.append(rn)
  if(i+1)%64==0:print(canon(dict(stage=stage,trials=i+1,elapsed_seconds=time.monotonic()-began)),flush=True)
z=tables(rs);assert canon(z)==canon(load(P/(stage.upper()+'_TABLES.json')))
checks={}
for name in('sources.jsonl','packets.jsonl','rows.jsonl'):
 if(G/stage/name).exists():assert sha(out/name)==sha(G/stage/name),name
 checks[name]=dict(bytes=(out/name).stat().st_size,sha256=sha(out/name))
save('REPRODUCTION.json',dict(status='PASS',stage=stage,n=n,null_n=null_n,streams=checks,table_hash=digest(z),raw_Eye_reads=0),out)
