from sp1083_common import *
def main():
 clock('build_before');rows=[]
 for src,name in [('scripts/sp1083_star.cpp','star'),('scripts/sp1083_fixed.cpp','fixed')]:
  if name=='fixed'and(G/name).exists():
   rows.append(dict(source=pin(ROOT/src),binary=pin(G/name)));continue
  with numerical_slot():subprocess.run(['clang++','-O3','-std=c++17',src,'-o',str(G/name)],check=True)
  rows.append(dict(source=pin(ROOT/src),binary=pin(G/name)))
 write(R/'BUILD1083.json',dict(rows=rows,shared_blocking_launcher=True,max_workers=2,library_threads=1));clock('build_complete')
if __name__=='__main__':main()
