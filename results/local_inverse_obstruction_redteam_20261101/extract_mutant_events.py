"""Administrative extraction from already sealed reports; no physical execution."""
import json
from pathlib import Path
D=Path(__file__).resolve().parent
base=json.loads((D/'generated/mainA/report.json').read_text())
original={r['spec']['id']:r for r in base['rows']}
out={}
for mode in ('M1','M2'):
    report=json.loads((D/'generated'/mode/'report.json').read_text())
    rows=[]
    for row in report['rows']:
        ident=row['spec']['id']; ref=original[ident]
        errors={}
        for key,x,y in [('source',ref['spec']['source'],row['inverse']['source']),
                        ('action',ref['physical']['b'],row['physical']['b']),
                        ('coordinate',ref['physical']['q'],row['physical']['q']),
                        ('label',ref['physical']['y'],row['physical']['y'])]:
            errors[key]=[dict(clock=i+1,expected=a,actual=b) for i,(a,b) in enumerate(zip(x,y)) if a!=b]
        rows.append(dict(id=ident,epsilon=not row['spec']['source'],unchanged=row==ref,
                         recovered_source_replay=row['observer']['replay'],errors=errors))
    out[mode]=dict(rows=rows,totals={key:sum(len(r['errors'][key]) for r in rows) for key in ('source','action','coordinate','label')})
(D/'MUTANT_EVENTS.json').write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
print(json.dumps({key:value['totals'] for key,value in out.items()},sort_keys=True))
