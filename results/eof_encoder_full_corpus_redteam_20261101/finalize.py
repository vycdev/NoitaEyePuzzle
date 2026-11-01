print('STEP837_DELIVERY_FIRST_STATEMENT',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import sys,json,hashlib,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from route import canonical

def main():
    events=[json.loads(x) for x in (ROOT/'CHECKPOINTS.jsonl').read_text().splitlines()]
    after=[e for e in events if e['event']=='after']
    measured=sum(e['cpu'] for e in after); tails=sum(e['launch_tail'] for e in after)
    runtime=dict(start_UTC='2026-11-01T15:35:45Z',delivery_UTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                 unmetered_preparation_delivery_allowance=150,measured_supervised_CPU=measured,
                 launch_tails=tails,finalization_extra_reserve=5,conservative_inclusive_CPU=150+measured+tails+5,
                 own_supervised_handles=len([e for e in after if e['stage']!='main_authorization']),
                 all_owned_handles_collected=all(e['collected'] for e in after),
                 nested_interrupt_handle_collected=json.loads((ROOT/'INTERRUPT.json').read_bytes())['collected'],
                 retained_failed_preparation_stages=sum(e.get('returncode',0)!=0 for e in after),
                 scientific_failures=0,startup_stalls=0,relaunches=0,other_process_actions=0,
                 CPU_cap=600,awake_cap_seconds=10800,delivery_reserve_seconds=1800)
    assert runtime['conservative_inclusive_CPU']<600
    (ROOT/'RUNTIME.json').write_bytes(canonical(runtime))
    conditions={name:json.loads((ROOT/name).read_bytes()) for name in
                ('CONTROLS.json','PILOT.json','MAIN_AUTHORIZATION.json','MAIN_COMPARE.json','HISTORICAL_COMPARISON.json')}
    complete=(conditions['CONTROLS.json']['passed'] and conditions['PILOT.json']['passed'] and
              conditions['MAIN_AUTHORIZATION.json']['passed'] and conditions['MAIN_COMPARE.json']['equal'] and
              all(conditions['HISTORICAL_COMPARISON.json']['comparisons'].values()))
    verdict=dict(status='REPLICATION_COMPLETE' if complete else 'DISCREPANCY_FOUND',alias_scoped=True,
                 independent_proof='written before first transduction; permitted cells only; all initial decks',
                 unchanged_full_corpus=True,lawful_complete_catalogues=4,full_physical_mutant_catalogues=3,
                 full_pilot_physical_faults='3/3 complete semantic rejection required; not hash/schema errors',
                 mini_faults='9/9 required',lawful_mini_routes='4/4 required; two are companion claims, not independent power',
                 empty_storage_independent_rebuild=conditions['MAIN_COMPARE.json']['equal'],
                 step835_status='ALIAS_SCOPED / QUALIFIED_PARTIAL unchanged',step835_full_pilot_faults='NOT_RUN forever',
                 step710='FAILED_CONTROL unchanged',cadence_current_earned=834,cadence_next_due=839,
                 independent_cadence_recommendation='eligible evidence only on successful completion; no reset by title' if complete else 'none',
                 cipher_family_coverage=0,actual_recovered_bits=0,Eye_access=False,readable_Eye_text=False,
                 recovery_gate='98% plus proven equivalence; unchanged and unused',
                 dependence='one author, shared literal recipes/schema; independent physical algorithms/consumer; outcomes disclosed',
                 no_post_pilot_repairs=True)
    (ROOT/'FINAL_VERDICT.json').write_bytes(canonical(verdict))
    files=[]
    for path in sorted((ROOT/'generated').rglob('*')):
        if path.is_file():
            data=path.read_bytes(); files.append(dict(path=str(path.relative_to(ROOT)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    (ROOT/'MANIFEST.json').write_bytes(canonical(dict(files=files,file_count=len(files),total_bytes=sum(f['bytes'] for f in files))))
    print(json.dumps(dict(status=verdict['status'],CPU=runtime['conservative_inclusive_CPU'],files=len(files))),flush=True)
if __name__=='__main__': main()
