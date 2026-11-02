from common896 import *
clock('build_before');tic=time.monotonic()
for src,out in [('source_native878.cpp','source878.dylib'),('native879.cpp','native879.dylib'),('detect881.cpp','detect881.dylib'),('cycles881.cpp','cycles881.dylib'),('census_native878.cpp','census878.dylib')]:
 subprocess.run(['clang++','-std=c++17','-O3','-dynamiclib',str(D/src),'-o',str(G/out)],check=True)
subprocess.run(['clang++','-std=c++17','-O3','-dynamiclib',str(D/'detector878.cpp'),str(D/'independent878.cpp'),'-o',str(G/'observe878.dylib')],check=True)
checkpoint('build_complete',seconds=time.monotonic()-tic)
