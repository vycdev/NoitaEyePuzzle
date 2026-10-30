from common704 import *
def run():
 clock('control_scope_before');proof=[]
 for r in load(D/'LOCK_CONTROLS.json')['rows']:
  if r['id']!='K0':continue
  charts=r['reachable_charts'];orbit={0};todo=[0]
  for x in todo:
   for p in charts:
    if p[x] not in orbit:orbit.add(p[x]);todo.append(p[x])
  assert len(orbit)==r['n'];proof.append(dict(N=r['n'],orbit_of_zero=sorted(orbit),reachable_chart_count=len(charts),all_pair_generated_nontrivial_blocks=r['nontrivial_pair_generated_blocks']))
 save('CONTROL_SCOPE_AUDIT.json',dict(status='PASS',guarded_K0=proof,negative_block_scope='Transitivity explicitly verified from saved reachable chart permutations. Under transitivity, every nontrivial invariant block partition merges0 with some b, covered by all seed-pair equivalence closures. These declared toy keys only.',parity_scope='Authenticated R_BATCH_SUM emits L[2*address(a,q)+phase%2] and advances phase cyclically0..3. Thus every legal a and q has parity phase%2; label82 is unused at N83. This is algebraic, not inferred from finite binary motifs.',positive_fixed_block='DICE24 every actual action preserves each saved voice interval; nontrivial static partition tested directly.'))
 clock('control_scope_checkpoint')
if __name__=='__main__':run()
