"""Preserve named completed followups; never run an experiment."""
from pathlib import Path
import hashlib,json

ROOT=Path.cwd()
OUT=ROOT/'results/variable_units_joint_followup_v1'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,indent=2);f.write('\n')
save(OUT/'audit_preservation_v2_STARTED.json',{'source_sha256':sha(Path(__file__).read_bytes()),
    'purpose':'Preserve completed named independent audits, failed attempts, errata, and inconclusive full-source calibration. No Eye input read or new inference.'})
menus={
 'plaintext_memory_lag2_independent_v1':['kernel.py','README.md'],
 'plaintext_memory_lag2_independent_v1/attempt_001':['audit.py','compare.py','freeze_started.py','STARTED.json','result.json','INDEPENDENT_AUDIT.json','COMPLETION.json'],
 'variable_unit_natural_full_audit_v1':['audit.py','STARTED.json','FAILURE.json'],
 'variable_unit_natural_full_audit_v1/attempt_02':['audit.py','STARTED.json','FAILURE.json'],
 'variable_unit_natural_full_audit_v1/attempt_03':['audit.py','STARTED.json'],
 'variable_unit_natural_full_audit_v1/attempt_04':['audit.py','STARTED.json','result.json'],
 'variable_unit_natural_errata_v1':['errata.json'],
 'variable_unit_fullsource_scaling_v1':['run.py','STARTED.json','EN_STARTED.json','FI_STARTED.json','EN_result.json','FI_result.json'],
 'variable_unit_lazy_chain_v1':['original_solver.py','lazy_solver.py'],
}
records=[]
for folder,names in menus.items():
    for name in names:
        src=ROOT/'scratch'/folder/name;dst=ROOT/'results'/folder/name
        raw=src.read_bytes();dst.parent.mkdir(parents=True,exist_ok=True)
        if dst.exists():
            if dst.read_bytes()!=raw:raise ValueError('Existing archive differs: '+str(dst))
        else:
            with dst.open('xb') as f:f.write(raw)
        records.append({'original':src.relative_to(ROOT).as_posix(),'archived':dst.relative_to(ROOT).as_posix(),
            'bytes':len(raw),'sha256':sha(raw),'repository_lf_sha256':sha(raw.replace(b'\r\n',b'\n'))})
save(OUT/'unfinished_control_observation.json',{
 'artifact':'results/variable_units_constraint_design_v1/gap_pruning_controls.py',
 'result':'UNKNOWN_NO_RESULT_OR_HISTORICAL_TERMINATION_RECEIPT',
 'present_process_observation':{'tool_chunk':'43812e','exit_code':0,
 'query':'Win32_Process for python.exe/pythonw.exe with CommandLine matching *gap_pruning_controls.py*',
 'matching_processes':0,'scope':'One present-time observation in preceding goal turn; does not prove historical termination or completion.'},
 'earlier_default_query':{'tool_chunk':'4a0ebc','result':'AccessDenied; no observation'},
 'lazy_v1':'Only two prototype source files existed after continuation; no STARTED or control result. Preserved as unfinished, not evidence.',
 'natural_audit_attempt03':'STARTED and source exist but no terminal receipt; failure reason unknown.',
 'worker_recovery':'Authoritative collaboration.list_agents at continuation returned only root. Three fresh workers were created to continue/audit; no old numeric experiment was restarted.'})
save(OUT/'audit_preservation_v2.json',{'status':'PRESERVED','files':records})
print(json.dumps({'files':len(records)}))
