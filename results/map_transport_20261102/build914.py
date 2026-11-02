import sys
sys.dont_write_bytecode = True
from common901 import *
import subprocess
clock('STAGE0_BUILD_BEFORE');t=time.monotonic()
for files,name in [(['pinned/observer899.cpp'],'observer'),(['pinned/source901.cpp'],'source'),(['vendor/core751.cpp','vendor/walk770.cpp','vendor/core759.cpp'],'vendor'),(['vendor/native879.cpp'],'native879'),(['pinned/inverse901.cpp'],'inverse901'),(['forecast914.cpp'],'forecast914')]:
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*files,'-o',str(G/(name+'.dylib'))],cwd=P,check=True)
charge('build',t);clock('BUILD_CHECKPOINT')
