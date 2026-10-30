import json,sys,time,hashlib
from pathlib import Path
from independent473 import *
from controller473 import digest,dump
R=Path(__file__).resolve().parent; G=R/'generated'; sys.path.insert(0,str(G/'reference')); import experiment as ref
start=time.monotonic(); total=0
for mode,seeds in [('pilot',[473010003,473010004,473010005]),('main',list(range(473100000,473100004)))]:
 f=G/mode; audit=json.loads((f/'AUDIT.json').read_text()); seal=json.loads((f/'OUTPUT_SEAL.json').read_text())
 for seed in seeds:
  n,a=(8,3) if seed==473010003 else (20,6); p,k=make(seed,n,a)
  assert p==json.loads((f/'solver'/f'{seed}.json').read_text())
  for arm in ['own_base','own_sym','reference_base','reference_sym']:
   filename=f'{seed}_{arm}.json'; file=f/'outputs'/filename; assert digest(file)==seal[filename]; o=json.loads(file.read_text()); row=next(x for x in audit if x['seed']==seed and x['arm']==arm)
   assert row['status']==o['status'] and row['unseen']==unseen(p)
   if o['status']!='SAT': continue
   got=(tuple(o['key']['deck']),tuple(map(tuple,o['key']['actions']))); assert physical(p,got)==p['cipher']; assert row['exact_key']==(got==k)
   assert row['canonical_key']==((canonical(got[0],unseen(p)),got[1])==(canonical(k[0],unseen(p)),k[1]))
   supplied=k if mode=='pilot' and seed==473010004 else None
   if arm.startswith('own'):
    e=Encoding(p,arm.endswith('sym'),supplied); cs=e.cnf; top=e.top
   else:
    sk={'deck':list(k[0]),'actions':[list(x) for x in k[1]]} if supplied else None
    e=ref.engine(p,'variant' if arm.endswith('sym') else 'baseline',sk,build_only=True); cs=e['clauses']; top=e['pool'].top
   h=hashlib.sha256(); h.update(f'p cnf {top} {len(cs)}\n'.encode())
   for c in cs: h.update((' '.join(map(str,c))+' 0\n').encode())
   assert h.hexdigest()==digest(file.with_suffix('.cnf')); assert row['clauses']==len(cs) and row['variables']==top; total+=1; del e,cs
# Results and prose are deterministic functions of the sealed audit rows.
rows=json.loads((G/'main'/'AUDIT.json').read_text()); assert rows==json.loads((R/'MAIN.json').read_text())['rows']
lines=['| Seed | Unseen labels | Independent base / symmetry | Reference base / symmetry |','| --- | --- | --- | --- |']
for seed in range(473100000,473100004):
 rr={r['arm']:r for r in rows if r['seed']==seed}; u=rr['own_base']['unseen']; f=lambda a:f"{rr[a]['status']} {rr[a]['seconds']:.3f}s"
 lines.append(f"| {seed} | {','.join(map(str,u)) if u else 'none'} | {f('own_base')} / {f('own_sym')} | {f('reference_base')} / {f('reference_sym')} |")
table='\n'.join(lines)+'\n'; (R/'TABLE.md').write_text(table)
dump(R/'FINAL_AUDIT.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'cnfs_byte_hash_verified':total,'sealed_output_status_and_key_grades_rebuilt':True,'main_table_sha256':hashlib.sha256(table.encode()).hexdigest(),'elapsed_s':time.monotonic()-start})
print('CNF hashes verified:',total)
