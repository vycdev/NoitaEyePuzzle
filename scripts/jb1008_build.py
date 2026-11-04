import sys;sys.dont_write_bytecode=True
from jb1008_common import *
def main():
 clock('stage1_build_before');assert(R/'CAPSET1008.json').is_file()
 for src,out,extra in [('jb1008_engine.cpp','engine',[]),('tc1006_engine.cpp','old1006',[]),('lfn981_null_kernel.cpp','null1008.dylib',['-shared','-fPIC',str(ROOT/'scripts/lfn981_null_detect.cpp')])]:
  subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/src),*extra,'-o',str(G/out)],check=True,capture_output=True)
 from jb1008_models import write_table
 tables=[dict(A=A,**write_table('M61_A4',G/'tables'/f'{A}_M61_A4.actions',A))for A in [27,30]]
 for t in tables:assert t['sha256']==sha(ROOT/f"results/tolerant_bound_1006_20261104/generated/tables/{t['A']}_M61_A4.actions")
 write(R/'BUILD1008.json',dict(engine_sha256=sha(ROOT/'scripts/jb1008_engine.cpp'),binary_sha256=sha(G/'engine'),tables=tables));clock('stage1_build_checkpoint')
if __name__=='__main__':main()
