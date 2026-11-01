"""Administrative delivery only: manifest retained task-owned bytes and meters."""
import json,resource,time
from runtime import ROOT,START,entry,clock,write,parse,sha,UNIT,FIXED,LIMIT,now
from worker import STREAMS

def main():
    entry();clock('delivery_manifest')
    records=[]
    for target in ('coldA','coldB','M1','M2','mainA','mainB'):
        for name in [s+'.json' for s in STREAMS]+['SEAL.json','CALLS.json']:
            rel='generated/'+target+'/'+name;data=(ROOT/rel).read_bytes()
            records.append({'path':rel,'bytes':len(data),'sha256':sha(data)})
    for name in ('runtime.py','route_a.py','route_b.py','catalog.py','check_c.py','worker.py','controls.py','compare.py','pilot.py','supervise.py','accounting_check.py'):
        rel='generated/static_binding_mutant/'+name;data=(ROOT/rel).read_bytes()
        records.append({'path':rel,'bytes':len(data),'sha256':sha(data)})
    write(ROOT/'BULK_MANIFEST.json',{'total_bytes':sum(r['bytes'] for r in records),'files':records,
       'regeneration':'REGENERATE.md, exact retained source files; absent storage; original freeze415bc9972a70a274895ddcc17f30297012d3cb2b',
       'scientific_outputs':'deterministic entire bytes; do NOT reinterpret numerical regeneration as authorization repair'})
    children=[json.loads(line) for line in (ROOT/'CHILDREN.jsonl').read_text().splitlines()]
    assert all(c['collected'] for c in children)
    assert sum(c['returncode']==-15 for c in children)==1
    assert all(c['returncode'] in (0,-15) for c in children)
    meters=[json.loads(line) for line in (ROOT/'METERS.jsonl').read_text().splitlines()]
    assert len(meters)==48
    charged=[sum(m['charged'][k] for m in meters)+FIXED[k] for k in range(5)]
    assert charged==[FIXED[k]+6*UNIT[k] for k in range(5)]
    assert all(a<=b for a,b in zip(charged,LIMIT))
    frozen=parse((ROOT/'FROZEN_FILES.json').read_bytes())
    assert all(sha((ROOT/p).read_bytes())==h for p,h in frozen['files'].items())
    clock('delivery_manifest',True)
    result={'status':'DELIVERED_USEFUL_PARTIAL_STATIC_AUTHORIZATION_FAILURE',
      'utc':now(),'awake_elapsed_seconds':time.time()-START,
      'original_freeze':'415bc9972a70a274895ddcc17f30297012d3cb2b','rawGit_start':'3ceefb7b55fa5ffddac5118113261833c43517f2',
      'supervised_children':len(children),'supervised_collected':sum(c['collected'] for c in children),
      'supervised_child_CPU':sum(c['child_cpu'] for c in children),
      'supervisor_parent_CPU':sum(c['parent_cpu'] for c in children),
      'direct_finalizer_CPU_at_checkpoint':time.process_time(),
      'conservative_inclusive_CPU_charged':charged[4],
      'charged_envelopes':charged,'global_limits':LIMIT,'remaining_unused_equivalents':8,
      'actual_CPU_qualification':'supervised measured CPU plus directly awaited administrative/editor/artifact/Git/delivery work is covered by full fixed900CPU; no measured-cost refund',
      'owned_termination_probe':'only newly owned probe, SIGTERM, collected',
      'scientific_failed_workers':0,'unrun_numerical_stages':[],
      'required_unfulfilled':['scope-aware C-binding static fault rejection','independent per-component byte-bound certification','compliant-main/whole-task authorization'],
      'blocker':'owner frozen no-repair/retry/reseal rule after required late static audit failure',
      'admin_failed_launches_before_scientific_entry':1,'scientific_retries':0,
      'readable_Eye_text':False,'Eye_access':False,'recovery_gate':'unchanged98percent+certified-equivalence; unused',
      'followups_started':0,'staged_checks':'run after this receipt; delivery lineage recorded separately'}
    write(ROOT/'DELIVERY.json',result);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
