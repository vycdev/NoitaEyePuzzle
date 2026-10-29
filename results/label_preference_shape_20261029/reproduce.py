"""Replay synthetic-only bulk into a new ignored folder; no historical clock reset."""
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from run import OUT, GEN, verify_freeze, packets, materialize, pin

protocol = verify_freeze()
destination = GEN/'replay'
destination.mkdir(exist_ok=False)
controls, preferences, audit = [], [], {}
for spec in protocol['cohorts']:
    if spec['role']=='control':
        audit[spec['cohort']] = []
    for ordinal, z in packets(spec):
        row = materialize(spec, ordinal, z)
        if spec['role']=='control':
            controls.append(row)
            if len(audit[spec['cohort']]) < 7:
                audit[spec['cohort']].append({**row,'S': z['S']})
        else:
            preferences.append(row)
for name, rows in [('controls.json',controls),('preference.json',preferences)]:
    (destination/name).write_text(json.dumps(rows,separators=(',',':'))+'\n')
audit_rows = []
for index in range(7):
    for rows in audit.values():
        if index<len(rows) and len(audit_rows)<32:
            audit_rows.append(rows[index])
with (destination/'audit_inputs.jsonl').open('x') as f:
    for row in audit_rows:
        f.write(json.dumps(row,separators=(',',':'))+'\n')
expected = {Path(x['path']).name:x for x in json.loads((OUT/'GENERATED_MANIFEST.json').read_text())['files']}
for name in ['controls.json','preference.json','audit_inputs.jsonl']:
    actual = pin(destination/name)
    assert actual['sha256'] == expected[name]['sha256'], name
    print(name, actual['bytes'], actual['sha256'])
