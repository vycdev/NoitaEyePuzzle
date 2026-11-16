"""Keep full timing-audit tables ignored, with compact committed receipts."""
import hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/dt1336';R=ROOT/'results/datatemper_1336_20261116'
def pin(p):
    b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def compact():
    actions=[]
    for name in('FIRST_CERTIFICATES','FIRST_SEAL_A','FIRST_SEAL_B','FIRST_SEAL_C'):
        path=R/(name+'.json')
        if not path.exists():continue
        data=json.loads(path.read_text())
        if 'full_receipt'in data:continue
        full=G/'audit'/(name+'_FULL.json');full.parent.mkdir(parents=True,exist_ok=True);full.write_bytes(path.read_bytes())
        if name=='FIRST_CERTIFICATES':
            for row in data['rows']:
                candidates=row.pop('candidates');row['first_owner_candidate']=next(c for c in candidates if c['success']);row['first_physical_candidate']=candidates[0]
        else:data=dict(output_count=len(data['outputs']))
        data['full_receipt']=pin(full);path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n');actions.append(dict(compact=pin(path),full=pin(full)))
    if actions:(R/'COMPACTION.json').write_text(json.dumps(dict(preserved_full_receipts=True,rows=actions),indent=2,sort_keys=True)+'\n')
if __name__=='__main__':compact()
