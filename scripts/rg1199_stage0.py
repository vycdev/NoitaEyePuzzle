"""Pin inherited puzzle engine and reserve all sources before plants."""
from rg1199_harness import *
def main():
 clock('stage0_start')
 names=subprocess.check_output(['git','ls-files','*RESERVATIONS*'],text=True).splitlines()
 names=[p for p in names if re.search(r'RESERVATIONS(?:_SUPPLEMENT)?11(?:8\d|9[0-8])\.json$',p)]
 used=set()
 def gather(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if 'book' in k.lower():
     if isinstance(v,int):used.add(v)
     elif isinstance(v,list):
      for a in v:
       if isinstance(a,int):used.add(a)
       elif isinstance(a,dict)and isinstance(a.get('book'),int):used.add(a['book'])
    gather(v)
  elif isinstance(x,list):
   for a in x:gather(a)
 for p in names:gather(read(ROOT/p))
 books=[dict(book=b,language=lang,role=role)for b,lang,role in [(1661,'EN','plant'),(120,'EN','plant'),(10863,'FI','plant'),(13662,'FI','plant'),(76,'EN','calibration'),(13691,'FI','calibration')]]
 assert not set(x['book']for x in books)&used
 write(R/'RESERVATIONS1199.json',dict(books=books,metadata=[pin(ROOT/p)for p in names],excluded_books=sorted(used),dev=[1199100000,1199199999],gate=list(range(1199400000,1199400004)),nulls=list(range(1199450000,1199450004)),tail=[1199600000,1199699999],Eye_parent_nulls=list(range(1199500000,1199500004)),source_scope='Disjoint explicit book fields in all accessible committed1180-1198 reservations; fresh within this scope, not a global historical independence claim.',Eye_bytes_read=False))
 old=ROOT/'results/phasem1_1196_20261108';f=read(old/'DECODER_FREEZE1196.json');binary=ROOT/f['binary']['path'];assert pin(binary)==f['binary'];shutil.copyfile(binary,G/'rg1199_old');(G/'rg1199_old').chmod(0o755)
 paths=['scripts/pm1196_baseline.cpp','scripts/pm1196_afhost.cpp','scripts/pm1196_model.py','scripts/pm1196_sources.py','scripts/pm1196_null.py','scripts/pm1196_nullnative.cpp','scripts/pm1196_run.py','scripts/m74g_1014_v3.py']
 write(R/'PINS1199.json',dict(start_utc=START.isoformat(),deadline_utc=DEADLINE.isoformat(),packet_sha256=SHA,packet_order=NAMES,packet_lengths=L,packet_not_opened=True,inherited=[pin(old/n)for n in ('DECODER_FREEZE1196.json','GATE_FREEZE1196.json','READABILITY1196.json')],sources=[pin(ROOT/p)for p in paths],engine_source_hash=pin(ROOT/'scripts/pm1196_baseline.cpp'),binary_source=pin(binary),binary=pin(G/'rg1199_old'),readability_sha256=RULE,workers=2,library_threads=1,memory_cap_bytes=6*1024**3))
 rows=[]
 for mode,cap,memory,expected in [('exit',3,6*1024**3,'EXIT'),('early',3,6*1024**3,'EXIT'),('memory',3,32*1024**2,'MEMORY'),('time',.5,6*1024**3,'TIME')]:
  m=child(['scripts/rg1199_supertest.py',mode],cap,'supervisor_'+mode,memory=memory);assert m['reason']==expected and m['reaped'];rows.append(m)
 rp=G/'logs/esrch_race.monitor.json'
 q=subprocess.run([PY,'scripts/rg1199_limit.py','--mode','libproc','--race-esrch','--cap','3','--memory',str(6*1024**3),'--receipt',str(rp),'--','scripts/rg1199_supertest.py','early'],stdout=subprocess.PIPE,text=True)
 m=read(rp);assert q.returncode==0 and m['reason']=='EXIT'and m['reaped']and m['max_consecutive_faults']==0;rows.append(m)
 with(R/'CHILDREN1199.jsonl').open('a')as f:f.write(json.dumps(m|dict(tag='esrch_race'))+'\n')
 write(R/'SUPERVISOR_SELFTEST1199.json',dict(status='PASS',rows=rows,ESRCH_treated_as_exit_and_wait4_reaped=True,wait4_sole_reaper=True))
 clock('stage0_complete');checkpoint('stage0 pins fresh book reservations and ESRCH own-child preflight')
if __name__=='__main__':main()
