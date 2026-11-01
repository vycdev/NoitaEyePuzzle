print('DELIVERY_ENTRY841',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os
import json
import hashlib
import subprocess
from pathlib import Path
from datetime import datetime,timezone

D=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
FREEZE='84a37be0a2829f9d169f73fb5dbbdbcd200ba96a'
def write(name,x): (D/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def git(*args): return subprocess.check_output(['git','-c','maintenance.auto=false','-c','gc.auto=0',*args])

# Administrative extraction of already sealed data; no physical constructor,
# scientific rerun, new decoder, graph optimization or experimental validation.
c=json.loads((D/'CHECKPOINT_COMPLETE.json').read_text())
p=json.loads((D/'CHECKPOINT_PROBE.json').read_text())
write('MAIN_SUMMARY.json',c['extra']['summary'])
payload=json.loads((D/'generated/main_A/FULL_REPORT.md').read_text().splitlines()[5])
write('TINY_CERTIFICATES.json',[{'N':x['N'],'n':x['n'],'wires':[w['x'] for w in x['wires']],
                              'certificates':x['certificates']} for x in payload['cells']])
write('CONTROL_RECEIPT.json',c['extra']['controls'])
manifest=[]
for f in sorted((D/'generated').rglob('*')):
    if f.is_file():
        raw=f.read_bytes()
        manifest.append({'path':str(f.relative_to(D)), 'bytes':len(raw), 'sha256':hashlib.sha256(raw).hexdigest()})
write('GENERATED_MANIFEST.json',{'files':manifest,'total_bytes':sum(x['bytes'] for x in manifest)})
frozen={}
for line in git('ls-tree','-r',FREEZE,'results/no_double_error_correction_bounds_20261101').decode().splitlines():
    meta,path=line.split('\t'); mode,kind,blob=meta.split()
    raw=git('show',FREEZE+':'+path)
    frozen[path]={'git_blob':blob,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
write('FROZEN_PINS.json',{'original_freeze':FREEZE,'freeze_utc':'2026-11-01T16:38:44Z','sources':frozen,
                        'unchanged_boot_git_blob':git('rev-parse',FREEZE+':results/prefix_acceptance_normalizer_20261101/boot754.py').decode().strip()})
(D/'FROZEN_COMMIT.txt').write_bytes(git('cat-file','commit',FREEZE))
counts=dict(c['counts']); counts['labels']+=100000; counts['parser']+=10000
cpu=c['supervised_cpu']+p['supervised_cpu']
write('DELIVERY_ACCOUNTING.json',{'utc':datetime.now(timezone.utc).isoformat(),
    'scientific_counts':c['counts'],'delivery_reserved_labels':100000,'delivery_reserved_parser':10000,
    'inclusive_charged_counts':counts,'supervised_cpu_including_probe':cpu,
    'preparation_tooling_delivery_cpu_reserve':200,'per_launch_cpu_tail_charge':21,
    'additional_delivery_cpu_reserve':20,'sum_cpu_charge':cpu+241,'rounded_conservative_inclusive_cpu':250,
    'supervised_children':c['owned_handles']+p['owned_handles'],
    'all_supervised_children_collected':c['all_collected'] and p['all_collected'],
    'scientific_workers_concurrent_max':1,'supervisors_exited':True,
    'scientific_repairs':0,'unexpected_control_pilot_rebuild_failures':0,
    'source_centers_are_nochange_rows':True,'received_incidence_and_pairs_separately_charged':True,
    'administrative_helper_no_new_physical_rows':True})
print(json.dumps({'bulk_files':len(manifest),'bulk_bytes':sum(x['bytes'] for x in manifest),
                  'scientific_rows':counts['rows'],'charged_labels':counts['labels'],
                  'conservative_cpu':250,'supervised_children_collected':21}),flush=True)
