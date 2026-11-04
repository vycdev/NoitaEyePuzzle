import sys;sys.dont_write_bytecode=True
from tc1006_common import *
def main():
 clock('stage1_build_before')
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/tc1006_engine.cpp'),'-o',str(G/'engine')],check=True,capture_output=True)
 subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(G/'null1006.dylib')],check=True,capture_output=True)
 from tc1006_models import write_table
 tabs=[]
 for A in [27,30]:tabs.append(dict(A=A,**write_table('M61_A4',G/'tables'/f'{A}_M61_A4.actions',A)))
 write(R/'BUILD1006.json',dict(engine_sha256=sha(ROOT/'scripts/tc1006_engine.cpp'),binary_sha256=sha(G/'engine'),tables=tabs));clock('stage1_build_checkpoint')
if __name__=='__main__':main()
