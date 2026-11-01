print('ENTRY802 validator',flush=True)
import faulthandler
faulthandler.enable()
import json
from pathlib import Path

def validate_report(path):
    path=Path(path);fixtures=json.loads((path/'fixtures.json').read_text());rows=json.loads((path/'rows.json').read_text())
    expected=(len(fixtures),sum(f['constraint_result']['variables'] for f in fixtures),sum(f['constraint_result']['constraints'] for f in fixtures),sum(bool(f['constraint_result']['sat']) for f in fixtures))
    labels=('FAILED_CONTROL','CONTROL_ORDER_MISSED','INPUT_LIMITED','INCOMPLETE','INSTRUMENT_WEAK','PILOT_TOO_SLOW','HISTORICAL_FAULT','ALGEBRAIC_EQUIVALENCE','PROOF_PARTIAL')
    lines=(path/'table.md').read_text().splitlines()[2:]
    assert len(lines)==len(rows)==len(labels)
    for i,(row,line) in enumerate(zip(rows,lines)):
        columns=line[1:-1].split('|');assert len(columns)==6
        got=tuple(int(columns[j]) for j in range(1,5));assert got==expected
        assert tuple(row[x] for x in ('fixtures','variables','constraints','admitted'))==expected
        assert columns[0]==str(i)==row['id'] and columns[5]==row['label']==labels[i]
    return dict(rows=len(rows),fixtures=expected[0],variables=expected[1],constraints=expected[2],admitted=expected[3])

def validate_observations(rows):
    expected={'SAT':True,'UNSAT':False,'CAP':None,'MISSING':None}
    for row in rows:assert row['admitted'] is expected[row['status']]
    return True
