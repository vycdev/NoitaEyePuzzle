"""Apply the pre-easier task-wording correction, then freeze the admitted method."""
from fl1024_common import *
def main():
 clock('stage2_qualification_recount');old=read(R/'PRICE1024.json');rows=read(R/'PILOT1024.json')['rows'];easy=read(R/'EASIER1024.json')['rows'];v=old['selected'];hard=[r for r in rows if r['variant']==v];required=[r for r in easy if r['book']in ['PG53397','PG52687','PG38133']];assert len(required)==3
 cs=[c for c in [300,600]if any(r['truth']and r['first_truth_seconds']<=c for r in hard)and all(r['truth']and r['first_truth_seconds']<=c for r in required)];C=min(cs)if cs else None
 assert read(R/'IO_REPLAY1024.json')['passed'];assert not (R/'GATE_INPUT_SEAL1024.json').exists()
 write(R/'PRICE_CONTROLLER_ORIGINAL1024.json',old)
 p=dict(old,C=C,proceed=C is not None,easier=easy,required_easier_books=[r['book']for r in required],additional_diagnostic_book='PG52989',administrative_sha256=sha(R/'ADMINISTRATIVE1024.json'),applied_task_qualification='oneoftwohard truths plus three prior-successful exposedFinnish truths; original allfourextra criterion correctedbefore easiercalls; nosearchrerun')
 write(R/'PRICE1024.json',p)
 if C:
  write(R/'PRUNE1024.json',dict(variant=v,C=C,seed=1024100000,build_sha256=sha(R/'BUILD1024.json'),engine_sha256=sha(G/f'engine_{v}'),models_sha256=sha(ROOT/'results/language_naming_1013_20261104/MODELS1013.json'),order='S: unchanged J MRV label selection and increasing origin-site order; sound suffix32768transition MAYBE bound; no language scoring or annealing',model_argument='-',unused_model_io_equivalence_sha256=sha(R/'IO_REPLAY1024.json'),controls_sha256=sha(R/'CONTROLS1024.json'),price_sha256=sha(R/'PRICE1024.json'),frozen_before_fresh_plants=True))
 clock('stage2_qualified',variant=v,C=C,proceed=C is not None)
if __name__=='__main__':main()
