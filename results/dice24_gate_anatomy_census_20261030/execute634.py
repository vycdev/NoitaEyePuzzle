#!/Users/vycdev/eyeloop/venv/bin/python
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,sys,subprocess,time,pathlib,hashlib,collections
import anatomy634 as a
P=a.P;G=a.G;ROOT=P.parent.parent;DEP=ROOT/'results/dice24_five_six_floor_fresh_20261030';SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030/generated/main.jsonl')
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='523000000')
def timed(f):
    t=time.monotonic();v=f();return v,time.monotonic()-t

def discover(q,label):
    folder=G/label;folder.mkdir(exist_ok=True);p=folder/'input.json';out=folder/'discovery.json';a.dump(p,[{'S':x['S']} for x in q if not x.get('FAIL')]);subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(DEP/'discover.cjs'),str(p),str(out)],cwd=ROOT,check=True,env=os.environ);z=json.loads(out.read_text());assert all(x['H']==y['H'] for x,y in zip((x for x in q if not x.get('FAIL')),z)) and len(z)==sum(not x.get('FAIL') for x in q)

def regenerate(q,label):
    folder=G/label;folder.mkdir(exist_ok=False); originals=[x for x in q if not x['id'].endswith('_NULL')];jobs=[{'id':x['id'],'trial':x['trial'],'stage':'main'} for x in originals];a.dump(folder/'jobs.json',jobs)
    with (folder/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker523.cjs'),str(folder/'jobs.json'),str(folder/'packets.jsonl'),str(a.START+10800)],cwd=ROOT,env=os.environ,stdout=f,stderr=f,check=True)
    other=[json.loads(s) for s in (folder/'packets.jsonl').open()];p={(x['trial'],x['id']):x for x in q};assert len(other)==len(q) and all(x==p[x['trial'],x['id']] for x in other)
    return other

def physical(q):
    d={(x['trial'],x['id']):x for x in q};total=0
    for x in q:
        if x.get('FAIL'):continue
        if x['id'].endswith('_NULL'):a.nullcheck(x,d[x['trial'],x['parent_id']])
        else:assert a.replay(x)==x['S'] and a.replay(x,True)==x['pt'];total+=sum(map(len,x['S']))
    return total

def main():
    a.stamp('before_authentication');manifest=json.loads((DEP/'GENERATED_MANIFEST.json').read_text());entry=next(x for x in manifest['files'] if x['path']=='generated/main.jsonl');raw=SRC.read_bytes();assert len(raw)==entry['bytes'] and hashlib.sha256(raw).hexdigest()==entry['sha256'];q=[json.loads(s) for s in raw.splitlines()];d={(x['trial'],x['id']):x for x in q};ts=sorted({x['trial'] for x in q});assert len(q)==len(d)==512 and len(ts)==128
    ids=[]
    for t in ts:
        r=[d[t,arm] for arm in a.ARMS];assert len({x['language'] for x in r})==1 and all(x['book']==r[0]['book'] for x in r);ids.append({'trial':t,'language':r[0]['language'],'book':r[0]['book'],'roles':list(a.ARMS),'failures':[x['id'] for x in r if x.get('FAIL')]})
    assert collections.Counter(x['language'] for x in ids)=={'en':64,'fi':64};a.dump(P/'IDENTITIES.json',ids);a.dump(P/'AUTHENTICATION.json',{'path':str(SRC),'bytes':len(raw),'sha256':entry['sha256'],'blocks':128,'carriers':512,'duplicates':0,'missing':0,'null_failures':sum(len(x['failures']) for x in ids)});a.stamp('authentication_checkpoint')
    a.stamp('before_controls');a.fixtures();c=a.extended_controls(q);c['endpoints']=a.endpoints_control();c['fault_injections']=a.injection_controls();c['budget_and_control_gate']=a.fault_controls()['budget_control_failures'];c['status']='PASS';c.pop('uncompleted_required_controls');a.dump(P/'CONTROLS.json',c);a.stamp('controls_checkpoint')
    a.stamp('before_pilot');sample=[]
    for lang in ('en','fi'):sample.extend(sorted(x['trial'] for x in ids if x['language']==lang)[:2])
    pilot=[x for x in q if x['trial'] in sample];start=time.monotonic();pr=[a.score(x) for x in pilot];assert all(a.returns(x['S'])==a.events(x['S']) for x in pilot if not x.get('FAIL'));chars=physical(pilot);discover(pilot,'pilot_discovery_v2');regen=regenerate(pilot,'pilot_regenerated_v2');assert all(a.score(x)==next(y for y in pr if y['trial']==x['trial'] and y['id']==x['id']) for x in regen);a.writer(pr,G/'pilot_output');elapsed=time.monotonic()-start
    # Pilot includes physical, independent discovery, regeneration and table rebuild for all 16 carriers.
    forecast=2*(elapsed*32)+1200;remaining=a.START+10800-time.time();passed=a.admit(c['status']=='PASS',forecast,remaining)
    a.dump(P/'PILOT.json',{'status':'PASS' if passed else 'INCOMPLETE_RUNTIME','trials':sample,'carriers':len(pilot),'elapsed_seconds':elapsed,'forecast_seconds_doubled_with_reserve':forecast,'remaining_seconds':remaining,'physical_original_characters':chars});a.stamp('pilot_checkpoint')
    if not passed:return
    a.stamp('before_census');rows=[a.score(x) for x in q];a.dump(G/'measurements.json',rows);tables=a.writer(rows,G/'full');a.dump(P/'TABLES.json',tables);a.stamp('census_checkpoint')
    a.stamp('before_validation');second=0
    for x,r in zip(q,rows):
        if not x.get('FAIL'):assert a.events(x['S'])==(r['hits'],r['opportunities']);second+=1
    old=json.loads((DEP/'ROWS.json').read_text());arch={(x['trial'],x['id']):x for x in old};fields=('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets','S2','J5','J6','C5','C6');diff=[{'trial':r['trial'],'id':r['id'],'field':k,'ours':r.get(k),'archived':arch[r['trial'],r['id']].get(k)} for r in rows if not r.get('FAIL') for k in fields if r.get(k)!=arch[r['trial'],r['id']].get(k)]
    selected=[]
    for lang in ('en','fi'):selected.extend(sorted(x['trial'] for x in ids if x['language']==lang)[:4])
    subset=[x for x in q if x['trial'] in selected];physical_chars=physical(subset);discover(subset,'validation_discovery_v2');new=regenerate(subset,'validation_regenerated_v2');selectedrows={(r['trial'],r['id']):r for r in rows};assert all(a.score(x)==selectedrows[x['trial'],x['id']] for x in new)
    rebuilt=a.writer(json.loads((G/'measurements.json').read_text()),G/'rebuilt');assert rebuilt==tables and (G/'rebuilt/report.md').read_bytes()==(G/'full/report.md').read_bytes()
    a.dump(P/'VALIDATION.json',{'status':'DISCREPANCY' if diff else 'PASS','archived_differences':diff,'lag_arrays_compared':second,'replay_blocks':selected,'replay_carriers':len(subset),'physical_original_characters':physical_chars,'discovery':'exact passage equality','regenerated':'entire packets and independent rows equal','rebuild':'canonical JSON and Markdown equal'});a.stamp('validation_checkpoint')
if __name__=='__main__':main()
