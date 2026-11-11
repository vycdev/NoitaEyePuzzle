"""Independent finite checks for widened synthetic puzzle moves and rounding."""
from hw1321_run import *

def run():
 clock('extra_correctness_before');D=np.load(G/'moves.npz');S,V=D['sites'].astype(int),D['images'].astype(int)
 assert len(set(zip(map(tuple,S),map(tuple,V))))==221474
 toyS,toyV,typ=move_enum(7);toy=[fullrow(s,v,7)for s,v in zip(toyS,toyV)];rng=np.random.default_rng(1321991);comparisons=0
 for repeat in range(24):
  W=rng.normal(size=(7,7));rs=[0,1,3,5];j=repeat%4;forbidden=(rs[j]-1)%7
  scores=np.diag(W).sum()+(W[toyS,toyV]-W[toyS,toyS]).sum(axis=1);pre=np.full(len(toyS),forbidden)
  for k in range(4):pre=np.where((toyV[:,k]==forbidden)&(toyS[:,k]!=toyV[:,k]),toyS[:,k],pre)
  allowed=~np.isin(pre,rs);brute=[]
  for row in toy:
   good=all((row[r]+1)%7!=rs[j]for r in rs);brute.append(sum(W[r,v]for r,v in enumerate(row))if good else -np.inf)
  assert np.allclose(scores[allowed],np.asarray(brute)[allowed],rtol=0,atol=1e-12)
  assert allowed.tolist()==[np.isfinite(x)for x in brute]
  assert np.argmax(np.where(allowed,scores,-np.inf))==np.argmax(brute);comparisons+=len(toy)
 own=read(R/'RESERVATIONS.json')['books'];prior=read(G/'source_audit.json');ex=[]
 p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/idprior_1319_20261111/POWER_PROTOCOL.json');assert p.exists();ex.append(pin(p))
 for rp in ('results/eyegeom_1279_20261110/SOURCES.json','results/tctime_1298_20261111/SOURCES.json','results/tctime_1298_20261111/LONGJOB_RESERVATIONS.json','results/tcreaders_1313_20261111/RESERVATIONS1313.json'):
  data=read(ROOT/rp)
  for b in data.get('books',[]):
   assert b.get('id')not in {v['id']for v in own}
   assert normalize(b.get('title',''))not in {normalize(v['title'])for v in own}
  ex.append(pin(ROOT/rp))
 dump('CORRECTNESS',dict(status='PASS',toy_vector_scores_and_legality_compared=comparisons,independent_brute_maxima=24,source_exclusion_metadata=ex,source_metadata_files=len(prior['files']),exact_W4_enumeration=True,topK_used=False))
 dump('PRECHECK_CORRECTION',dict(utc=utc(),issue='Initial compact move reconstruction overwrote card0 with padding. Caught by toy7 all-permutations equality before any plant or fit. Padding now ignored in reconstruction; exact407-element set, cycle counts,24 score/legality oracles and one-hot full-key controls are mandatory before recovery.',helper_correction='Metadata AST helper extraction now compiles into its owned caller namespace; no plant generated before source reservation succeeded.',historical_results_unchanged=True))
 clock('extra_correctness_checkpoint');print('CHECKS_PASS',flush=True)
if __name__=='__main__':run()
