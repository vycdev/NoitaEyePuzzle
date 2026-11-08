"""Exact-path source pins and source/seed reservations before any plant."""
from pm1196_harness import *
def main():
 clock('stage0_start')
 roots={'1186':ROOT.parent/'NoitaEyePuzzle-lane3','1189':ROOT.parent/'NoitaEyePuzzle-lane3','1191':ROOT.parent/'NoitaEyePuzzle','1192':ROOT.parent/'NoitaEyePuzzle'}
 names={'1186':['scripts/cd1186_solver.cpp','scripts/cd1186_solver_fullfirst.cpp','scripts/cd1186_afhost.cpp','notes/COLDECAY_20261108.md'], '1189':['scripts/mg1189_selftest.cpp','scripts/mg1189_model.py','scripts/mg1189_driver.py','notes/M1GATE_20261108.md'],'1191':['scripts/pp1191_solver.cpp','scripts/pp1191_build.py','notes/PHASEPROP_20261108.md'],'1192':['scripts/nf1192_solver.cpp','scripts/nf1192_build.py','notes/NAMEFIRST_20261108.md']}
 pins=[]
 for step,paths in names.items():
  for path in paths:
   other=roots[step]/path;p=ROOT/path;assert other.read_bytes()==p.read_bytes(),(step,path)
   pins.append(dict(step=step,local=pin(p),other_path=str(other),equal=True))
 binaries=[]
 for step,name in [('1186','cd1186'),('1189','mg1189'),('1191','pp1191'),('1192','nf1192')]:
  p=roots[step]/f'generated/{name}/{name}_solver'
  binaries.append(dict(step=step,path=str(p),exists=p.exists(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()if p.exists()else None))
 metadata=[ROOT/f'results/{name}/{file}'for name,file in [('coldecay_1186_20261108','RESERVATIONS1186.json'),('m1gate_1189_20261108','RESERVATIONS1189.json'),('phaseprop_1191_20261108','RESERVATIONS1191.json'),('namefirst_1192_20261108','RESERVATIONS1192.json')]]
 used=[]
 for p in metadata:
  for x in read(p)['books']:used.append(x['book']if isinstance(x,dict)else x)
 books=[dict(book=2701,language='EN'),dict(book=1342,language='EN'),dict(book=5186,language='FI'),dict(book=14981,language='FI')]
 assert all(x['book']not in used for x in books)
 write(R/'PINS1196.json',dict(start_utc=START.isoformat(),deadline_utc=DEADLINE.isoformat(),pins=pins,binaries=binaries,metadata=[pin(p)for p in metadata],workers=2,library_threads=1,memory_bytes=6*1024**3,Eye_bytes_read=False,python_PATH_correction='python absent from shell PATH; absolute owner venv interpreter used.'))
 write(R/'RESERVATIONS1196.json',dict(books=books,held_out_from=[1186,1189,1191,1192],prior_books=sorted(set(used)),dev=[1196100000,1196109999],faults=[1196010000,1196019999],exposed=[1196200000,1196209999],fresh=[1196210000,1196299999],gate=[1196400000,1196400003],nulls=[1196450000,1196450003],Eye_parent_nulls=[1196300000,1196300003],iid=[1196600000,1196609999],tail=[1196700000,1196799999],separation='Procedural input/answer/output files, single executor; no independent or OS-enforced blinding.',Eye_bytes_read=False))
 rows=[]
 for mode,cap,memory,expected in [('exit',3,6*1024**3,'EXIT'),('memory',3,32*1024**2,'MEMORY'),('time',.5,6*1024**3,'TIME')]:
  m=child(['scripts/pm1196_supertest.py',mode],cap,'supervisor_'+mode,memory=memory);assert m['reason']==expected and m['reaped'];rows.append(m)
 write(R/'SUPERVISOR_SELFTEST1196.json',dict(status='PASS',rows=rows,wait4_sole_reaper=True))
 clock('stage0_complete');checkpoint('stage 0 pins reservations and supervisor controls')
if __name__=='__main__':main()
