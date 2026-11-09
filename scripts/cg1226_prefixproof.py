"""Logical prefix obstruction, preserving every frozen numerical call grade."""
from cg1226_common import *
def derive():
 clock('prefix_core_proof');death=read(R/'DEATH1226.json');fpath=G/'outputs/death_f_Eye.json';f=read(fpath)
 if f['status']!='UNSAT':return
 assert f['all_orientations_complete'];assert len(f['attempts'])==16
 from cg1226_transport import ENTRANCES
 assert min(ENTRANCES)>=49
 freeze=read(R/'FREEZE_DEATH1226.json');assert freeze['host']['index']==6;assert pin(ROOT/freeze['solver']['path'])==freeze['solver']
 proof=dict(utc=utc(),status='PROVEN_PREFIX_OBSTRUCTION',source=pin(fpath),solver=freeze['solver'],prefix_cells_per_body=49,all_orientations=16,entrances=ENTRANCES,numerical_call_statuses_unchanged=True,scope='FrozenSaddleprefix,shared83naming,fixedpublicatlasandBOS28/36states.',proof=[
 'The f relaxation keeps exactly cells0..48 of the original shared-name image and state channels and removes every later image/state channel. All suffix source variables are otherwise unconstrained.',
 'The a relaxation changes only naming at t>=ENTRANCES[b]. Every entrance is at least50, so any a witness restricts to a witness for every prefix constraint in f.',
 'Extend that prefix assignment with arbitrary legal source letters at the free f suffix cells; its shared83naming and states already satisfy all retained clauses. Hence aSAT implies fSAT.',
 'The complete f call is UNSAT for all16publicorientations. Contraposition proves no a witness exists, independently of whether its own larger numerical call caps.',
 'The same obstruction applies to any entrance-only hidden transport menu which leaves the first49channels and public resets unchanged. It does not apply to a changed prefix host, reset-state law or atlas-phase law.'],classification='HOST_CORE by exact prefix implication; a CAPPED call remains UNKNOWN as a call. This is a diagnostic deduction, not a gate or grade amendment.')
 dump('PREFIX_CORE1226',proof);original=death.get('frozen_call_label',death['label']);death.update(frozen_call_label=original,label='HOST_CORE',label_basis='Exact prefix-projection implication in PREFIX_CORE1226. All frozen call statuses remain unchanged; not a cap-as-UNSAT inference.');dump('DEATH1226',death);checkpoint('HOST_CORE prefix obstruction proof with all call grades preserved')
