"""Compare sealed independent rows with step 236; refuses pre-seal access."""
import csv,hashlib,json,math
from pathlib import Path
from verify import load
from aggregate import report
ROOT=Path(__file__).resolve().parent
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def near(a,b):
    if a is None or b is None:return a is b
    if isinstance(a,bool) or isinstance(b,bool):return a==b
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-9)
    return a==b

def run():
    seal=json.loads((ROOT/'SEAL.json').read_text()); path=ROOT/'generated'/'main_rows.jsonl'; assert sha(path)==seal['main_rows_sha256']
    selection=json.loads((ROOT/'generated'/'SELECTION.json').read_text());expected={(r['trial'],r['cell'],r['control']) for r in selection['identities']};rows=load(path,expected)
    historical=json.loads((SRC/'generated'/'main_analysis.json').read_text())['rows'];old={(r['trial'],r['id'],r['control']):r for r in historical};assert set(old)==expected
    mismatches=[];inaccessible=[]
    fields=['flatness','b','bc','T_b','T_bc','EW_b','doubles','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','S2','E8','C6','opportunities','onset','language','copy_fraction','events_count','optional_events']
    m={'F_early':'early_share','F_late':'late_share','log_rate_slope':'slope','R_early_over_R_flat':'ratio'}
    for r in rows:
        k=(r['trial'],r['id'],r['control']);h=old[k]
        for field in fields:
            if field not in h:inaccessible.append([k,field]);continue
            if field=='closures' and (r['closure_status']=='UNKNOWN' or h['closure_status']=='UNKNOWN'):
                inaccessible.append([k,'exact closure count UNKNOWN']);continue
            if not near(r[field],h[field]):mismatches.append([k,field,r[field],h[field]])
        if r['lag_counts']!=h['lag']:mismatches.append([k,'lag_counts',r['lag_counts'],h['lag']])
        for oldname,newname in m.items():
            if not near(r['marginals'][newname],h.get(oldname)):mismatches.append([k,oldname,r['marginals'][newname],h.get(oldname)])
    with (SRC/'CASES.csv').open() as f:csvrows=list(csv.DictReader(f))
    assert len(csvrows)==384
    csvby={(int(x['trial']),x['id'],x['control'].lower()=='true'):x for x in csvrows};assert set(csvby)==expected
    for r in rows:
        key=(r['trial'],r['id'],r['control']);h=csvby[key]
        for field in ('S2','E8','b','C6','flatness','bc','T_b','T_bc','EW_b','copy_fraction','events_count','optional_events','passages','extras','max_offsets','noncommuting','triangle_agreements','doubles'):
            val=h[field]
            if val=='':
                if r[field] is not None:mismatches.append([key,'csv.'+field,r[field],None])
            elif not near(r[field],float(val)):mismatches.append([key,'csv.'+field,r[field],val])
        for j in range(64):
            for prefix,key2 in [('lag','lag_counts'),('opportunity','opportunities')]:
                if r[key2][j]!=int(h[f'{prefix}{j+1}']):mismatches.append([key,f'csv.{prefix}{j+1}',r[key2][j],h[f'{prefix}{j+1}']])
    census=json.loads((SRC/'CENSUS.json').read_text());summary=report(rows)
    for cell,c in summary['cells'].items():
        h=census['cells'][cell]
        for a,b in [('n','n'),('onsets','onset'),('onset_interval','onset_interval'),('v3','card_v3'),('v5','card_v5'),('unknown','closure_unknown')]:
            if not near(c[a],h[b]):mismatches.append([cell,a,c[a],h[b]])
        for field in ('S2','E8','C6','copy_fraction'):
            for a,b in [('median','median'),('endpoints','central95')]:
                if not near(c[field][a],h[field][b]):mismatches.append([cell,field+'.'+a,c[field][a],h[field][b]])
        for k,v in c['structure'].items():
            hitem=h['card']['structure'][k]
            if [v['lower'],v['upper']]!=hitem['hits'] or v['pass']!=hitem['pass']:mismatches.append([cell,'structure.'+k,v,hitem])
    result={'status':'PASS' if not mismatches else 'MISMATCH','mismatches':mismatches,'inaccessible':inaccessible,'rows':len(rows),'csv_rows':len(csvrows)}
    (ROOT/'generated'/'comparison.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':result['status'],'mismatch_count':len(mismatches),'inaccessible_count':len(inaccessible)}))
if __name__=='__main__':run()
