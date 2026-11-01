"""Metadata-only closeout; never changes the frozen scientific programs."""
import os,sys,signal,faulthandler
print('ENTRY delivery814',flush=True); signal.alarm(0); faulthandler.enable()
from pathlib import Path
D=Path(__file__).resolve().parent
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(D/'generated/tmp')
os.environ['XDG_CACHE_HOME']=str(D/'generated/cache')
import json,time,hashlib,collections,datetime
def read(n): return json.loads((D/n).read_text())
def write(n,v): (D/n).write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
pins=read('PREFLIGHT_SEAL.json')['pins']; assert all(digest(D/n)==s for n,s in pins.items())
assert pins==read('FREEZE.json')['pins']==read('PILOT.json')['pins']==read('MAIN.json')['pins']==read('REBUILD_SEAL.json')['pins']
runtime=read('RUNTIME.json'); assert len(runtime)==7 and all(r['collected'] and r['returncode']==0 and r['failure'] is None for r in runtime)
assert runtime[3]['stage']=='lifecycle' and runtime[3]['forwarded']==[15]
assert read('REBUILD.json')['all_equal'] and read('PRESERVATION.json')['pins']
totals={}; one_native={}; counters={'tiny':collections.Counter(),'native':collections.Counter()}
with (D/'generated/main/objects.jsonl').open() as f:
    for line in f:
        r=json.loads(line); kind='tiny' if r['id'].startswith('tiny') else 'native'; c=counters[kind]
        a=r['annotation']; p=r['object']; c['cases']+=1; c['annotation_json_bytes']+=len(json.dumps(a,sort_keys=True,separators=(',',':')).encode())
        c['all_ordered_maximal']+=len(p['ordered_maximal']); c['ordered_filtered']+=len(p['ordered_filtered'])
        c['raw']+=len(p['windows']); c['merged']+=len(p['G']['unions']); c['raw_closures']+=len(p['raw_closures']); c['merged_closures']+=len(p['merged_closures'])
        c['retained_conflicts']+=sum(len(z['conflicts']) for z in a['records']); c['discarded_conflicts']+=sum(len(z['discarded']) for z in a['records'])
        c['expanded_raw_positions']+=sum(w[4]-w[3] for w in p['windows']); c['positional_edges']+=len(p['G']['edges'])
        c['label_map_entries']+=sum(len(m) for w,m in r['labels']['maps'])
        if kind=='native': one_native[r['id']]=dict(maximal=len(p['ordered_maximal']),retained_conflicts=sum(len(z['conflicts']) for z in a['records']),raw=p['windows'],edges=len(p['G']['edges']),components=len(p['G']['components']))
write('COSTS.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),by_domain={k:dict(v) for k,v in counters.items()},native=one_native,
    operations=read('MAIN.json')['costs'],timings=read('PILOT.json')['timings'],
    operation_units='Certificate totals count one constructed annotation per case. conflict_pair_comparisons counts candidate(p,q) tests per orientation, each testing two equalities; not every repeated verifier call. Main constructs once with primary and twice with the separate checker per case; empty replay constructs once independently. Timed inclusive CPU includes those repeated calls and serialization.',
    output_files=read('MAIN.json')['files'],bound='PROOF.md; explicit O(sum_d m_d^2) conflict construction/checking and expanded output; no compactness/speed superiority/minimality claim'))
log=read('DELIVERY_RUNTIME.json') if (D/'DELIVERY_RUNTIME.json').exists() else []
log.append(dict(cpu_seconds_at_metadata_collection=time.process_time(),end_margin_seconds=0.5,artifact_pass_flag='--artifact-pass' in sys.argv))
write('DELIVERY_RUNTIME.json',log)
direct=sum(r['cpu_seconds_at_metadata_collection']+r['end_margin_seconds'] for r in log)
assert direct<15, '20auxiliaryCPU reserve exceeded by metadata work'
measured=sum(r['inclusive_cpu_seconds_at_collection'] for r in runtime)
charged=sum(r['charged_cpu_seconds'] for r in runtime)+20
write('RUNTIME_SUMMARY.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),supervised_children=len(runtime),all_collected=True,
    worker_descendants=0,lifecycle_forwarded_and_collected=True,startup_stalls=0,relaunches=0,
    inclusive_supervisor_cpu_seconds=measured,metadata_helper_cpu_with_end_margins=direct,
    conservative_charged_cpu_seconds=charged,auxiliary_reserved_cpu_seconds=20,
    accounting='sum fresh-supervisor cumulative SELF+CHILDREN seconds; each adds3s end-write allowance; global20s covers metadata helpers, shell reads, artifact check and preparation. Direct metadata invocations are charged within that20s, not omitted.',
    science_cpu_limit=600,all_stage_children_collected_before_next=True))
write('DELIVERY.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),owned=['notes/CONFLICT_WINDOW_CERTIFICATE_20261101.md','results/conflict_window_certificate_20261101/','notes/pending/step814_IDEAS_ROWS.md'],
    artifact_budget_pass='--artifact-pass' in sys.argv,shared_files_edited=False,research_map_build=False,
    pins_equal_initial_freeze=True,repairs=0,failed_scientific_attempts=0,late_required_controls=0,
    final_label='ANNOTATION_SUFFICIENT',readable_eye_text=False,readiness882='NOT_READY',structural_subline='CLOSED'))
print(json.dumps(dict(charged=charged,supervisors=measured,metadata=direct,counts={k:dict(v) for k,v in counters.items()}),sort_keys=True))
