import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
import time,copy,json,pathlib,hashlib,shutil,sys
import oracle as o
from runner import run_case,reduce,save,clock
from controls import repr_test,bit_domains,boundary
from audit import disk_report
P=pathlib.Path(__file__).parent;G=P/'generated'; specs=[(4,1),(4,1),(4,2),(4,2),(5,1),(5,1),(5,2),(5,2)]; cells=[(5,2,1),(7,2,1),(9,1,1),(5,2,0),(5,2,2)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def observation(name):
 if name.startswith('fresh_'):
  _,i,b=name.split('_');n,m=specs[int(i)];p,rej=o.fresh(385100000+int(i),n,m)
  if b=='1':p['known'][1]['ct'][0]=(p['known'][1]['ct'][0]+1)%n
  return p,rej
 return o.parse(G/(name+'.txt')),None
def names():return [f'tiny_n{n}_a{a}_m{m}_{b}' for n,a,m in cells for b in (0,1)]+[f'fresh_{i}_{b}' for i in range(8) for b in (0,1)]
def run():
 clock('before census');rows=[];rejects=[]
 for name in names():
  p,rej=observation(name)
  if name.startswith('fresh_') and name.endswith('_0'):rejects.append(rej)
  rows.append(run_case(name,p,60))
 summary=reduce(rows,names());disk_report(rows,names(),G/'main_report');save(P/'CENSUS.json',dict(rows=summary,rejections=rejects));clock('checkpoint census')
 return rows,summary

def rebuild(rows,summary):
 clock('before rebuild');start=time.monotonic();d=G/'rebuild_empty';shutil.rmtree(d,ignore_errors=True);d.mkdir();restored=[]
 for name in names():
  x=json.loads((G/(name+'.json')).read_text());p,rej=observation(name);assert p==x['observation'];ks,complete=o.enumerate_keys(p,60);assert complete==(x['oracle']['status']=='COMPLETE') and ks==x['oracle']['keys'];restored.append(x)
 assert repr_test()==json.loads((P/'CONTROLS.json').read_text())['abstract'];assert bit_domains()==json.loads((P/'CONTROLS.json').read_text())['actual_bit'];assert boundary()==json.loads((P/'CONTROLS.json').read_text())['boundary'];assert disk_report(restored,names(),d)==summary;assert (d/'report.txt').read_bytes()==(G/'main_report'/'report.txt').read_bytes()
 save(P/'REBUILD.json',dict(status='PASS',cases=len(restored),domains=25,bit_cells=20,oracle_reenumerated=True,compact_sealed_outputs_reused=True,seconds=time.monotonic()-start));clock('checkpoint rebuild')
if __name__=='__main__':
 rows,summary=run();rebuild(rows,summary)
