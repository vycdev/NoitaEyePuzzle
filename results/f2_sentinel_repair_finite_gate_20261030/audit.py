import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
import pathlib,json,copy,time,hashlib,shutil
import oracle as o
from compact import Compact
from runner import run_case,reduce,save,clock
from controls import repr_test,bit_domains,boundary
P=pathlib.Path(__file__).parent;G=P/'generated'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def disk_report(rows,expected,dest):
 dest.mkdir(parents=True,exist_ok=True); table=reduce(rows,expected);counts={r['id']:{e:r[e]['count'] for e in ('oracle','F1','F2')} for r in table};save(dest/'rows.json',rows);save(dest/'counts.json',counts)
 loaded=json.loads((dest/'rows.json').read_text());again=reduce(loaded,expected);assert table==again
 saved=json.loads((dest/'counts.json').read_text());assert saved=={r['id']:{e:r[e]['count'] for e in ('oracle','F1','F2')} for r in again}
 complete=all(r[e]['status']=='COMPLETE' for r in again for e in ('oracle','F1','F2')); match=complete and all(r[e]['equal'] for r in again for e in ('F1','F2')); verdict='MATCH' if match else ('INCOMPLETE' if not complete else 'MISMATCH'); prose='Finite projected-key report: '+verdict+'\nThe equality applies only to the listed completed finite cases. No N83 or recovery-gate claim follows.\n'+''.join(f"{r['id']}: "+', '.join(f"{e}={r[e]['count']} ({r[e]['status']})" for e in ('oracle','F1','F2'))+'\n' for r in again);(dest/'report.txt').write_text(prose);assert (dest/'report.txt').read_text()==prose
 return table
def main():
 clock('before prefreeze controls')
 # Complete physical key SAT and inconsistent-observation UNSAT, with all components supplied.
 fixed=[]
 for n in (2,3,4,5,6,7,8,9):
  for m in (0,1,2):
   # One-letter generic family avoids impossible independent banks for tiny N.
   s=list(range(1,n))+[0];t=list(range(n))
   if m%2:t[0],t[-1]=t[-1],t[0]
   u=[s[t[i]] for i in range(n)];r=[0]
   if u[0]==0:continue
   k=dict(D=list(range(n)),S=s,r=r,U=[u]);pt=[0,0,0];p=dict(N=n,A=1,m=m,cell='generic-tiny',known=[dict(pt=pt,ct=o.emit(k,pt))]);o.replay(k,p)
   for enc in ('F1','F2'):
    c=Compact(p,enc,cap=60,fixed=k);z=c.solve();assert z['status']=='SAT';o.replay(z['key'],p);c.s.delete()
    bad=copy.deepcopy(p);bad['known'].append(copy.deepcopy(p['known'][0]));bad['known'][1]['ct'][0]=(bad['known'][1]['ct'][0]+1)%n
    c=Compact(bad,enc,cap=60,fixed=k);z=c.solve();assert z['status']=='UNSAT';c.s.delete()
   fixed.append(dict(n=n,m=m,accepted=True,corrupt_rejected=True))
 # Real zero/multiple key disk route, regenerated fresh rather than old answer artifacts.
 p,_=o.fresh(367000001,4,2);multi=run_case('control_multiple',p,60);assert len(multi['oracle']['keys'])>1
 bad=copy.deepcopy(p);bad['known'][1]['ct'][0]=(bad['known'][1]['ct'][0]+1)%4;zero=run_case('control_zero',bad,60);assert not zero['oracle']['keys']
 rows=[multi,zero];names=[r['id'] for r in rows];dest=G/'audit_disk';shutil.rmtree(dest,ignore_errors=True);start=time.monotonic();base=disk_report(rows,names,dest);elapsed=time.monotonic()-start
 faults={}
 for name in ('duplicate','missing','illegal_action','altered_observation','altered_rehashed_count'):
  z=copy.deepcopy(rows);d=G/('fault_'+name);shutil.rmtree(d,ignore_errors=True);d.mkdir()
  if name=='duplicate':z[0]['F1']['keys'].append(z[0]['F1']['keys'][0])
  if name=='missing':z.pop()
  if name=='illegal_action':
   k=json.loads(z[0]['F1']['keys'][0]);k[2][0][0]=k[2][0][1];z[0]['F1']['keys'][0]=json.dumps(k,separators=(',',':'))
  if name=='altered_observation':z[0]['observation']['known'][0]['ct'][0]=(z[0]['observation']['known'][0]['ct'][0]+1)%4
  try:
   disk_report(z,names,d)
   if name=='altered_rehashed_count':
    c=json.loads((d/'counts.json').read_text());c[names[0]]['F1']+=1;save(d/'counts.json',c);seal=digest(d/'counts.json');fresh=reduce(json.loads((d/'rows.json').read_text()),names);assert c=={r['id']:{e:r[e]['count'] for e in ('oracle','F1','F2')} for r in fresh}
   rejected=False
  except (AssertionError,ValueError,IndexError):rejected=True
  faults[name]=dict(rejected=rejected,rehash=seal if name=='altered_rehashed_count' else None)
 assert all(x['rejected'] for x in faults.values())
 # Empty destination reconstruction from serialized compact outputs and independent oracle recount.
 rebuild=G/'audit_rebuild';shutil.rmtree(rebuild,ignore_errors=True);rebuild.mkdir();restored=[]
 for x in json.loads((dest/'rows.json').read_text()):
  q,_=o.fresh(367000001,4,2)
  if x['id']=='control_zero':q['known'][1]['ct'][0]=(q['known'][1]['ct'][0]+1)%4
  assert q==x['observation'];ks,complete=o.enumerate_keys(q,60);assert complete and ks==x['oracle']['keys'];restored.append(x)
 assert repr_test()==json.loads((P/'CONTROLS.json').read_text())['abstract'];assert bit_domains()==json.loads((P/'CONTROLS.json').read_text())['actual_bit'];assert disk_report(restored,names,rebuild)==base
 save(P/'PREFREEZE_AUDIT.json',dict(fixed=fixed,faults=faults,report_seconds=elapsed,counts=[len(x['oracle']['keys']) for x in rows],empty_rebuild='PASS',rebuild_scope='two controls; all abstract and N2..5 bit domains'))
 clock('checkpoint prefreeze controls')

if __name__=='__main__':main()
