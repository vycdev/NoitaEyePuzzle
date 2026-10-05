"""Snapshot explicitly named completed evidence and its exact original bytes."""
from pathlib import Path
import gzip,hashlib,io,json,tarfile

ROOT=Path.cwd()
OUT=ROOT/'results/variable_units_joint_followup_v1'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')

save(OUT/'final_preservation_STARTED.json',{'source_sha256':sha(Path(__file__).read_bytes()),
    'purpose':'Preserve completed scientific evidence and failed attempts; no experiment or Eye input read.'})
worker_folders=[
    'variable_unit_lazy_chain_v2','variable_unit_lazy_audit_v2',
    'variable_unit_local_template_v1','variable_unit_local_template_audit_v1',
    'variable_unit_template_solver_v1','variable_unit_template_solver_audit_v1',
    'variable_unit_template_fullsource_v1',
    'variable_unit_template_natural_independent_v1',
    'variable_unit_lazy_domains_v1','variable_unit_lazy_domains_audit_v1',
]
allowed={'.py','.json','.md','.txt','.log'}
copied=[]
for folder in worker_folders:
    base=ROOT/'scratch'/folder
    if not base.is_dir():raise FileNotFoundError(base)
    for src in sorted(base.rglob('*')):
        if not src.is_file() or src.suffix not in allowed or '__pycache__' in src.parts:continue
        relative=src.relative_to(ROOT/'scratch')
        dst=ROOT/'results'/relative;dst.parent.mkdir(parents=True,exist_ok=True)
        raw=src.read_bytes()
        with dst.open('xb') as f:f.write(raw)
        copied.append({'original':src.relative_to(ROOT).as_posix(),'archived':dst.relative_to(ROOT).as_posix()})
for name in ('preserve_variable_joint_audits_v1.py','preserve_variable_joint_audits_v2.py',
             'repair_audit_preserver.py','finalize_variable_joint_checkpoint_v1.py','verify_template_natural_witnesses.py'):
    src=ROOT/'scratch'/name;dst=OUT/name
    with dst.open('xb') as f:f.write(src.read_bytes())
    copied.append({'original':src.relative_to(ROOT).as_posix(),'archived':dst.relative_to(ROOT).as_posix()})
save(OUT/'final_preservation.json',{'status':'PRESERVED','copies':copied})

folders=[
 'fractionation_joint_independent_v1','fractionation_joint_phase_axes_v1',
 'plaintext_memory_lag2_actual_v1','plaintext_memory_lag2_design_v1','plaintext_memory_lag2_independent_v1',
 'variable_unit_adversarial_controls_v1','variable_unit_bidirectional_calibration_v1',
 'variable_unit_natural_audit_v1','variable_unit_natural_calibration_v1','variable_unit_natural_calibration_v2',
 'variable_units_constraint_design_v1','variable_units_joint_followup_v1',
 'variable_unit_natural_full_audit_v1','variable_unit_natural_errata_v1','variable_unit_fullsource_scaling_v1',
 'variable_unit_lazy_chain_v1',*worker_folders,
]
paths=[]
for folder in folders:
    paths.extend(p for p in (ROOT/'results'/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
paths.extend(ROOT/'scripts'/name for name in (
 'fractionation_joint_independent.py','variable_unit_adversarial_controls.py',
 'variable_unit_source_calibrate.py','variable_unit_source_search.py','variable_unit_eye_source_screen.py'))
files=[];stream=io.BytesIO()
with tarfile.open(fileobj=stream,mode='w',format=tarfile.PAX_FORMAT) as archive:
    for path in sorted(set(paths)):
        raw=path.read_bytes();relative=path.relative_to(ROOT).as_posix()
        is_text=path.suffix in allowed
        files.append({'path':relative,'bytes':len(raw),'local_sha256':sha(raw),
                      'repository_sha256':sha(raw.replace(b'\r\n',b'\n') if is_text else raw),
                      'exact_bytes_in_tar':is_text})
        if is_text:
            info=tarfile.TarInfo(relative);info.size=len(raw);info.mtime=0;info.mode=0o644
            archive.addfile(info,io.BytesIO(raw))
payload=gzip.compress(stream.getvalue(),mtime=0)
target=OUT/'original_text_bytes.tar.gz'
with target.open('xb') as f:f.write(payload)
with tarfile.open(fileobj=io.BytesIO(gzip.decompress(payload)),mode='r:') as archive:
    for row in files:
        if row['exact_bytes_in_tar'] and sha(archive.extractfile(row['path']).read())!=row['local_sha256']:
            raise ValueError('exact byte archive mismatch')
files.append({'path':target.relative_to(ROOT).as_posix(),'bytes':len(payload),'local_sha256':sha(payload),
              'repository_sha256':sha(payload),'exact_bytes_in_tar':False})
save(OUT/'artifact_manifest.json',{'files':files,
    'meaning':'Byte integrity only, not an experiment replay or solution claim.',
    'original_scratch_paths':'Earlier preservation manifests and final_preservation.json map copied outputs to original scratch locations. Restore exact archived bytes there to reproduce frozen source identities.',
    'dependencies':'Pinned public reference texts and prior committed scripts/results remain dependencies; previous feedback_fractionation_followup_v1 includes isolated input bytes and worker brief.',
    'restoration':'Extract original_text_bytes.tar.gz in a disposable checkout to restore original CRLF/BOM source and receipt bytes; binary support_rows.u8.gz separately restores the full support vector.'})
print(json.dumps({'copied':len(copied),'artifacts':len(files),'archive_bytes':len(payload)}))
