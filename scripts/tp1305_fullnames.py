"""Matched-budget full-name power controls for the frozen exact method.

These exposed dev controls supply q, never any move rows. They diagnose
solver power separately from the amount of correct naming information.
"""
from tp1305_run import *

def freeze():
 rows=read(R/'STAGE0.json')['rows'];cases=[next(r for r in rows if r['n']==n)['tag'] for n in (59,83)]
 dump('FULL_NAME_FREEZE',dict(utc=utc(),cases=cases,selection='First dev plant in each size, independent of its solver outcome.',cap=CAP,exact=pin(ROOT/'scripts/tp1305_exact.py'),method='Same exact solver; n/n true glyph->position pins normalize to its existing fixed_q interface; all moves unknown.',purpose='Post-diagnosis power control; not added to the frozen primary results, no fresh/gate credit.'))
 for tag in cases:
  p=read(G/'inputs'/(tag+'.json'));pos=inverse(read(G/'answers'/(tag+'.json'))['key']['q']);write(G/'inputs'/(tag+'_full_names.json'),dict(p,partial_names=dict(enumerate(pos))))

def run():
 background();clock('full_names_before');f=read(R/'FULL_NAME_FREEZE.json');assert pin(ROOT/'scripts/tp1305_exact.py')==f['exact'];active=[];rows=[]
 for tag in f['cases']:
  assert LIMIT-clock('launch_'+tag+'_full_names',solver=True)>CAP+180
  job=dict(tag=tag+'_full_names',case=tag,arm='full_names',stage='FULL_NAMES',cap=CAP);op=G/'outputs'/(job['tag']+'.json');ip=G/'inputs'/(job['tag']+'.json');fd=(G/'outputs'/(job['tag']+'.log')).open('w');tick=time.monotonic();ch=subprocess.Popen([PY,'-B',str(ROOT/'scripts/tp1305_exact.py'),str(ip),str(op),str(CAP-1)],stdout=fd,stderr=subprocess.STDOUT,start_new_session=True);event('CHILDREN',dict(event='launch',tag=job['tag'],pid=ch.pid,cap=CAP));active.append((job,ch,fd,tick))
 for job,ch,fd,tick in active:
  capped=False
  try:ch.wait(timeout=max(.01,CAP-(time.monotonic()-tick)))
  except subprocess.TimeoutExpired:capped=True;os.killpg(ch.pid,signal.SIGKILL);ch.wait()
  finally:
   if ch.poll() is None:os.killpg(ch.pid,signal.SIGKILL);ch.wait()
   fd.close()
  event('CHILDREN',dict(event='reap',tag=job['tag'],pid=ch.pid,returncode=ch.returncode,capped=capped,reaped=True,seconds=time.monotonic()-tick));op=G/'outputs'/(job['tag']+'.json');dump('SEAL_'+job['tag'],dict(utc=utc(),output=pin(op) if op.exists() else None,capped=capped))
  assert ch.returncode==0 or capped,(job,(G/'outputs'/(job['tag']+'.log')).read_text()[-4000:]);row=grade(job);assert row['status']!='UNSAT','FULL_Q_TRUE_KEY_REJECTED';rows.append(row);print(job['tag'],row['status'],row['certificate'],flush=True)
 dump('FULL_NAMES',dict(utc=utc(),rows=rows,passes=sum(r['certificate'] for r in rows)));checkpoint('FULL_NAMES')
if __name__=='__main__':freeze() if sys.argv[1]=='freeze' else run()
