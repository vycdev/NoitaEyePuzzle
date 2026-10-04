"""Preserve only this follow-up's explicitly named new artifacts."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT=Path.cwd()
OUT=ROOT/'results/feedback_fractionation_followup_v1'


def sha(data):return hashlib.sha256(data).hexdigest()
def save(path,obj):
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2)
        f.write('\n')


OUT.mkdir(exist_ok=False)
save(OUT/'preservation_STARTED.json',{'source_sha256':sha(Path(__file__).read_bytes()),
    'purpose':'Archive new sources/results byte-for-byte; no new ciphertext inference.',
    'worker_snapshot_sha256':'f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa',
    'private_or_ninth_access':False})
provenance=[]


def copy(source,dest,compress=False):
    src=ROOT/source; dst=ROOT/dest
    blob=src.read_bytes()
    dst.parent.mkdir(parents=True,exist_ok=True)
    output=gzip.compress(blob,mtime=0) if compress else blob
    with dst.open('xb') as f:f.write(output)
    if compress and gzip.decompress(output)!=blob:raise ValueError('compression changed content')
    provenance.append({'original':source,'archived':dest,'original_sha256':sha(blob),
                       'archived_sha256':sha(output),'repository_lf_sha256':sha(output if compress else output.replace(b'\r\n',b'\n')),
                       'gzip':compress})


for dirname,names in {
 'fractionation_carried_phase_v1':['scan.py','STARTED.json','result.json','COMPLETION.json','REPORT.md'],
 'fractionation_cipher_axes_v1':['run_screen.py','synthetic_controls.json','STARTED.json','input_binding.json','actual_worker_result.json','completion.json','README.md'],
 'variable_units_fullsize_control_v1':['run_control.py','STARTED.json','synthetic_case.json','worker_result.json','completion.json','README.md'],
 'third_order_feedback_algebra_v1':['audit.py','REPORT.md'],
 'feedback_model_gap_v1':['lagged_memory.py','REPORT.md'],
}.items():
    for name in names:copy(f'scratch/{dirname}/{name}',f'results/{dirname}/{name}')
copy('scratch/fractionation_carried_phase_v1/support_rows.csv','results/fractionation_carried_phase_v1/support_rows.csv.gz',True)
copy('scratch/variable_units_model_gap_v1/source_csp.py','results/variable_units_fullsize_control_v1/source_csp.py')
copy('scratch/variable_units_model_gap_v1/synthetic_controls.json','results/variable_units_fullsize_control_v1/tiny_controls.json')
copy('scratch/variable_units_fullsize_root_audit_v1.py','results/variable_units_fullsize_control_v1/root_audit.py')
for name in ['STARTED.json','result.json']:
    copy('scratch/variable_units_fullsize_root_audit_v1/'+name,'results/variable_units_fullsize_control_v1/root_audit_'+name)
copy('scratch/luna_first_eight_input_v1.json','results/feedback_fractionation_followup_v1/worker_input.json.gz',True)
if provenance[-1]['original_sha256']!='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa':raise ValueError('input identity changed')
copy('scratch/luna_breadth_brief_v3.md','results/feedback_fractionation_followup_v1/worker_brief.md')
copy('scratch/preserve_feedback_fractionation_v1.py','results/feedback_fractionation_followup_v1/preserve.py')
save(OUT/'preservation.json',{'status':'PRESERVED','files':provenance,
    'documentation_corrections':[
       'Variable-unit literal alphabet is23 characters; original README says24. No source or fixture changed.',
       'Worker99 phase report called commoncipheraxes an open followup; worker100 separately completed it for perbody reset. The jointphase+axis model remains untested.',
       'Worker100 initially misread root audit finite range as ending136; corrected on source reread: range ends914, source review PASS, no producer or audit code change.'],
    'reproduction':'Restore compressed worker snapshot and brief to original scratch paths before running archived worker scripts; restore archived scripts to recorded original locations. Gzip preserves original bytes despite Git text normalization.'})
print(json.dumps({'preserved':len(provenance),'manifest':str(OUT/'preservation.json')}))
