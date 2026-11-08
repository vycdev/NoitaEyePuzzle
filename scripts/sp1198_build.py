"""Build the native sibling tree with the pinned A/N propagation core."""
from sp1198_common import *
if __name__=='__main__':os.execv('/usr/bin/clang++',['clang++','-O3','-DNDEBUG','-std=c++17',str(ROOT/'scripts/sp1198_solver.cpp'),'-o',str(G/'sp1198_solver')])
