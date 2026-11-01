"""Separate receipt/parser validation; no historical content reads/imports."""
import json, hashlib, time, signal, faulthandler
from pathlib import Path
from datetime import datetime, timezone
faulthandler.enable(); signal.alarm(0)
print('ENTRY validate809',flush=True)
D=Path(__file__).resolve().parent
s=json.loads((D/'FINAL_STATE.json').read_text())
parsed={}
for line in (D/'REPORT.txt').read_text().splitlines():
    key,value=line.split('=',1)
    assert key not in parsed
    parsed[key]=json.loads(value)
assert parsed==s and s['label']=='INPUT_LIMITED'
assert s['original_fixtures']==s['production_local_rows']==s['post_scientific_extractions']==0
assert not any(s[k] for k in ('independent_seal_complete','pilot_entered','rebuild_entered',
                             'both_direction_original_theorem','eye_access','readable_eye_text'))
seal=json.loads((D/'STOP_SEAL.json').read_text())
assert seal['phase_post_authorized'] is False
for path,expected in seal['sha256'].items():
    assert hashlib.sha256((D/path).read_bytes()).hexdigest()==expected
a=[json.loads(line) for line in (D/'ACCESS.jsonl').read_text().splitlines()]
first_science=next(i for i,x in enumerate(a) if x['kind']=='extract' and '/delayed_rung_reissue_20261101/' in x['path'])
assert sum(x['kind']=='denial' for x in a[:first_science])==10
assert all(not x.get('opened',False) for x in a if x['kind']=='denial')
allowed={'params','lcp','tree','source'}
for x in a:
    if x['kind']=='extract' and '/delayed_rung_reissue_20261101/' in x['path']:
        assert x['phase']=='pre' and set(x['functions'])==allowed
        assert set(x['literal_constants'])=={'LENGTHS','PREFIX','C'}
input_pins={x['path']:x for x in json.loads((D/'PIN_METADATA_INPUT_PINS.json').read_text())}
rel=json.loads((D/'PIN_METADATA_RELOCATION.json').read_text())
auth={x['path']:x for x in json.loads((D/'INPUT_LIMITED.json').read_text())['authentication']}
for r in rel:
    if r['destination'] in auth:
        actual=auth[r['destination']]; pin=input_pins[r['source']]
        assert actual['sha256']==r['copy_sha256']==r['source_sha256']==pin['sha256']
        assert actual['size']==pin['bytes']
for path,meta in json.loads((D/'GENERATED_MANIFEST.json').read_text())['files'].items():
    b=(D/path).read_bytes()
    assert len(b)==meta['bytes'] and hashlib.sha256(b).hexdigest()==meta['sha256']
runtime=json.loads((D/'RUNTIME.json').read_text())
assert runtime['all_own_children_collected'] and runtime['historical_bootstrap_unchanged']
assert runtime['total_inclusive_cpu_upper_bound_seconds']<900
receipt={'label':'INPUT_LIMITED','separate_validator':'PASS','actual_report_roundtrip':'PASS',
         'before_open_read_audit':'PASS_WITHIN_EXECUTED_SCOPE','pins_crosschecked':4,
         'post_reads':0,'all_stop_seal_hashes_match':True,'generated_manifest':'PASS',
         'validator_cpu_seconds':time.process_time(),'utc':datetime.now(timezone.utc).isoformat()}
(D/'DELIVERY_VALIDATION.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print(json.dumps(receipt,sort_keys=True))
