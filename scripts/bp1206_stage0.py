"""Exact allowlisted administrative pins; no puzzle target packet access."""
from bp1206_common import *
from bp1206_supervisor import run
BOOKS=[(83,'EN','development'),(34722,'FI','development'),(86,'EN','pilot'),(41053,'FI','pilot'),(160,'EN','gate'),(205,'EN','gate'),(41120,'FI','gate'),(51375,'FI','gate')]
def gather(x,used):
 if isinstance(x,dict):
  for k,v in x.items():
   if 'book'in k.lower():
    if isinstance(v,int):used.add(v)
    elif isinstance(v,list):
     for a in v:
      if isinstance(a,int):used.add(a)
      elif isinstance(a,dict)and isinstance(a.get('book'),int):used.add(a['book'])
   gather(v,used)
 elif isinstance(x,list):
  for v in x:gather(v,used)
def watch():
 status=subprocess.run(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],capture_output=True,text=True,timeout=20)
 log=subprocess.check_output(['tail','-n','12','/Users/vycdev/eyeloop/longjob/job.log'],text=True,timeout=10)
 x=read('/Users/vycdev/code/NoitaEyePuzzle-longjob-m1family_1200/results/m1family_1200/generated/PROGRESS.json')
 row=dict(utc=utc(),status=status.stdout.strip(),log_tail=log,updated=x['updated_utc'],phase=x['phase'],active=list(x['active']),completed=len(x['completed']),statuses=dict(collections.Counter(v['status']for v in x['completed'].values())),Eye_imports=x.get('Eye_imports'),eye_verdicts={k:dict(status=v['status'],seconds=v.get('seconds'))for k,v in x['completed'].items()if k.startswith('eye_')},read_only=True)
 p=R/'JOBWATCH1206.json';old=read(p)['observations']if p.exists()else[];dump('JOBWATCH1206',dict(observations=old+[row]));print(json.dumps(row),flush=True)
def main():
 clock('stage0_start');paths=[p for p in subprocess.check_output(['git','ls-files','*RESERVATIONS*'],text=True).splitlines()if re.search(r'RESERVATIONS.*(?:118\d|119\d|120[0-5])\.json$',p)]
 used=set()
 for p in paths:gather(read(ROOT/p),used)
 assert not used&{b for b,_,_ in BOOKS}
 dump('RESERVATIONS1206',dict(books=[dict(book=b,language=l,role=r,author='Volter Kilpi'if l=='FI'else None)for b,l,r in BOOKS],metadata=[pin(ROOT/p)for p in paths],excluded_books=sorted(used),development=[1206100000,1206199999],gate_plants=[1206400000,1206409999],gate_nulls=[1206450000,1206459999],Eye_parents=[1206300000,1206309999],scope='All accessible committed1180-1205 reservation book fields including supplements; all FI Kilpi, distinct from Aho; no author-independent replication claim.',Eye_imports=0))
 f=read(ROOT/'results/basemem_1203_20261108/DECODER_FREEZE1203.json')
 pins=[ROOT/'results/basemem_1203_20261108'/n for n in ['BASEMEM1203.json','DECODER_FREEZE1203.json','GATE_FREEZE1203.json','PROFILE1203.json','SELECTOR1203.json','SELECTOR_M1_STERN17.json','SELECTOR_M1_BEATTY17.json','SELECTOR_M1_COSTAS19.json']]
 pins += [ROOT/'scripts'/n for n in ['bm1203_solver.cpp','bm1203_afhost.cpp','bm1203_selftest.cpp','bm1203_models.py','bm1203_selector.py','cd1186_solver.cpp','cd1186_afhost.cpp','pm1196_null.py','pm1196_nullnative.cpp','m74g_1014_v3.py','m105_1200_supervisor.py']]
 pins += [ROOT/'generated/bm1203/bm1203_solver']
 assert pin(pins[-1])==f['engine']
 dump('PINS1206',dict(start_UTC=START.isoformat(),deadline_UTC=DEADLINE.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),packet_sha256=SHA,packet_lengths=L,packet_not_opened=True,readability_sha256=RULE,pins=[pin(p)for p in pins],workers=1,threads=1,memory_bytes=6*1024**3,owned=['scripts/bp1206_*','generated/bp1206','results/basepre_1206_20261108','notes/BASEPRE_20261108.md','notes/pending/step1206_IDEAS_ROWS.md']))
 for n in ['selector_EN.npy','selector_FI.npy']:
  shutil.copyfile(ROOT/'generated/bm1203'/n,G/n)
 for name in ['STERN17','BEATTY17','COSTAS19']:
  dump('SELECTOR_M1_'+name,dict(inherited=pin(ROOT/f'results/basemem_1203_20261108/SELECTOR_M1_{name}.json'),implementation=pin(ROOT/'scripts/bp1206_selector.py'),tables=[pin(G/n)for n in ['selector_EN.npy','selector_FI.npy']],unchanged=True))
 watch();clock('stage0_complete');checkpoint('stage0 pins reservations and read-only long-job watch')
if __name__=='__main__':main()if len(sys.argv)==1 else watch()
