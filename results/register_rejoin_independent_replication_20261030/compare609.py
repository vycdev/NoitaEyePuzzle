import json,collections,pathlib,subprocess
import independent609 as x
G=x.G; root=x.P; d=json.loads((G/'domain.json').read_text()); own=json.loads((G/'census.json').read_text()); ws=json.loads((G/'witnesses.json').read_text())
reference=json.loads(subprocess.check_output(['git','show','006ebf1a:results/delayed_register_rejoin_census_20261030/SUMMARY.json']))
for field in ['cell_event_prefix_counts','cell_tuple_existence_counts','common_fixed_lag6_counts']:
 assert own[field]==reference[field],field
for a,b in zip(d['cells'],reference['domain']['cells']):
 assert all(a[k]==b[k] for k in ['cell','visited','reachable','covered','legal','collision']),(a,b)
for cell,table in own['cell_event_prefix_counts'].items():
 assert all(not ((k.startswith('C:K=') and k.split(':')[1] not in ['K=1','K=inf'])) for k in table)
# Physical table validation: composition/covariance, reachable full coverage, no doubles, faithful nonabelian actions.
for m in d['machines']:
 O=m['outputs']; T=m['transitions']; A=m['action']; n=m['labels']; mm=len(O[0])
 assert x.reachable(T) and len({v for row in O for v in row})==n and len(set(map(tuple,A)))==6
 assert x.compose(A[1],A[2])!=x.compose(A[2],A[1])
 assert all(len(set(row))==mm for row in O)
 assert all(O[x.M[g][h]][i]==A[g][O[h][i]] for g in range(6) for h in range(6) for i in range(mm))
 assert all(T[g][i]==x.M[g][m['updates'][i]] for g in range(6) for i in range(mm))
 assert all(O[g][i]!=O[T[g][i]][j] for g in range(6) for i in range(mm) for j in range(mm))
# Replay every own event witness, preserving C lag-six versus D six-update censoring.
for label,w in ws.items():
 m=d['machines'][w['machine_index']]; a,b=w['words']; st,ou=x.trace(m,a,b); typ,K,R=label.split(':'); K=K[2:]; R=R[2:]
 ks=next((i for i in range(1,len(st[0])) if st[0][i]==st[1][i]),None)
 rs=next((i for i in range(1,len(ou[0])) if ou[0][i]==ou[1][i]),None)
 if typ=='C':
  assert a[0]!=b[0] and a[1:]==b[1:]
  assert (str(ks) if ks else 'inf')==K,(label,w,st)
  assert (str(rs) if rs else 'inf')==R,(label,w,ou)
 else:
  assert a[0]!=b[0]
  assert (str(ks) if ks else 'inf')==K,(label,w,st)
  actual=str(rs) if rs else (K if K!='inf' else 'inf')
  assert actual==R,(label,w,ou)
# Cross totals and strict witness paths.
assert sum(c['visited'] for c in d['cells'])==34590
assert len(d['machines'])==570 and len(ws)==35
x.dump('comparison.json',{'domain_cells':len(d['cells']),'visited':34590,'legal':570,'all_cell_counts_existence_fixed_horizon_match':True,'own_witnesses_replayed':len(ws),'physical_machine_checks':570})
print('comparison PASS 12 cells 35 witnesses')
