"""Rebuild missing owned native binaries from frozen source, without new search."""
from fl1024_common import *
def main():
 f=read(R/'BUILD1024.json');src=ROOT/'scripts/fl1024_relation.cpp';assert sha(src)==f['source_sha256']
 rows=[]
 for v,l,suf in [('L',1,0),('S',0,1),('LS',1,1)]:
  out=G/f'engine_{v}'
  if not out.exists():subprocess.run(['clang++','-O3','-std=c++17','-DPRUNE_J=1','-DPRUNE_R=0',f'-DLANG_L={l}',f'-DSUFFIX_S={suf}',str(src),'-o',str(out)],check=True)
  rows.append(dict(variant=v,sha256=sha(out),matches_original=sha(out)==next(z['binary_sha256']for z in f['variants']if z['variant']==v)))
 write(G/'REGENERATION1024.json',dict(rows=rows,no_search=True,source_unchanged=True))
if __name__=='__main__':main()
