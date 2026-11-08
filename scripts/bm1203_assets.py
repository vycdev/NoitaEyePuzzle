"""Compile owned native engines and authenticate copied report-only assets."""
from bm1203_engine import *
from bm1203_readability import prepare
def main():
 clock('stage2_before_build');build()
 with (G/'logs/build_parent.log').open('w')as f:
  m=run(['/usr/bin/clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/bm1203_nullnative.cpp'),'-o',str(G/'independent.dylib')],120,G/'logs/build_parent.resource.json',stdout=f)
 assert m['reason']=='EXIT';prepare();clock('stage2_build_complete')
if __name__=='__main__':main()
