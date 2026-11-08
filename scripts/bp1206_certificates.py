"""Compact complete-witness equivalence receipts for already sealed pilots."""
from bp1206_common import *
from bp1206_models import *
from bp1206_selector import select
rows=[]
for name in ['M1_STERN17','M1_BEATTY17','M1_COSTAS19']:
 if not(R/f'PILOT_OUTPUT_SEAL_{name}.json').exists():continue
 for i in range(2):
  tag=f'pilot_{name}_{i}';seal=read(G/f'outputs/{tag}.seal.json')
  if seal['resource']['reason']!='EXIT'or not seal['output']:continue
  o=read(ROOT/seal['output']['path'])
  if o['status']!='SAT':continue
  a=read(G/f'answers/{tag}.json');q,s=select(o,a['config'],a['ciphertext']);valid(q,a['config'],a['ciphertext']);assert replay(a['config'],a['key'],a['sigma'],a['plaintext'])==a['ciphertext']
  diffs=[dict(body=NAMES[b],zero_based_cell=t,planted=ABC[x],returned=ABC[y])for b,(ra,rb)in enumerate(zip(a['plaintext'],q['plaintext']))for t,(x,y)in enumerate(zip(ra,rb))if x!=y]
  rows.append(dict(tag=tag,characters=1027,correct=1027-len(diffs),differences=diffs,planted_witness=pin(G/f'answers/{tag}.json'),returned_witness=seal['output'],selection=s,all9bodies_exact_independent_reencryption=True,every_residual_certified_ciphertext_equivalent=True,proof='Two complete legal key/plaintext witnesses independently produce the identical full nine-body ciphertext; therefore every listed difference lies in that ciphertext-equivalence class.'))
dump('EQUIVALENCE_CERTIFICATES1206',dict(rows=rows,only_completed_pair_answers_used=True,Eye_imports=0,owner_gate_credit=False))
print('CERTIFICATES',len(rows),'residuals',sum(len(r['differences'])for r in rows),flush=True)
