from hv1201_common import *
def main():
 clock('stage0')
 subprocess.run(['git','pull','--rebase','origin','main'],check=True)
 paths=[p for p in subprocess.check_output(['git','ls-files','*RESERVATIONS*'],text=True).splitlines()if re.search(r'RESERVATIONS(?:_SUPPLEMENT)?(?:11(?:8\d|9\d)|1200)\.json$',p)]
 used=set()
 def gather(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if 'book'in k.lower():
     if type(v)==int:used.add(v)
     if isinstance(v,list):used.update(y for y in v if type(y)==int)
    gather(v)
  elif isinstance(x,list):
   for y in x:gather(y)
 for p in paths:gather(read(ROOT/p))
 # Candidate books validated by the fetch stage before any plant draw.
 books=[dict(book=b,language=l,role=role)for b,l,role in [(768,'EN','plant'),(1260,'EN','plant'),(4300,'EN','plant'),(41,'EN','calibration'),(13164,'FI','plant'),(13165,'FI','plant'),(13174,'FI','plant'),(12612,'FI','calibration')]]
 assert not used&set(x['book']for x in books)
 write(R/'RESERVATIONS1201.json',dict(books=books,metadata=[pin(p)for p in paths],excluded_books=sorted(used),development=[1201100000,1201199999],gate_plants=[1201400000,1201449999],gate_nulls=[1201450000,1201499999],Eye_parents=[1201300000,1201300004],tail=[1201600000,1201699999],scope='Disjoint explicit book fields in committed1180-1200 reservations; no global unseen-source claim.',Eye_bytes_read=False))
 pins=['results/rgate_1199_20261108/'+s for s in ('DECODER_FREEZE1199.json','GATE_FREEZE1199.json','FREEZE1199.json','SELECTOR1199.json','READABILITY1199.json')]+['scripts/rg1199_null.py','scripts/rg1199_nullnative.cpp','scripts/pm1196_baseline.cpp','scripts/cd1186_cached.cpp']
 pins=[p for p in pins if(ROOT/p).exists()]
 binary=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/rg1199/rg1199_old');assert pin(binary)['sha256']==read(ROOT/'results/rgate_1199_20261108/DECODER_FREEZE1199.json')['binary']['sha256'];shutil.copyfile(binary,G/'old');(G/'old').chmod(0o755)
 write(R/'PINS1201.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),packet_sha256=SHA,readability_sha256=RULE,pins=[pin(p)for p in pins],binary=pin(G/'old'),S1199_tables=[pin(Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/rg1199')/f'selector_{l}.npy')for l in('EN','FI')],workers=2,threads_each=1,child_memory=6*1024**3,Eye_bytes_read=False,independent_implementation='No cd1186/pm1196 solver source content read before independent solver is written; model replay and mathematical permutation definitions only.'))
 pending=subprocess.check_output(['git','ls-files','notes/pending/*_IDEAS_ROWS.md'],text=True).splitlines();fold=[]
 with(ROOT/'notes/IDEAS.md').open('ab')as f:
  for p in pending:
   raw=(ROOT/p).read_bytes();f.write(b'\n\n'+raw);fold.append(pin(p));(ROOT/p).unlink()
 write(R/'LEDGER_FOLD1201.json',dict(rows=fold,byte_exact=True))
 (ROOT/'notes/HOSTVAR_20261108.md').write_text('# HOSTVAR — step 1201, lane 1\n\nStart 2026-11-08 14:19:00 UTC; hard deadline18:19:00 UTC. Stage0 pins and reservations recorded before any Eye byte. Independent M1-3 re-proof and host variants are in progress. No readable text has appeared.\n')
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
 checkpoint('stage0 pins reservations and byte-exact pending ledger fold')
if __name__=='__main__':main()
