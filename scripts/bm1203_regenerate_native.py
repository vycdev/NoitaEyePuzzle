"""Rebuild into a NEW ignored directory, preserving every frozen native asset."""
from bm1203_common import *
from bm1203_supervisor import run
def main():
 target=G/'regenerated/native';target.mkdir(parents=True,exist_ok=True);rows=[]
 for src,out,flags in [('bm1203_solver.cpp','bm1203_solver',['-O3','-std=c++17','-pthread']),('bm1203_selftest.cpp','bm1203_selftest',['-O3','-std=c++17','-pthread']),('bm1203_nullnative.cpp','independent.dylib',['-O2','-std=c++17','-dynamiclib'])]:
  assert not(target/out).exists(),'Choose a new regeneration namespace; preserve prior builds'
  command=['/usr/bin/clang++',*flags,str(ROOT/'scripts'/src),'-o',str(target/out)]
  with(target/(out+'.build.log')).open('w')as f:m=run(command,120,target/(out+'.resource.json'),stdout=f)
  assert m['reason']=='EXIT';rows.append(dict(source=pin(ROOT/'scripts'/src),regenerated=pin(target/out),frozen=pin(G/out)if(G/out).exists()else None))
 write(target/'BUILD.json',dict(rows=rows,scope='New build only; never replaces frozen assets or launches a solver/gate/Eye call. Binary bytes may differ across compiler/linker versions and output install paths.'))
 print('NEW NATIVE BUILDS',len(rows),flush=True)
if __name__=='__main__':main()
