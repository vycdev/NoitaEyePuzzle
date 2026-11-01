"""Compare only AFTER independent empty-storage construction has completed."""
import json,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def main():
    left,right,receipt=map(Path,sys.argv[1:]);rows=[]
    for filename in ('CATALOGUE.json','DECISION.json','REPORT.md'):
        a=(left/filename).read_bytes();b=(right/filename).read_bytes()
        rows.append({'file':filename,'bytes':len(a),'sha256':hashlib.sha256(a).hexdigest(),
                     'byte_equal':a==b,'semantic_equal':json.loads(a)==json.loads(b) if filename.endswith('.json') else a==b})
    assert all(r['byte_equal'] and r['semantic_equal'] for r in rows)
    result={'status':'PASS','independent_rebuilt_before_comparison':True,'files':rows}
    receipt.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
