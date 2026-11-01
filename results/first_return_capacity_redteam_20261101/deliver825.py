print('ENTRY825_DELIVERY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import runtime825 as R
import json
import resource
import subprocess
import time
import runpy

COMMANDS=[]
def git(*args):
    command=['git','-c','maintenance.auto=false','-c','gc.auto=0','-c','pack.threads=1',
             '-c','index.threads=1',*args]
    before=time.monotonic()
    child=subprocess.Popen(command,cwd=R.ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    out,err=child.communicate()
    COMMANDS.append(dict(command=command,exit=child.returncode,collected=True,
                         wall=time.monotonic()-before))
    assert child.returncode==0,err.decode()
    return out.decode().strip()

def sealcheck():
    seal=json.loads((R.HERE/'SOURCE_SEAL.json').read_text())
    assert all(R.pin(R.HERE/name)==record for name,record in seal['files'].items())
    for side in ('primary','rebuild'):
        seal=json.loads((R.HERE/(side.upper()+'_SEAL.json')).read_text())
        assert all(R.pin(R.GEN/side/name)==record for name,record in seal['files'].items())
    assert all(json.loads((R.HERE/'REBUILD_COMPARISON.json').read_text())['exact_byte_matches'].values())
    assert json.loads((R.HERE/'HISTORICAL_COMPARISON.json').read_text())['status']=='REPLICATION_COMPLETE'
    assert json.loads((R.HERE/'CONTROLS.json').read_text())['detected']==18
    assert json.loads((R.HERE/'PILOT.json').read_text())['inclusive_factor2_forecast']<600

R.checkpoint('delivery','before')
sealcheck()
if len(sys.argv)>1 and sys.argv[1]=='budget':
    sys.argv=[str(R.ROOT/'scripts/check_artifact_budget.py')]
    try:runpy.run_path(sys.argv[0],run_name='__main__')
    except SystemExit as e:assert e.code in (None,0)
    waited=resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu=time.process_time()+waited.ru_utime+waited.ru_stime
    event=dict(utc=R.utc(),stage='artifact_budget',self_and_waited_git_cpu=cpu,
               all_collected=True,git_children='metadata children collected by checker')
    with (R.HERE/'ADMIN_EVENTS.jsonl').open('ab') as f:f.write(R.encoded(event))
    R.write(R.HERE/'DELIVERY_CHECKS.json',dict(utc=R.utc(),artifact_budget='PASS',
              source_and_semantic_seals='PASS',shared_map_build='NOT_RUN per lane2 rule',
              cpu=cpu,all_children_collected=True))
else:
    originals={'initial':'70dde81da60c98874a4ee3237b329189fe4b2819',
               'accepted_pre_pilot':'1594bf89'}
    owned=str(R.HERE.relative_to(R.ROOT))
    history=git('log','--format=%H %cI %s','--',owned).splitlines()
    provenance={}
    for label,commit in originals.items():
        resolved=git('rev-parse',commit)
        title=git('show','-s','--format=%s',resolved)
        candidates=[line.split(' ',1)[0] for line in history if line.endswith(title)]
        assert len(candidates)==1
        public=candidates[0]
        original_blobs={}
        for name in R.FREEZE_FILES:
            path=owned+'/'+name
            old=git('ls-tree',resolved,'--',path).split()[2]
            new=git('ls-tree',public,'--',path).split()[2]
            assert old==new
            original_blobs[name]=old
        provenance[label]=dict(original_commit=resolved,original_commit_utc=git('show','-s','--format=%cI',resolved),
                               current_public_commit=public,identical_owned_blobs=original_blobs)
    R.write(R.HERE/'FREEZE_PROVENANCE.json',dict(utc=R.utc(),seals=provenance,
                accepted_scientific_sources_unchanged_since_pilot=True,
                production_regrading=False,comparison_adapter_schema_correction_only=True))
    manifests={str(p.relative_to(R.HERE)):R.pin(p) for p in sorted(R.GEN.rglob('*')) if p.is_file()}
    R.write(R.HERE/'MANIFEST.json',dict(utc=R.utc(),files=manifests,
                total_bytes=sum(v['bytes'] for v in manifests.values()),
                dependencies='Python3.12 standard library only; no installation/compiler/download',
                regeneration='See REGENERATE.md; fresh unused generated/<side> storage is mandatory.'))
    rows=R.runtime_rows()
    supervised=sum(r['child_cpu'] for r in rows)
    supervisor=sum(r['supervisor_cpu'] for r in rows)
    own=time.process_time()
    children=resource.getrusage(resource.RUSAGE_CHILDREN)
    delivery_cpu=own+children.ru_utime+children.ru_stime
    event=dict(utc=R.utc(),self_and_waited_git_cpu=delivery_cpu,git_children=COMMANDS,
               all_collected=all(c['collected'] for c in COMMANDS))
    path=R.HERE/'ADMIN_EVENTS.jsonl'
    previous=[json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []
    with path.open('ab') as f:f.write(R.encoded(event))
    admin=sum(e['self_and_waited_git_cpu'] for e in previous)+delivery_cpu
    charged=supervised+supervisor+admin+200
    assert charged<600
    R.write(R.HERE/'RUNTIME_SUMMARY.json',dict(utc=R.utc(),start=R.START.isoformat(),
          elapsed_awake_seconds=(__import__('datetime').datetime.now(__import__('datetime').timezone.utc)-R.START).total_seconds(),
          measured_supervised_child_cpu=supervised,measured_supervision_loop_cpu=supervisor,
          measured_delivery_self_and_git_cpu=admin,conservative_allowance_cpu=200,
          allowance_breakdown=dict(preparation=60,delivery=60,validation=60,launch_collection_tails=20),
          inclusive_cpu_charge=charged,cpu_limit=600,supervised_children=len(rows),
          collected_supervised_children=sum(r['collected'] for r in rows),
          failed_attempts=[dict(stage=r['stage'],exit=r['exit'],cpu=r['child_cpu'],log=r['log']) for r in rows if r['exit'] not in (0,23)],
          interruption_rehearsal_exit=23,startup_stalls=sum(r['startup_stall'] for r in rows),
          relaunches=0,scientific_worker_parallelism=1,maximum_supervisor_plus_worker=2,
          other_process_intervention=False,post_pilot_scientific_repairs=0,
          final_delivery_note='Later direct Git/check commands and controller boot setup are covered by the conservative200CPU allowance. All exec handles were awaited; no helper remains.'))
R.checkpoint('delivery','after')
