"""Mechanical field repair; preserve frozen protocol/source and all selections."""
import importlib.util, json, sys
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('step102_frozen',OUT/'run.py')
run=importlib.util.module_from_spec(spec);spec.loader.exec_module(run)
original_verify=run.verify
def corrected_verify():
    p=original_verify()
    correction=run.read(OUT/'CORRECTION.json')
    assert run.pin(OUT/'correction.py')==correction['driver_pin']
    assert p['prefix']=='s100-'
    p['prefix']=[p['opening_pair_matrix'][i][j] for i in range(9) for j in range(i+1,9)]
    assert p['prefix']==correction['corrected_prefix']
    return p
run.verify=corrected_verify
if __name__=='__main__':
    if sys.argv[1]=='record':
        p=original_verify()
        correction=dict(recorded_utc=run.dt.datetime.now(run.dt.timezone.utc).isoformat(),frozen_protocol_sha256=run.pin(OUT/'PROTOCOL.json')['sha256'],driver_pin=run.pin(OUT/'correction.py'),
            error='Freeze loop reused variable prefix for cohort-name prefix. The diagnostic field prefix became string s100- instead of the opening LCP vector. The independently frozen opening_pair_matrix and mechanically derived clusters/cuts were correct. Pilot aborted at first edited-control opening assertion before any edited packet was scored.',
            corrected_prefix=[p['opening_pair_matrix'][i][j] for i in range(9) for j in range(i+1,9)],
            rule='Replace only in-memory prefix assertion field by the i<j flattening of already-frozen opening_pair_matrix. Frozen files remain byte-identical. No score, cut, source, split, random seed, pilot selection, repair procedure, threshold or reading changes. Replay exactly the same selection and control construction.',
            impact='Eye reconciliation, cohort authentication, all cut statistics and first60 oracle checks unaffected: none used the erroneous diagnostic field. False-positive calculations had run internally before abort; no parameter changes or reselection are permitted. Pilot selection receipt retained byte-identically.',
            retained_selection_pin=run.pin(OUT/'PILOT_SELECTION.json'))
        run.save('CORRECTION.json',correction);run.clock('Stage2 mechanical prefix-field correction recorded')
    else:
        getattr(run,sys.argv[1])()
        if sys.argv[1]=='pilot':assert run.pin(OUT/'PILOT_SELECTION.json')==run.read(OUT/'CORRECTION.json')['retained_selection_pin']
