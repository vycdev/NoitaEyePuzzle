"""Final compact-receipt checks for the two authorized Noita puzzle jobs."""
import sys
sys.dont_write_bytecode=True
import ast
import hashlib
import json
from lj1050_common import ROOT,OUT,OLD,read,write,sha,utc,check_files

def require(test,message):
    if not test:raise ValueError(message)

def main():
    replay=read(OUT/'REPLAY_CONTROLS1050.json');faults=read(OUT/'CANON_FAULTS1050.json')
    controls=read(OUT/'RUNNER_CONTROLS1050.json');restart=read(OUT/'KILL_RESUME1050.json')
    frozen=read(OUT/'DETREPLAY1050.json');col=read(OUT/'COLLECTED1015.json')
    requests=read(OUT/'REQUEST1050.json')['requests'];grade=read(OUT/'GRADE1015_1050.json')
    require(frozen['removed_fields']==['seconds','joint_seconds'],'Timing field list')
    require(all(sha(ROOT/p)==h for p,h in frozen['code'].items()),'Frozen runtime code')
    require(controls['status']=='PASS' and controls['request_allowed'],'Admission')
    require(all(sha(ROOT/p)==h for p,h in controls['receipts'].items()),'Control receipt pins')
    require(replay['calls']==24 and all(v==24 for k,v in replay['comparisons'].items()
            if k!='raw_output_hash_match'),'Canonical replay')
    require(replay['planted_key_returns']==8 and replay['exhaustive_empty_gate_nulls']==8,'Plant/null return')
    require(faults['passed'] and faults['caught']==6,'Canonical fault controls')
    require(restart['passed'] and restart['no_completed_call_repeats'] and
            restart['resumed_final_state_sha256']==restart['uninterrupted_final_state_sha256'],'Restart')
    require(read(OUT/'FAULT_CONTROL1050.json')['started_calls']==0 and
            read(OUT/'MENU_REFUSAL1050.json')['engine_launch_attempted'] is False,'Prelaunch refusals')
    static=check_files(read(OLD/'HASHES1015.json')['files'],'final1015_static')
    require(all(x['passed'] for x in static),'Static1015 pins')
    require(col['calls']==3904 and col['remaining']==0 and col['keys']==0 and
            col['emitted_including_partial']==0 and col['interrupted_attempts']==0,'Collected call totals')
    arms={a:dict(calls=sum(g['done'] for k,g in col['by_arm_and_kind'].items() if k.startswith(a+':')),
                 keys=sum(g['keys'] for k,g in col['by_arm_and_kind'].items() if k.startswith(a+':')),
                 caps=sum(g['caps'] for k,g in col['by_arm_and_kind'].items() if k.startswith(a+':')))
          for a in ('TT_A27','TT_A30')}
    require(arms=={'TT_A27':dict(calls=1140,keys=0,caps=0),
                   'TT_A30':dict(calls=2764,keys=0,caps=3)},'Arm totals')
    require(col['by_arm_and_kind']['TT_A30:real']['exhaustive_empty']==564,'Real calls')
    require(grade['decoy_exhaustive_empty']==3337 and grade['matched_eye_parent_nulls_exhaustive_empty']==800,'Negative comparison')
    require({x['rank'] for x in grade['decoy_caps']}=={2078,2946,3898} and
            all(x['status']=='UNKNOWN' and not x['exhaustive'] and x['hits']==0 for x in grade['decoy_caps']),'Native caps')
    require(len(requests)==2 and len({x['request']['name'] for x in requests})==2,'Exactly two requests')
    require(all(x['accepted'] for x in requests),'Both requests accepted')
    for row in requests:
        exact=json.dumps(row['request'],sort_keys=True,indent=2)+'\n'
        require(hashlib.sha256(exact.encode()).hexdigest()==row['request_sha256'],'Exact request copy')
        require(row['accepted_request_sha256']==row['request_sha256'],'Accepted request hash')
    draft=read(ROOT/'results/finnish_wordstart_1009_20261104/REQUEST_DRAFT_1009.json')
    require(requests[1]['request']=={k:draft[k] for k in ('name','step','command','workers','max_hours','purpose')},'Unchanged1009 request')
    require(read(OUT/'RECHECK1009.json')['passed'] and len(read(OUT/'RECHECK1009.json')['files'])==75,'Prewrite1009 pins')
    helpers=read(OUT/'WATCH1050.json')['sessions']
    require(all('end_utc' in x for x in helpers),'Own watchers exited')
    for p in (ROOT/'scripts').glob('lj1050_*.py'):ast.parse(p.read_text())
    result=dict(utc=utc(),passed=True,canonical_replays=24,canonical_faults=6,
        plant_keys=8,empty_replay_gate_nulls=8,repeat_completed_calls=0,
        static1015_pins=len(static),collected_calls=3904,arms=arms,
        new_real_calls_exhaustive_empty=564,decoy_calls_exhaustive_empty=3337,
        matched_parent_nulls_exhaustive_empty=800,caps_unknown=3,readable=False,
        requests=[dict(name=x['request']['name'],accepted=x['accepted'],
            request_sha256=x['request_sha256']) for x in requests],
        own_helpers_finished=True,frozen_runtime_unchanged=True,
        no_new_local_eye_menu_calls=True,no_signal_or_family_exclusion=True)
    write(OUT/'FINAL_CHECK1050.json',result)
    print(json.dumps(result),flush=True)

if __name__=='__main__':
    main()
