from m103_1187_common import *
def main():
 import shutil
 src=ROOT/'scripts/fs1182_native.cpp';dst=ROOT/'scripts/m103_1187_native.cpp'
 if not dst.exists():shutil.copyfile(src,dst)
 for old,new in [('fs1182_solver.py','solver'),('fs1182_cp.py','cp'),('fs1182_engine.py','engine')]:
  s=(ROOT/'scripts'/old).read_text().replace('fs1182_common','m103_1187_models').replace('fs1182_solver','m103_1187_solver').replace('fs1182_cp','m103_1187_cp').replace("G/'fs1182.dylib'","G/'m103_1187.dylib'")
  s=s.replace("T=FINITE[name]['emit'];N=FINITE[name]['next'];segments=[];locations=[]","T,N=table(name);segments=[];locations=[]")
  (ROOT/f'scripts/m103_1187_{new}.py').write_text(s)
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib','scripts/m103_1187_native.cpp','-o',str(G/'m103_1187.dylib')],check=True)
 # Detector builds are bounded within this same supervised foreground child.
 from m103_1187_measure import build
 build()
 write(R/'ENGINES1187.json',dict(native_source=pin(dst),native_library=pin(G/'m103_1187.dylib'),reuse='1182 exactbitsetHallandCPautomata,1175Hallmatching primitive; naminghiddennoadditionalkeypriors'))
if __name__=='__main__':main()
