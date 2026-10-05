"""Archive this turn's completed named artifacts without altering their bytes."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT=Path.cwd()
OUT=ROOT/'results/variable_units_joint_followup_v1'
OUT.mkdir(exist_ok=False)


def sha(blob):return hashlib.sha256(blob).hexdigest()
def save(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,indent=2);f.write('\n')


save(OUT/'preservation_STARTED.json',{'source_sha256':sha(Path(__file__).read_bytes()),
      'purpose':'Preserve completed new worker sources and results. No new Eye input read or inference.'})
records=[]


def copy(source,destination,compress=False):
    src=ROOT/source;dst=ROOT/destination
    blob=src.read_bytes();raw=gzip.compress(blob,mtime=0) if compress else blob
    dst.parent.mkdir(parents=True,exist_ok=True)
    with dst.open('xb') as f:f.write(raw)
    if compress and gzip.decompress(raw)!=blob:raise ValueError('gzip')
    records.append({'original':source,'archived':destination,'original_sha256':sha(blob),
         'archived_sha256':sha(raw),'repository_lf_sha256':sha(raw if compress else raw.replace(b'\r\n',b'\n')),
         'gzip':compress})


menus={
 'fractionation_joint_phase_axes_v1':['scan.py','STARTED.json','result.json','COMPLETION.json','REPORT.md'],
 'plaintext_memory_lag2_design_v1':['audit.py','REPORT.md'],
 'plaintext_memory_lag2_actual_v1':['audit.py','STARTED.json','FAILURE.json'],
 'plaintext_memory_lag2_actual_v1/attempt_02':['audit.py','STARTED.json','controls.json','result.json','COMPLETION.json'],
 'variable_units_constraint_design_v1':['audit_calibration.py','independent_calibration_audit.json','README.md','gap_pruning_controls.py'],
 'variable_unit_natural_audit_v1':['audit.py','result.json','REPORT.md'],
 'variable_unit_natural_calibration_v1':['run.py','STARTED.json','EN_worker_error.txt','FI_worker_error.txt'],
 'variable_unit_natural_calibration_v2':['run.py','STARTED.json','EN_result.json','FI_result.json'],
}
for folder,names in menus.items():
    for name in names:copy(f'scratch/{folder}/{name}',f'results/{folder}/{name}')
copy('scratch/fractionation_joint_phase_axes_v1/support_rows.u8','results/fractionation_joint_phase_axes_v1/support_rows.u8.gz',True)
copy('scratch/preserve_variable_joint_followup_v1.py','results/variable_units_joint_followup_v1/preserve.py')
save(OUT/'preservation.json',{'status':'COMPLETED_ARTIFACTS_PRESERVED','files':records,
    'limits':'Independent lag2 audit and natural/fullsource followups still separate pending artifacts; no completion inferred here.',
    'uncompleted_control':'gap_pruning_controls.py is preserved as an uncompleted experiment, not supporting evidence; termination receipt will be added separately.'})
print(json.dumps({'preserved':len(records)}))
