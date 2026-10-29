"""Independent scalar audit using synthetic records and the saved lookup only."""
import os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:
    os.environ[key]='1'
import hashlib,json,math,pathlib,statistics,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'results/matched_dose_ratios_20261029';GEN=OUT/'generated'
def read(name):return json.loads((OUT/name).read_text())
def raw(name):return json.loads((GEN/(name+'_RAW.json')).read_text())
def feature(q):
    c=q['counter'];d=max(1,q['passages']);n=c['off_agree']+c['off_fail']
    a=[math.inf,math.inf] if c['status']=='ABOVE' else [math.log1p(c['closures']/d),math.log1p(c['relations']/d)]
    share=(c['off_agree']/n,)*2 if n and c['status']=='ok' else (0,1)
    return [(x,x) for x in a]+[share,(q['extras']/d,)*2,(q['max_offsets'],)*2]
def depths(ref,q):
    ans=[]
    for j,(lo,hi) in enumerate(feature(q)):
        lower=1+sum(feature(r)[j][0]<=hi for r in ref)
        upper=1+sum(feature(r)[j][1]>=lo for r in ref)
        ans.append(min(1,2*min(lower,upper)/(len(ref)+1)))
    return ans
def score(ref,q):return -sum(math.log(x) for x in depths(ref,q))
def cell(rows,mi,s,d=None):return sorted([q for q in rows if q['mi']==mi and q['structure']==s and (d is None or q['dose']==d)],key=lambda q:q['trial'])
def main():
    checks={};freeze=read('PROTOCOL_SHA.json')['protocol'];p=read('PROTOCOL.json')
    for q in [freeze]+p['code']+p['receipts']:
        z=(ROOT/q['path']).read_bytes();assert len(z)==q['bytes'] and hashlib.sha256(z).hexdigest()==q['sha256']
    checks['freeze_pins']=1+len(p['code'])+len(p['receipts'])
    packing=read('PACKING.json')
    for c in packing['ladder']:
        assert len(c['rows'])==200;fit=sum(q['status']=='ok' for q in c['rows']);assert fit==c['fit'] and c['eligible']==(fit>=180)
        assert sum(q['attempts'] for q in c['rows'])==c['total_attempts']
    checks['packing_doses']=len(packing['ladder'])
    calibration=raw('CALIBRATION');power=raw('POWER');cohort=raw('MAIN');controls=raw('CONTROLS')
    for c in read('CALIBRATION.json')['ladder']:
        g=cell(calibration,c['mi'],c['structure'],c['dose']);assert len(g)==24 and statistics.median(q['passages'] for q in g)==c['median']
    for c in read('DOSES.json'):
        candidates=[x for x in read('CALIBRATION.json')['ladder'] if x['mi']==c['mi'] and x['structure']==c['structure'] and x['valid']==24]
        best=min(candidates,key=lambda q:(abs(q['median']-18),q['dose']));assert c['dose']==best['dose'] and c['median']==best['median'] and c['calibrated']==(12<=best['median']<=26)
    checks['calibration_ladder_cells']=len(read('CALIBRATION.json')['ladder']);checks['dose_choices']=18
    for name,rows,n,base in [('POWER',power,32,6800000),('MAIN',cohort,128,6900000),('CONTROLS',controls,32,7000000)]:
        for mi,s in set((q['mi'],q['structure']) for q in rows):assert [q['trial'] for q in cell(rows,mi,s)]==list(range(base,base+n))
        assert all(q['status']=='ok' and q['counter']['status'] in ['ok','ABOVE'] for q in rows)
    checks['fingerprints_checked']=len(power)+len(cohort)+len(controls)
    for summary,rows in [(read('POWER.json')['cells'],power),(read('MAIN_SUMMARY.json')['cells'],cohort)]:
        for c in summary:
            g=cell(rows,c['mi'],c['structure']);assert len(g)==c['n'] and sum(q['counter']['status']=='ABOVE' for q in g)==c['above'] and c['caps']==0
            for j,key in enumerate(p['features']):
                for end,idx in [('lower',0),('upper',1)]:
                    a=sorted(feature(q)[j][idx] for q in g)
                    for stat,quant in [('q1',.25),('median',.5),('q3',.75)]:
                        actual=a[max(0,math.ceil(quant*len(a))-1)];expected=c['features'][key][end][stat]
                        assert actual==(math.inf if expected=='Infinity' else expected)
    comparisons=read('POWER.json')['comparisons']
    for c in comparisons:
        mi=p['mechanisms'].index(c['mechanism']);j=p['features'].index(c['feature']);a=cell(power,mi,'R1');b=cell(power,mi,c['other_structure'])
        counts=[sum(depths(own[:16],q)[j]>depths(other[:16],q)[j] for q in own[16:]) for own,other in [(a,b),(b,a)]]
        assert counts==c['correct_by_structure'] and sum(counts)==c['correct']
    checks['heldout_comparisons']=len(comparisons)
    eye=read('EYE_LOOKUP.json');query=eye['published_vector'];assert eye['lookups']==1
    for c in eye['cells']:
        g=cell(cohort,c['mi'],c['structure']);ref=cell(power,c['mi'],c['structure'])[:16]
        target=score(ref,query);joint=(1+sum(score(ref,q)>=target for q in g))/129
        assert math.isclose(joint,c['joint_p'],abs_tol=1e-12) and c['compatible']==(joint>=.05)
        for j,r in enumerate(c['eye_feature_ranks']):
            lo,hi=feature(query)[j];a=sum(feature(q)[j][0]<=hi for q in g);b=sum(feature(q)[j][1]>=lo for q in g)
            assert a==r['at_or_below'] and b==r['at_or_above'] and math.isclose(min(1,2*min(a+1,b+1)/129),r['two_sided_p'])
    assert max(c['joint_p'] for c in eye['cells'])==eye['global_union_p']
    assert math.isclose(math.log2(eye['grid_cells']/len(eye['compatible_cells'])),eye['bits'])
    checks['saved_lookup_cells_verified_without_new_eye_read']=len(eye['cells'])
    # Frozen historical code is preserved; Git reads code bytes only.
    historical=[q for q in p['code'] if 'matched_dose' not in q['path']]
    for q in historical:assert subprocess.check_output(['git','show','HEAD:'+q['path']],cwd=ROOT)==(ROOT/q['path']).read_bytes()
    checks['historical_code_files_unchanged']=len(historical)
    clock=[json.loads(s) for s in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    assert all(0<=q['elapsed_awake_s']<10800 for q in clock)
    checks['clock_checkpoints_under_cap']=len(clock)
    (OUT/'VALIDATION.json').write_text(json.dumps(dict(status='PASS',checks=checks,primary_joint_floor=1/129,qualifications=['No second published-vector read.','Book cycling and reused public sources limit exchangeability and generalization; ranks are finite-simulation compatibility, not a posterior cipher probability.','Rank-based power selection is a prospective exploratory gate, not a corrected discovery claim.']),indent=2)+'\n')
    print(json.dumps(dict(status='PASS',checks=checks)))
if __name__=='__main__':main()
