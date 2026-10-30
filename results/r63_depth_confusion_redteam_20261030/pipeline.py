import json, time, datetime, collections, pathlib, math
import numpy as np
from run import D,G,ARMS,FEATURES,SCOPES,load,score,write
from depth import Population,literal,number
from report import reduce_vectors,table,discrepancies

def universe(rows):return [{'trial':r['trial'],'language':r['language'],'book':r['book']} for r in rows if r['id']=='R_6_3']
def pilot():
    started=time.monotonic();rows=load(); t=time.monotonic();corners=[r for r in rows if r['corner']]; selected=[]
    for a in ARMS:
        for lang in ('en','fi'):
            selected.extend(sorted((r for r in corners if r['id']==a and r['language']==lang),key=lambda r:r['trial'])[:4])
    assert len(selected)==56
    refs={(scope,a):Population([(r['trial'],[number(r[f]) for f in FEATURES]) for r in corners if r['id']==a and (scope=='all' or r['language']==scope)]) for scope in SCOPES for a in ARMS};setup=time.monotonic()-t
    t=time.monotonic()
    for r in selected:
        for scope in ('all',r['language']):
            for a in ARMS:assert refs[scope,a].prepare(r['trial']) is not None
    prep=time.monotonic()-t;t=time.monotonic();records=[]
    for r in selected:
        for scope in ('all',r['language']):
            v=[number(r[f]) for f in FEATURES];records.append({'arm':r['id'],'trial':r['trial'],'language':r['language'],'book':str(r['book']['id']),'scope':scope,'values':{a:refs[scope,a].score(r['trial'],v) for a in ARMS}})
    scoring=time.monotonic()-t
    # Literal comparisons cover every reference arm, both languages and both scopes.
    t=time.monotonic();checks=0
    for lang in ('en','fi'):
        r=next(r for r in selected if r['language']==lang)
        for scope in ('all',lang):
            for arm in ARMS:
                ref=[[number(z[f]) for f in FEATURES] for z in corners if z['id']==arm and (scope=='all' or z['language']==scope) and z['trial']!=r['trial']]; b=literal([number(r[f]) for f in FEATURES],ref);a=refs[scope,arm].score(r['trial'],[number(r[f]) for f in FEATURES]); assert (a['outside'],a['p'])==b[:2] and a['calibration']==np.bincount(b[2],minlength=17).tolist();checks+=1
    brute=time.monotonic()-t
    payload={'records':records,'universe':universe(rows)};write(G/'pilot_vectors.json',payload)
    t=time.monotonic();s=reduce_vectors(records,payload['universe']);boot=time.monotonic()-t
    rebuild_dir=G/'pilot_report';rebuild_dir.mkdir(exist_ok=False);t=time.monotonic();write(rebuild_dir/'summary.json',s);(rebuild_dir/'table.md').write_text(table(s));reloaded=json.loads((rebuild_dir/'summary.json').read_text());assert reloaded==s and (rebuild_dir/'table.md').read_text()==table(reloaded);rebuild=time.monotonic()-t
    audit=json.loads((D/'AUDIT.json').read_text())['seconds']; replay=json.loads((D/'REPLAY.json').read_text())['total_seconds']; n=len(corners)
    forecast=setup+(prep+scoring)*n/len(selected)+boot*n/len(selected)+brute*196/checks+audit+replay+rebuild
    remaining=(datetime.datetime(2026,10,30,14,13,57,tzinfo=datetime.timezone.utc)-datetime.datetime.now(datetime.timezone.utc)).total_seconds();proceed=2*forecast+1200<=min(5400,remaining)
    write(D/'PILOT.json',{'status':'PASS' if proceed else 'STOP_BUDGET','selected':len(selected),'per_arm_language':4,'full_targets':n,'brute_checks':checks,'seconds':{'setup':setup,'preparation_calibration':prep,'all_cell_scoring':scoring,'bootstrap_2000':boot,'brute':brute,'report_rebuild':rebuild,'independent_audit':audit,'real_replay':replay,'total':time.monotonic()-started},'forecast_seconds':forecast,'twice_forecast_plus_reserve_seconds':2*forecast+1200,'remaining_hard_seconds':remaining,'proceed':proceed,'shift_and_entry':'HARNESS.json'})
    print('pilot',proceed,'forecast',forecast,'total',time.monotonic()-started,flush=True)
def main():
    assert json.loads((D/'PILOT.json').read_text())['proceed']; rows=load();t=time.monotonic();records=score(rows);scoring=time.monotonic()-t;u=universe(rows);write(G/'vectors.json',{'records':records,'universe':u});t=time.monotonic();summary=reduce_vectors(records,u);write(D/'CONFUSION.json',summary);(D/'TABLES.md').write_text(table(summary));bootstrap=time.monotonic()-t
    previous=json.loads((D.parent/'r63_depth_confusion_20261030'/'CONFUSION.json').read_text());diff=discrepancies(summary,previous)
    historical=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/r63_depth_confusion_20261030/generated/vectors.json').read_text());vector_diff=discrepancies(records,historical['records'])
    write(D/'COMPARISON.json',{'status':'AGREES' if not diff and not vector_diff else 'DISAGREES','scientific_field_discrepancies':diff,'target_vector_discrepancies':vector_diff,'cells':len(summary['cells']),'target_records':len(records),'scoring_seconds':scoring,'bootstrap_seconds':bootstrap})
    print('main',len(records),'differences',len(diff),len(vector_diff),'seconds',scoring,bootstrap,flush=True)
def validate():
    start=time.monotonic();rows=load();corners=[r for r in rows if r['corner']];payload=json.loads((G/'vectors.json').read_text());records=payload['records'];by={(r['scope'],r['arm'],r['trial']):r for r in records};checks=[]
    for arm in ARMS:
        for lang in ('en','fi'):
            target=next(r for r in corners if r['id']==arm and r['language']==lang)
            for scope in ('all',lang):
                for ref in ARMS:
                    population=[[number(r[f]) for f in FEATURES] for r in corners if r['id']==ref and (scope=='all' or r['language']==scope) and r['trial']!=target['trial']]
                    x=[number(target[f]) for f in FEATURES];b=literal(x,population);a=by[scope,arm,target['trial']]['values'][ref]
                    assert (a['outside'],a['p'])==b[:2] and a['calibration']==np.bincount(b[2],minlength=17).tolist();checks.append([scope,arm,ref,target['trial']])
    brute=time.monotonic()-start; directory=G/'independent_rebuild';directory.mkdir(exist_ok=False);t=time.monotonic()
    rebuilt=reduce_vectors(records,payload['universe']);write(directory/'CONFUSION.json',rebuilt);(directory/'TABLES.md').write_text(table(rebuilt)); assert rebuilt==json.loads((D/'CONFUSION.json').read_text()) and (directory/'TABLES.md').read_bytes()==(D/'TABLES.md').read_bytes()
    write(D/'VALIDATION.json',{'status':'PASS','brute_checks':checks,'distinct_cells':len({tuple(c[:3]) for c in checks}),'brute_seconds':brute,'rebuild_seconds':time.monotonic()-t,'rebuild':'serialized decisions and all source blocks; independent reducer, exact JSON and Markdown equality'})
    print('validation PASS brute',len(checks),'seconds',time.monotonic()-start,flush=True)
if __name__=='__main__':
    import sys
    {'pilot':pilot,'main':main,'validate':validate}[sys.argv[1]]()
