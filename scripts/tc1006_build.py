from tc1006_common import *
def main():
 clock('stage1_build_before')
 for src,dst in [('tol1001_models.py','tc1006_models.py'),('tol1001_source.py','tc1006_source.py'),('tol1001_nulls.py','tc1006_nulls.py')]:
  s=(ROOT/'scripts'/src).read_text().replace('tol1001_common','tc1006_common').replace('tol1001_source','tc1006_source').replace('tol1001_search','tc1006_search').replace('tol1001_models','tc1006_models').replace('null1001.dylib','null1006.dylib')
  if 'source.py' in dst:
   s=s.replace("R/'SOURCES1001.json'","R/'SOURCES1006.json'").replace("R/'FRESHNESS_CLOSE1001.json'","R/'FRESHNESS_CLOSE1006.json'").replace("R/'SOURCE_PROGRESS1001.json'","R/'SOURCE_PROGRESS1006.json'")
   s=s.replace('list(range(45001,45200))','list(range(49001,49200))').replace("==6","==8").replace('SOURCES1001','SOURCES1006').replace('FRESHNESS_CLOSE1001','FRESHNESS_CLOSE1006').replace('SOURCE_PROGRESS1001','SOURCE_PROGRESS1006')
  (ROOT/'scripts'/dst).write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/tc1006_engine.cpp'),'-o',str(G/'engine')],check=True,capture_output=True)
 subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(G/'null1006.dylib')],check=True,capture_output=True)
 from tc1006_models import write_table
 tabs=[]
 for A in [27,30]:tabs.append(dict(A=A,**write_table('M61_A4',G/'tables'/f'{A}_M61_A4.actions',A)))
 write(R/'BUILD1006.json',dict(engine_sha256=sha(ROOT/'scripts/tc1006_engine.cpp'),binary_sha256=sha(G/'engine'),tables=tabs));clock('stage1_build_checkpoint')
if __name__=='__main__':main()
