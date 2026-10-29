"""Close and seal results before opening any historical numerical comparison."""
import hashlib,json,sys
from pathlib import Path
from verify import load
from aggregate import report
from aggregate_oracle import compare
ROOT=Path(__file__).resolve().parent

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    freeze=json.loads((ROOT/'FREEZE.json').read_text())
    for path,sha in freeze['pins'].items():assert digest(ROOT/path)==sha,path
    pin=json.loads((ROOT/'generated'/'SELECTION.json').read_text());expected={(x['trial'],x['cell'],x['control']) for x in pin['identities']}
    path=ROOT/'generated'/'main_rows.jsonl';rows=load(path,expected)
    for name in ('main_detector.json','main_graph_audit.json'):
        receipt=json.loads((ROOT/'generated'/name).read_text());assert receipt['status']=='PASS' and receipt['packets']==96
    a=report(rows);issues=compare(a,rows);assert not issues,issues
    data=json.dumps(a,sort_keys=True,indent=2,allow_nan=False)+'\n'
    dest=ROOT/'generated'/'aggregate_clean.json';assert not dest.exists();dest.write_text(data)
    fresh=report(load(path,expected));assert json.loads(dest.read_text())==fresh and not compare(fresh,rows)
    seal={'status':'SEALED','main_rows_sha256':digest(path),'aggregate_sha256':digest(dest),'freeze_sha256':digest(ROOT/'FREEZE.json'),'rows':len(rows),'limitation':'Historical 229 numerical scorer was read before seal; this is a procedural discrepancy, no independence claim.'}
    (ROOT/'SEAL.json').write_text(json.dumps(seal,indent=2)+'\n');print(json.dumps(seal))
if __name__=='__main__':main()
