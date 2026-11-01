"""Read-only science integrity, compact generated manifest, runtime closeout."""
import sys,resource,runpy,subprocess,os
from common813 import *
from decision813 import validate_report
entry('delivery');checkpoint('delivery_start',clock_checked=True)
def usage(who):
    r=resource.getrusage(who);return r.ru_utime+r.ru_stime
prior=usage(resource.RUSAGE_CHILDREN);started=utc()
stage=sys.argv[1] if len(sys.argv)>1 else 'integrity'
if stage=='integrity':
    result=load('RESULT.json');validate_report(result);assert parse((D/'RESULT.txt').read_text())==result
    pins=load('SEAL.json')['pins'];assert all(sha((D/n).read_bytes())==p['sha256'] for n,p in pins.items())
    assert all(sha((D.parents[1]/n).read_bytes())==p['sha256'] for n,p in load('INPUT_PINS.json').items())
    assert (D/'boot754.py').read_bytes()==(D.parent/'literal_packet_support_20261101/boot754.py').read_bytes()
    bulk={}
    for n in ('generated/assignments.jsonl','generated/rebuild/assignments.jsonl','generated/rebuild/RESULT.json','generated/rebuild/RESULT.txt'):
        b=(D/n).read_bytes();bulk[n]={'bytes':len(b),'sha256':sha(b)}
    save('BULK_MANIFEST.json',{'files':bulk,'regeneration':'REPRODUCE.md; frozen literal recipes, no random seed or historical ignored input','ignored':True})
    runtimes=[json.loads(s) for s in (D/'RUNTIME.jsonl').read_text().splitlines()]
    save('DELIVERY_INTEGRITY.json',{'utc':utc(),'all25_sealed_files_unchanged':True,'all812_input_pins_unchanged':True,
      'bootstrap_byte_identical':True,'main_report_valid':True,'rebuild':load('REBUILD.json')['status'],
      'all_own_child_handles_collected':all(r['own_children_collected'] for r in runtimes),
      'startup_stalls':sum(r['startup_stall'] for r in runtimes),'startup_relaunches':0,
      'failed_attempts':len(load('ATTEMPTS.json')['attempts']),'science_inclusive_cpu_seconds':sum(r['inclusive_cpu_seconds'] for r in runtimes),
      'assignments':result['total_assignments'],'accepted_assignments':sum(r['accepted_assignments'] for r in result['packets']),
      'positive_packets':sum(r['status']=='POSITIVE' for r in result['packets']),'zero_packets':sum(r['status']=='ZERO' for r in result['packets']),
      'frozen_domain_not_expanded':True,'new_science_repairs':0,
      'pre_outcome_git_commit':False,'freeze_kind':'local byte-pinned seal before any outcomes; Git commit at delivery',
      'chronology_label':'CONTROL_ORDER_MISSED for requested pre-outcome Git checkpoint; numeric checks passed',
      'historical_provenance':'UNVERIFIED','Eye_access':False,'readable_Eye_text':False})
    print(canonical({'science_cpu':sum(r['inclusive_cpu_seconds'] for r in runtimes),'accepted':sum(r['accepted_assignments'] for r in result['packets']),
      'packets':[{'id':r['packet'],'n':r['assignments'],'accepted':r['accepted_assignments'],'Z':r['exact_Z'],'bound':r['full_tape_lower_bound'],'cylinder':r['choice_cylinder_lower_bound']} for r in result['packets']]}))
elif stage=='budget':
    # Same-process execution of the mandated script. Its serial git metadata
    # children are collected by check_output; there is no controller process.
    os.environ.update(GIT_CONFIG_COUNT='4',GIT_CONFIG_KEY_0='gc.auto',GIT_CONFIG_VALUE_0='0',
      GIT_CONFIG_KEY_1='maintenance.auto',GIT_CONFIG_VALUE_1='false',GIT_CONFIG_KEY_2='pack.threads',GIT_CONFIG_VALUE_2='1',
      GIT_CONFIG_KEY_3='index.threads',GIT_CONFIG_VALUE_3='1')
    script=D.parents[1]/'scripts/check_artifact_budget.py'
    namespace=runpy.run_path(str(script));assert namespace['main']()==0
else:raise ValueError(stage)
receipt={'stage':'delivery_'+stage,'start_utc':started,'end_utc':utc(),'self_cpu_seconds':usage(resource.RUSAGE_SELF),
         'child_cpu_seconds':usage(resource.RUSAGE_CHILDREN)-prior,'own_children_collected':True,'returncode':0}
receipt['inclusive_cpu_seconds']=receipt['self_cpu_seconds']+receipt['child_cpu_seconds']
with (D/'DELIVERY_RUNTIME.jsonl').open('a') as f:f.write(canonical(receipt)+'\n')
checkpoint('delivery_'+stage+'_complete',inclusive_cpu_seconds=receipt['inclusive_cpu_seconds'])
