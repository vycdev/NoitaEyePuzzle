"""Administrative pins and source reservations; never opens Eye packets."""
from bm1203_common import *
BOOKS=[(43,'EN','panel'),(158,'EN','panel'),(13564,'FI','panel'),(47199,'FI','panel'),(140,'EN','pilot'),(13768,'FI','pilot'),(105,'EN','calibration'),(13920,'FI','calibration'),(161,'EN','gate'),(215,'EN','gate'),(8494,'FI','gate'),(55248,'FI','gate')]
def watch():
 status=subprocess.run([str(Path('/Users/vycdev/eyeloop/longjob_runner.sh')),'status'],capture_output=True,text=True,timeout=20)
 log=Path('/Users/vycdev/eyeloop/longjob/job.log');tail=subprocess.check_output(['tail','-n','15',str(log)],text=True,timeout=10).strip()
 p=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-m1family_1200/results/m1family_1200/generated/PROGRESS.json');x=read(p)
 row=dict(utc=utc(),status=status.stdout.strip(),status_returncode=status.returncode,log_tail=tail,updated_utc=x['updated_utc'],phase=x['phase'],completed_calls=len(x['completed']),absorbed_in_step_calls=sum(bool(c.get('absorbed_in_step'))for c in x['completed'].values()),new_completed_calls=sum(not c.get('absorbed_in_step',False)for c in x['completed'].values()),auxiliary_parent_calls=sum(k.startswith('parent_')for k in x['completed']),completed_by_status=dict(collections.Counter(c['status']for c in x['completed'].values())),active=list(x['active']),Eye_call_verdicts={k:{a:b for a,b in c.items()if a in ['status','seconds','cap']}for k,c in x['completed'].items()if k.startswith('eye_')},Eye_imports=x.get('Eye_imports'),design_verdicts={k:{phase:{a:b for a,b in v.items()if a in ['status','plant_successes','readable_Eye']}for phase,v in d.items()if isinstance(v,dict)}for k,d in x['designs'].items()},read_only=True)
 p=R/'JOBWATCH1203.json';old=read(p)['observations']if p.exists()else[];dump('JOBWATCH1203',dict(observations=old+[row]));print(json.dumps(row),flush=True)
def main():
 clock('stage0_start');paths=subprocess.check_output(['git','ls-files','*RESERVATIONS*'],text=True).splitlines();paths=[p for p in paths if re.search(r'RESERVATIONS.*(?:118\d|119\d|120[0-2])\.json$',p)]
 used=set()
 def gather(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if 'book'in k.lower():
     if isinstance(v,int):used.add(v)
     elif isinstance(v,list):
      for a in v:
       if isinstance(a,int):used.add(a)
       elif isinstance(a,dict)and isinstance(a.get('book'),int):used.add(a['book'])
    gather(v)
  elif isinstance(x,list):
   for a in x:gather(a)
 for p in paths:gather(read(ROOT/p))
 assert len({b for b,_,_ in BOOKS})==len(BOOKS) and not used&{b for b,_,_ in BOOKS}
 dump('RESERVATIONS1203',dict(books=[dict(book=b,language=l,role=r)for b,l,r in BOOKS],metadata=[pin(ROOT/p)for p in paths],excluded_books=sorted(used),development=[1203100000,1203199999],gate_plants=[1203400000,1203409999],gate_nulls=[1203450000,1203459999],Eye_parents=[1203300000,1203309999],tail=[1203600000,1203699999],source_scope='Disjoint explicit book fields across accessible1180-1202 committed reservations, including all supplements and1201/1202. Distinct role books; no universal historical book-independence claim. All Finnish sources Juhani Aho, author transfer limited.',Eye_bytes_read=False))
 f=read(ROOT/'results/coldecay_1186_20261108/DECODER_FREEZE1186.json');bp=ROOT/f['binary']['path'];assert pin(bp)==f['binary']
 pins=['scripts/cd1186_solver.cpp','scripts/cd1186_afhost.cpp','results/coldecay_1186_20261108/DECODER_FREEZE1186.json','scripts/rg1199_selector.py','results/rgate_1199_20261108/SELECTOR1199.json','scripts/pm1196_null.py','scripts/pm1196_nullnative.cpp','scripts/m101_1175_models.py','results/phasewide_1176_20261107/BASE_GATE_FREEZE1176.json','results/phasewide_1176_20261107/BASE_SELECTION1176.json','scripts/m74g_1014_v3.py','results/colred_1197_20261108/PANEL_FREEZE1197.json','scripts/m105_1200_supervisor.py']
 dump('PINS1203',dict(start_UTC=START.isoformat(),deadline_UTC=DEADLINE.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),packet_sha256=SHA,packet_lengths=L,packet_order=NAMES,packet_not_opened=True,cd1186_binary=pin(bp),inherited=[pin(ROOT/p)for p in pins],readability_rule_sha256=RULE,workers=1,library_threads=1,memory_cap_bytes=6*1024**3,restriction='Task writes only bm1203 scripts, generated/bm1203, results/basemem_1203_20261108, note and own pending file. No old engine/model imports with write side effects.'))
 watch();clock('stage0_complete');checkpoint('stage0 pins reservations and read-only jobwatch')
if __name__=='__main__':main()if len(sys.argv)==1 else watch()
