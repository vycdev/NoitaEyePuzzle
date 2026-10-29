"""Receipt-only delivery checks. Never opens the Eye input or calls its scorer."""
import ast
import collections
import datetime as dt
import json
import subprocess
from run import OUT, G, START, checkpoint, read, rows, save, verify, threshold
from precheck import pin

def main():
    checkpoint('delivery_checks_before');verify();tau=threshold()
    for stage in ['calibration','pilot','family']:
        for x in read(stage.upper()+'_SEAL.json').values():
            if isinstance(x,dict) and 'sha256' in x:assert pin(x['path'])==x
    for x in read('GENERATED_MANIFEST.json')['files']:assert pin(x['path'])==x
    assert pin(OUT/'PREREG.json')==read('PREREG_SEAL.json')
    assert read('EYE_ATTEMPT.json')['prereg']==pin(OUT/'PREREG.json')
    p=read('PREREG.json');e=read('EYE.json')
    assert pin(OUT/'eye_once.py')==p['mapping_correction']['runner']
    assert e['eye_packet_reads']==e['statistic_calls']==1
    assert e['result']==('FLAG' if e['T']>tau else 'NO_FLAG')
    assert e['likelihood_ratios']=={name:v[e['result']] for name,v in p['likelihood_ratios'].items()}
    allocation={};seen=set();key_hashes=set();packets=0
    for stage,filename in [('calibration','calibration_packets.jsonl'),('pilot','pilot_packets.jsonl'),('family','family_complete_packets.jsonl')]:
        for x in rows(G/filename):
            assert x['trial'] not in seen;seen.add(x['trial'])
            assert x['key_hash'] not in key_hashes;key_hashes.add(x['key_hash'])
            assert x['roundtrip_characters']==1027 and x['doubles']==0
            name=stage+'_'+x['family']+'_'+x['source']
            z=allocation.setdefault(name,dict(n=0,language=collections.Counter(),books=set()))
            z['n']+=1;z['language'][x['language']]+=1;z['books'].add(x['book']['id']);packets+=1
    for z in allocation.values():
        assert len(z['books'])==9
        z['language']=dict(z['language']);z['books']=sorted(z['books'])
    for path in OUT.glob('*.py'):ast.parse(path.read_text(),filename=str(path))
    subprocess.run(['node','--check',str(OUT/'worker.cjs')],check=True)
    now=dt.datetime.now(dt.timezone.utc)
    save('CHECKS.json',dict(passed=True,utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),
          unchanged_protocol_pins=True,unchanged_threshold=True,all_stage_and_bulk_seals_match=True,
          final_prereg_and_attempt_match=True,eye_input_reopened=False,eye_statistic_recomputed=False,
          total_fresh_packets=packets,supplied_key_roundtrip_characters=packets*1027,
          distinct_trial_ids=len(seen),distinct_key_hashes=len(key_hashes),allocation=allocation,
          literal_audit=read('AUDIT.json'),python_ast_and_node_syntax='PASS',
          staged_artifact_budget='Run separately on staged own files; required PASS before commit',
          no_research_map_build=True,no_helpers_remaining=True))
    checkpoint('delivery_checks_after');print(json.dumps(dict(passed=True,packets=packets)))

if __name__=='__main__':main()
