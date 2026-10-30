#!/usr/bin/env python3
"""Post-seal physical witness replay and changed-tree consumer control."""
import json,shutil,sys
from pathlib import Path
from controls543 import comp,inv,legal
from run543 import trees
from consumer543 import same_trees
P=Path(__file__).resolve().parent;G=P/'generated';d=json.loads((P/'PATTERNS.json').read_text());verified=0
for ns,blob in d.items():
 n=int(ns)
 for bits,row in blob['patterns'].items():
  if not row['labelled']:assert row['u0'] is None and row['u1'] is None;continue
  a=tuple(map(int,row['u0'].strip(',').split(',')));b=tuple(map(int,row['u1'].strip(',').split(',')));assert legal((a,b),(0,1))
  x=tuple(range(n));y=x;x=comp(x,a);y=comp(y,b);observed=''
  for _ in range(8):
   observed+=str(int(x[0]==y[0]));assert (inv(x)[y[0]]==0)==(x[0]==y[0]);x=comp(x,a);y=comp(y,a)
  assert observed==bits;verified+=1
m=G/'tree_mutant';shutil.copytree(G/'tree2',m);f=m/'theorem_report.json';f.write_text(f.read_text()+'\n');(m/'tree_manifest.json').write_text(json.dumps(trees(m),sort_keys=True,indent=2)+'\n')
try:same_trees(trees(G/'tree1'),trees(m))
except AssertionError:rejected=True
else:raise AssertionError('changed, rehashed rebuild survived')
(P/'EXPORT_CHECK.json').write_text(json.dumps({'physical_witness_replays':verified,'changed_rehashed_real_tree_rejected':rejected},indent=2)+'\n');print('physical witnesses',verified,'changed rehashed actual tree rejected')
