"""Build owned exact engines with repository-local compiler temporaries."""
from fm1077_common import *
def main():
 for src,out in [('fm1077_free.cpp','free'),('fm1077_affine.cpp','affine'),('fm1077_identity.cpp','identity')]:
  subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts'/src),'-o',str(G/out)],check=True)
 write(R/'BUILD1077.json',dict(sources=[pin(ROOT/'scripts'/p)for p in ['fm1077_recipe.hpp','fm1077_free.cpp','fm1077_affine.cpp','fm1077_identity.cpp']],binaries=[pin(G/p)for p in ['free','affine','identity']],threads=1,tmpdir=str(G/'tmp')))
if __name__=='__main__':main()
