#!/usr/bin/env python3
"""Post-seal comparisons of already-frozen 432 results with 424 receipts."""
import collections,csv,json,pathlib,statistics
import run432 as R
O=R.O;G=R.G;SRC=R.SRC
R.clock('receipt comparison')
results={}
for run in ('initial','rebuild'):
    dif=[];checks=0;row_results=[]
    for stage in ('pilot','main'):
        own=json.loads((G/run/stage/'measure/rows.json').read_text())
        reference=[json.loads(x) for x in (R.P/stage/'scores.jsonl').read_text().splitlines()]
        assert len(own)==len(reference)
        for a,b in zip(own,reference):
            errs=[]
            for k in sorted(a.keys() & b.keys()):errs.extend(R.compare(a[k],b[k],k));checks+=1
            dif.extend([{'stage':stage,'trial':a['trial'],'field':f,'own':x,'producer':y} for f,x,y in errs])
            row_results.append({'stage':stage,'trial':a['trial'],'compared':len(a.keys()&b.keys()),'differences':len(errs)})
    own=json.loads((G/run/'main/measure/rows.json').read_text())
    with (SRC/'MAIN_ROWS.csv').open() as f:producer=list(csv.DictReader(f))
    assert len(producer)==len(own)
    for a,b in zip(own,producer):
        expected={k:a[k] for k in ('trial','language','S2','E8','closure_status','triangle_failures','doubles','passages','extras','max_offsets','closures','noncommuting','triangle_agreements')}
        expected.update(book=a['book']['id'],book_start=a['book']['start'],joint=int(a['joint']))
        expected.update({'hit_'+k:int(v) for k,v in a['hits'].items()})
        for k,v in expected.items():
            actual=b[k]; actual=float(actual) if isinstance(v,float) else int(actual) if isinstance(v,int) else actual
            for f,x,y in R.compare(v,actual,k):dif.append({'stage':'main_rows','trial':a['trial'],'field':f,'own':x,'producer':y})
            checks+=1
    for stage in ('pilot','main'):
        a=json.loads((G/run/stage/'summary.json').read_text());b=json.loads((SRC/(stage.upper()+'_SUMMARY.json')).read_text())
        for group in sorted(k for k in b if k in a and (k in ('overall','en','fi') or k.startswith('book:'))):
            for floor,v in b[group].items():
                z=a[group][floor]
                pairs={'n':(z['n'],v['n']),'passes':(z['pass_min'],v['passes']),'cp95':(z['cp95_envelope'],v['cp95'])}
                if 'simultaneous_cp95' in v:pairs['simultaneous_cp95']=(z['simultaneous95'],v['simultaneous_cp95'])
                for field,(x,y) in pairs.items():
                    for f,q,w in R.compare(x,y,group+'.'+floor+'.'+field):dif.append({'stage':stage+'_summary','field':f,'own':q,'producer':w})
                    checks+=1
        pairs={'fixed_mixture':(a['book_fixed_mixture_simultaneous95'],b['fixed_mixture_simultaneous95']),'language_bounds':(a['planning']['language_bounds'],b['planning']['language_simultaneous_bounds']),'ranges':(a['planning']['simultaneous_ranges'],b['planning']['ranges_0_le1_ge2']),'point':([v[0] for v in a['planning']['point_extremes']],b['planning']['point_0_le1_ge2'])}
        for field,(x,y) in pairs.items():
            for f,q,w in R.compare(x,y,field):dif.append({'stage':stage+'_summary','field':f,'own':q,'producer':w})
            checks+=1
        for k,v in b['descriptive_medians'].items():
            values=[x[k] for x in json.loads((G/run/stage/'measure/rows.json').read_text()) if x[k] is not None]
            for f,q,w in R.compare(statistics.median(values),v,k):dif.append({'stage':stage+'_summary','field':f,'own':q,'producer':w})
            checks+=1
    results[run]={'comparisons':checks,'differences':dif,'rows':row_results}
assert results['initial']==results['rebuild']
R.write(O/'AUDIT432.json',results['initial']);R.clock('receipt comparison complete')
print('comparisons',results['initial']['comparisons'],'differences',len(results['initial']['differences']));print(results['initial']['differences'][:5])
