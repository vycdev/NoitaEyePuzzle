"""Recheck both saved certificate generations and the old reference table."""
import json
from pathlib import Path
from redteam import graph, route2, check
from consumer import report

R=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030')
O=Path(__file__).resolve().parent
packets=[json.loads(s) for s in (R/'generated/reference.jsonl').open()]
initial=[json.loads(s) for s in (R/'generated/reference_rows.jsonl').open()]
refined=json.loads((R/'generated/reference_rows_refined.json').read_text())
own=json.loads((O/'ROWS.json').read_text())
def keyed(rows):
    z={(r['id'],r['trial']):r for r in rows}
    assert len(z)==len(rows)==640
    return z
p,i,f=map(keyed,(packets,initial,refined))
o=keyed(own)
assert set(p)==set(i)==set(f)==set(o)
for key,q in p.items():
    v,e,u=graph(q['S']);assert (v,e,u)==route2(q['S'])
    for row in (i[key],f[key]):
        assert row['language']==q['language'] and row['replica']==q['replica']
        assert (row['U'],row['vertices'],row['edges'])==(u,len(v),len(e))
        check(v,e,row['deleted'],row['colouring'],row['packing'],row['packing_references'],q['S'])
        assert len(row['packing'])==row['packing_lower']<=row['lower']<=row['upper']==len(row['deleted'])
    assert f[key]['lower']>=i[key]['lower'] and f[key]['upper']<=i[key]['upper']
    row=o[key]
    check(v,e,row['deleted'],row['colouring'],[])
    assert len(row['deleted'])==row['upper'] and row['old_lower']<=row['lower']<=row['upper']<=row['old_upper']
old=[]
for x in own:
    y=dict(x);y['lower']=x['old_lower'];y['upper']=x['old_upper'];old.append(y)
tables=report(old)['tables']; expected=json.loads((R/'REFERENCE_TABLE.json').read_text())
assert set(tables)==set(expected)
for key,t in tables.items():
    for field in ('n','exact','U','lower','upper','packing_lower'):
        assert t[field]==expected[key][field],(key,field,t[field],expected[key][field])
(O/'ARCHIVE_AUDIT.json').write_text(json.dumps({'initial_certificates':640,'refined_certificates':640,'new_upper_witnesses':640,'old_table_groups':len(tables),'identity_checks':640,'result':'PASS'},indent=2)+'\n')
print('initial and refined certificates and old table: PASS')
