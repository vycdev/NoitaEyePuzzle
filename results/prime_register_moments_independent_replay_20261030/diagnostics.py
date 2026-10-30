import subprocess,json
from pathlib import Path
from replay import HERE,BOOKS,clock,save
from pipeline_fixed import CEL,keyfile
G=HERE/'generated';p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/prime_degree_group_registers_20261030/generated');books=json.loads(BOOKS.read_text());clock('diagnostics_start');
subprocess.run([str(G/'diagnostics'),str(G/'witness_source.bin'),str(G/'witness.key'),str(G/'witness_diagnostics.json')],check=True);q=json.loads((G/'witness_diagnostics.json').read_text());assert q['pairs']==1 and q['keys'][0]['collision_forks']==1 and q['keys'][0]['joined_at_K'][0]==1
out=G/'corrected_diagnostics';out.mkdir(exist_ok=False);errors=[];checks=0
for b in books:
 keyfile([c for c in CEL if c['A']==b['A']],out/'keys.txt');bid=b['book'];subprocess.run([str(G/'diagnostics'),str(G/'corrected_first'/f'book{bid}.bin'),str(out/'keys.txt'),str(out/f'{bid}.json')],check=True);our=json.loads((out/f'{bid}.json').read_text());prod=json.loads((p/f'book{bid}_exact.json').read_text());assert our['pairs']==prod['forks'];
 for x,y in zip(our['keys'],prod['cells']):
  for field in ['collision_forks','joined_at_K']:
   if x[field]!=y[field]:errors.append({'book':bid,'id':y['id'],'field':field})
   checks+=1 if field=='collision_forks' else 32
 print('diagnostics book',bid,flush=True);clock('diagnostic_book_'+str(bid))
save(HERE/'DIAGNOSTICS_COMPARISON.json',{'status':'PASS' if not errors else 'MISMATCH','values_compared':checks,'mismatches':errors,'witness':'K=1, same initial update and later divergence'});clock('diagnostics_checkpoint');print('diagnostics',checks,'mismatches',len(errors))
