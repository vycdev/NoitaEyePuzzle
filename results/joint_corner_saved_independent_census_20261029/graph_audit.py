"""Check independent graph oracle against sealed rows for fixed IDs."""
import json,sys,time
from pathlib import Path
from graph_oracle import audit
from verify import load
ROOT=Path(__file__).resolve().parent;SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029/generated')
def main(stage):
    ids=set(json.loads((ROOT/'generated'/f'{stage}_ids.json').read_text()));selection=json.loads((ROOT/'generated'/'SELECTION.json').read_text())['identities']
    # Main stream has 384 rows; pilot stream has only the selected two groups.
    keys={(x['trial'],x['cell'],x['control']) for x in selection if stage=='main' or x['trial'] in ids}
    rows=load(ROOT/'generated'/f'{stage}_rows.jsonl',keys);rows={(r['trial'],r['id'],r['control']):r for r in rows if r['trial'] in ids}
    H={(x['trial'],x['id'],x['control']):x['H'] for x in map(json.loads,(SRC/'main_detect.jsonl').open()) if x['trial'] in ids}
    failures=[];unknown=[];count=0;start=time.monotonic()
    for q in map(json.loads,(SRC/'main_packets.jsonl').open()):
        if q['trial'] not in ids:continue
        k=(q['trial'],q['id'],q['control']);r=rows[k];b=audit(q['S'],H[k]);count+=1
        for field,value in b.items():
            if field in ('closures','closure_status') and (b['closure_status']=='UNKNOWN' or r['closure_status']=='UNKNOWN'):
                unknown.append([k,field]);continue
            if r[field]!=value:failures.append([k,field,r[field],value])
    result={'status':'PASS' if not failures else 'FAIL','packets':count,'unknown_fields':unknown,'mismatches':failures,'seconds':time.monotonic()-start}
    (ROOT/'generated'/f'{stage}_graph_audit.json').write_text(json.dumps(result,indent=2)+'\n');assert count==len(ids)*12 and not failures,result
    print(json.dumps({'status':result['status'],'packets':count,'unknown':len(unknown),'seconds':result['seconds']}))
if __name__=='__main__':main(sys.argv[1])
