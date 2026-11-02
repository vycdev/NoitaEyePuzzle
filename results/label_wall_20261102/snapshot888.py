from common888 import *
s=(D/'LU_trace.cpp').read_text()
s=s.replace('bool tracing=true;','bool tracing=false;bool halt=false;int target=0;vector<Mask> snapshot;')
s=s.replace('if(traced>deepest){deepest=traced;best=s.plain;','if(traced>deepest){deepest=traced;best=s.plain;snapshot=s.dom;if(target&&traced>=target)halt=true;')
s=s.replace('int c=-1;int status=propagate(s,c);','int c=-1;int status=propagate(s,c);if(halt)return false;')
s=s.replace('if(timeout)return false;','if(timeout||halt)return false;')
s=s.replace('int en;in>>N','target=atoi(getenv("TRACE_TARGET"));int en;in>>N')
s=s.replace('(timeout?"UNKNOWN":witnesses?"SAT":"UNSAT")','(halt?"SNAPSHOT":timeout?"UNKNOWN":witnesses?"SAT":"UNSAT")')
s=s.replace('o<<",\\"diagnosis\\":{','o<<",\\"initial_site_candidate_counts\\":[";for(int p=0;p<N;p++){if(p)o<<\',\';int n=0;for(auto m:snapshot)if(m&bit(p))n++;o<<n;}o<<"],\\"diagnosis\\":{')
(D/'LU_snapshot.cpp').write_text(s)
subprocess.run(['clang++','-std=c++17','-O3',str(D/'LU_snapshot.cpp'),'-o',str(G/'LU_snapshot')],check=True)
from concurrent.futures import ThreadPoolExecutor
def job(r):
 path=G/'outputs'/(r['id']+'_LU_trace.txt');out=G/'outputs'/(r['id']+'_snapshot.json');env=os.environ.copy();env['TRACE_TARGET']=str(r['deepest'])
 subprocess.run([str(G/'LU_snapshot'),str(path),str(out)],check=True,env=env,timeout=330)
 z=read(out)
 if z['status']!='SNAPSHOT':
  write(G/'outputs'/(r['id']+'_snapshot_first_attempt.json'),z)
  remaining=min(470,1800-elapsed()-10);assert remaining>0
  text=path.read_text().splitlines();head=text[0].split();head[3]=str(remaining);text[0]=' '.join(head)
  retry=G/'outputs'/(r['id']+'_snapshot_retry.txt');retry.write_text('\n'.join(text)+'\n')
  subprocess.run([str(G/'LU_snapshot'),str(retry),str(out)],check=True,env=env,timeout=remaining+10);z=read(out)
 assert z['status']=='SNAPSHOT'and z['deepest']==r['deepest'];return z
d=read(D/'DIAGNOSIS.json')
def existing(r):
 out=G/'outputs'/(r['id']+'_snapshot.json')
 if out.exists():
  z=read(out)
  if z['status']=='SNAPSHOT'and z['deepest']==r['deepest']:return z
 return job(r)
with ThreadPoolExecutor(max_workers=2)as pool:zz=list(pool.map(existing,d['rows']))
for r,z in zip(d['rows'],zz):
 p=read(G/'inputs'/(r['id']+'.json'));r['initial_site_candidates']=dict(method='exact solver-domain snapshot at the first attainment of the reported deepest trace, before its next occurrence-path pass',by_initial_site=[dict(site=i,count=n)for i,n in enumerate(z['initial_site_candidate_counts'])if p['partial_D'][i]<0],snapshot_nodes=z['nodes'])
write(D/'DIAGNOSIS.json',d);checkpoint('diagnosis_sites_complete')
