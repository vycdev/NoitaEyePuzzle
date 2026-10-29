"""Additional post-seal field-level comparisons and missing-field accounting."""
import csv,json,math,statistics
from pathlib import Path
from verify import load
from aggregate import report
ROOT=Path(__file__).resolve().parent;SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029')
def eq(a,b):
    if isinstance(a,bool) or isinstance(b,bool):return a==b
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-9)
    if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(eq(x,y) for x,y in zip(a,b))
    return a==b

def main():
    assert (ROOT/'SEAL.json').exists(); pin=json.loads((ROOT/'generated'/'SELECTION.json').read_text());ids={(x['trial'],x['cell'],x['control']) for x in pin['identities']};rows=load(ROOT/'generated'/'main_rows.jsonl',ids);summary=report(rows)
    old=json.loads((SRC/'CENSUS.json').read_text());mismatch=[];inaccessible=[];checked=0
    def test(path,a,b):
        nonlocal checked
        checked+=1
        if not eq(a,b):mismatch.append({'path':path,'ours':a,'historical':b})
    mmap={'early_share':'F_early','late_share':'F_late','slope':'log_rate_slope','ratio':'R_early_over_R_flat'}
    for name,c in summary['cells'].items():
        h=old['cells'][name]
        for lang,a,b in [('',c,h),('en',c['languages']['en'],h['strata']['en']),('fi',c['languages']['fi'],h['strata']['fi'])]:
            prefix=name+'/'+lang
            cellrows=[r for r in rows if r['id']+('-control' if r['control'] else '')==name and (not lang or r['language']==lang)]
            def rank(values,p):
                values=sorted(values);return values[max(0,math.ceil(p*len(values))-1)]
            for ours,hist in [('n','n'),('onsets','onset'),('onset_interval','onset_interval'),('v3','card_v3'),('v5','card_v5')]:test(prefix+'/'+ours,a[ours],b[hist])
            for field in ('S2','E8','C6','copy_fraction'):
                for ours,hist in [('n','n'),('missing','missing'),('median','median'),('endpoints','central95'),('contains','inside')]:
                    if field=='copy_fraction' and ours=='contains':continue
                    test(prefix+'/'+field+'/'+ours,a[field][ours],b[field][hist])
            for field,z in a['scalars'].items():
                q=b['card']['scalars'][field];v=[r[field] for r in cellrows];target=q['eye']
                test(prefix+'/scalar/'+field+'/central50',[rank(v,.25),rank(v,.75)],q['central50'])
                test(prefix+'/scalar/'+field+'/le',sum(x<=target for x in v),q['le']);test(prefix+'/scalar/'+field+'/ge',sum(x>=target for x in v),q['ge'])
                for ours,hist in [('median','median'),('endpoints','central95'),('contains','pass')]:test(prefix+'/scalar/'+field+'/'+ours,z[ours],q[hist])
            for field in ('events_count','optional_events'):
                v=[r[field] for r in cellrows];q=b['events' if field=='events_count' else field]
                test(prefix+'/'+field+'/median',statistics.median(v),q['median']);test(prefix+'/'+field+'/central95',[rank(v,.025),rank(v,.975)],q['central95'])
            test(prefix+'/card',a['card'],b['card']['pass']);test(prefix+'/doubles',a['doubles'],b['card']['doubles'])
            for k,z in a['structure'].items():
                y=b['card']['structure'][k]
                for ours,hist in [('required','required'),('pass','pass')]:test(prefix+'/structure/'+k+'/'+ours,z[ours],y[hist])
                test(prefix+'/structure/'+k+'/hits',[z['lower'],z['upper']],y['hits'])
            for ours,hist in mmap.items():
                for x,y in [('n','n'),('missing','missing'),('median','median'),('endpoints','central95'),('contains','inside')]:test(prefix+'/marginal/'+ours+'/'+x,a['marginals'][ours][x],b['marginals'][hist][y])
        test(name+'/unknown',c['unknown'],h['closure_unknown'])
        allcell=[r for r in rows if r['id']+('-control' if r['control'] else '')==name]
        for field,oldfield in [('copy_fraction','copy_mean'),('events_count','event_mean'),('optional_events','optional_event_mean')]:test(name+'/'+oldfield,statistics.mean(r[field] for r in allcell),h[oldfield])
    for key,values in summary['paired'].items():
        first,ref=key.split('_vs_');target=first+'_vs_'+('S0' if first.split('-')[0]==ref.split('-')[0] else 'TB3')
        z=old['paired'][target];test('paired/'+target,values,[z['neither'],z.get('reference_only',z.get('S0_only')),z.get('arm_only',z.get('S1_only')),z['both']])
    historical_rows=json.loads((SRC/'generated'/'main_analysis.json').read_text())['rows'];historical={(r['trial'],r['id'],r['control']):r for r in historical_rows}
    for r in rows:
        k=(r['trial'],r['id'],r['control']);h=historical[k]
        joint=False if False in r['hits'].values() else None if None in r['hits'].values() else True
        test('analysis/'+str(k)+'/joint',joint,h['joint'])
    with (SRC/'CASES.csv').open() as f:csvrows={(int(x['trial']),x['id'],x['control'].lower()=='true'):x for x in csv.DictReader(f)}
    for r in rows:
        k=(r['trial'],r['id'],r['control']);h=csvrows[k];path=str(k)
        for field in ('onset','control'):
            test('csv/'+path+'/'+field,r[field],h[field].lower()=='true')
        test('csv/'+path+'/closure_status',r['closure_status'],h['closure_status'])
        if r['closure_status']=='UNKNOWN':inaccessible.append([k,'closure exact count UNKNOWN'])
        else:test('csv/'+path+'/closures',r['closures'],int(h['closures']))
        for ours,hist in mmap.items():
            v=h[hist];test('csv/'+path+'/'+hist,r['marginals'][ours],None if v=='' else float(v))
    result={'status':'PASS' if not mismatch else 'MISMATCH','checks':checked,'mismatches':mismatch,'inaccessible':inaccessible,'note':'Unexported intermediate copy provenance and exact values beyond a capped closure are not historical fields; AT_LEAST is not an exact closure count.'}
    (ROOT/'generated'/'postseal_comparison.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':result['status'],'checks':checked,'mismatches':len(mismatch),'inaccessible':len(inaccessible)}))
if __name__=='__main__':main()
