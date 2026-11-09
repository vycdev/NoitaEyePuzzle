"""Build the one-worker known-text puzzle comparison locally."""
from tk1234_common import *
def build():
    clock('anneal_build',True);cmd=['clang++','-std=c++17','-O3','-DNDEBUG','-I',str(G/'include'),str(ROOT/'scripts/tk1234_anneal.cpp'),'-o',str(G/'anneal')];tick=time.monotonic();subprocess.run(cmd,check=True,timeout=180);dump('BUILD_ANNEAL1234',dict(utc=utc(),seconds=time.monotonic()-tick,command=cmd,source=pin(ROOT/'scripts/tk1234_anneal.cpp'),binary=pin(G/'anneal')))
if __name__=='__main__':build()
