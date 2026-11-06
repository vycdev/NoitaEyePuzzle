"""Stage3-only independent core recount and strict Eye-parent-null seed replay."""
from dd1104_common import *
import dd1104_independent as ind

def main():
 clock('stage3_core_replay_before');seal=read(R/'EYE_NULL_SEAL1104.json');fp=R/'EYE_LEGALITY_FREEZE1104.json';f=read(fp)
 for p in f['files']:assert sha(ROOT/p['path'])==p['sha256']
 parent=read(ROOT/seal['parent']['path'])['ciphertext'];packets={'Eye':parent}
 from dd1104_source import make_null
 from dd1104_models import recipe
 nulls=[]
 for z in seal['nulls']:
  child,cert=make_null(recipe('PORT10'),parent,z['seed'],truth=None);assert child==read(ROOT/z['input']['path'])['ciphertext'];assert canon(cert)==canon(read(ROOT/z['certificate']['path']));packets['null'+str(z['i'])]=child;nulls.append(dict(i=z['i'],seed=z['seed'],changes=cert['changes'],exact=True))
 rows=[];counts=collections.Counter()
 for row in read(R/'EYE_DOMAIN1104.json')['rows']:
  assert row['verdict']=='EYE_DOMAIN_DEAD';p=ROOT/row['core_certificate']['path'];assert sha(p)==row['core_certificate']['sha256'];old=read(p);ct=packets[row['packet']];core=[(q['body_index'],q['position'],q['glyph'])for q in row['core']['facts']];assert all(ct[b][t]==g for b,t,g in core)
  m=ind.public_model(row['recipe']);tables=ind.occupied(m,list(map(len,ct)));sets=[tables[b][t]for b,t,g in core];assert len(sets)==2 and not(sets[0]&sets[1]);new=ind.verify_core(m,ct,core);assert canon(new)==canon(old['independent_certificate'])
  # A second physical derivation uses Boolean reachability matrices of each
  # card's position under inverse public actions, with no origin-deck arrays.
  n=m['n'];reached=[{s}for s in range(n)];bytime=[]
  for t in range(max(q[1]for q in core)+1):
   possible={s for s in range(n)if reached[s]&set(m['bank'])};bytime.append(possible)
   reached=[{U.index(pos)for U in m['actions']for pos in positions}for positions in reached]
  assert all(bytime[t]==sites for (b,t,g),sites in zip(core,sets))
  counts[row['recipe']]+=1;rows.append(dict(packet=row['packet'],recipe=row['recipe'],core=row['core'],origin_sets=[sorted(s)for s in sets],origin_set_sizes=list(map(len,sets)),intersection=[],removal_witnesses=2,independent=True))
 out=G/'outputs/all_core_replay1104.json';write(out,dict(rows=rows));write(R/'CORE_REPLAY1104.json',dict(status='PASS',core_count=len(rows),facts=2*len(rows),single_deletion_physical_witnesses=2*len(rows),per_recipe=dict(counts),two_separate_physical_reachability_derivations=True,strict_Eye_null_seed_replays=nulls,artifact=pin(out),Eye_naming_selection=False,Eye_source_text_output=False))
 clock('stage3_core_replay_complete',cores=len(rows));checkpoint('stage3 independently replay all cores and strictnull seeds')
if __name__=='__main__':main()
