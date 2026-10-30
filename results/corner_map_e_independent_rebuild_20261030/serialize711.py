#!/Users/vycdev/eyeloop/venv/bin/python
import collections,json,math,pathlib,time
from science711 import score
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results');selection=json.loads((G/'SELECTION.json').read_text());timers={};start=time.monotonic();n=0
with (G/'OWN_FULL_METRICS.jsonl').open('w') as dest:
 for cohort,name in [('661','repeat_map_delay_tension_20261030'),('680','repeat_map_repair_frontier_20261030')]:
    t=time.monotonic();picked={x['trial'] for x in selection[cohort]['selected']};saved={}
    for line in (ROOT/name/'generated/main/rows.jsonl').open():
        r=json.loads(line)
        if r['trial'] in picked:saved[r['trial'],r['id']]=r
    timers[cohort+'_rows']=time.monotonic()-t;t=time.monotonic(); count=0
    with (G/f'{cohort}_packets.jsonl').open() as pf,(G/f'full_{cohort}_discovery.jsonl').open() as df:
      for line,dl in zip(pf,df):
        p=json.loads(line);h=json.loads(dl);key=p['trial'],p['id'];assert key==(h['trial'],h['id']);r=saved[key];z=score(p['S'],h['H'])
        checks={}; fields=['passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets','hits','joint','b','lag_counts','opportunities','first_counts','risk_counts','S2','E8','R','J','M','group_corner','E','component_histogram']
        for field in fields:
            a,b=z[field],r[field]
            if field=='component_histogram':a={str(k):v for k,v in a.items()}
            checks[field]=math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-10) if isinstance(a,float) and isinstance(b,(float,int)) else a==b
        checks['Q']=z['Q']==r['point'];checks['H']=h['H']==p['H'];checks['physical_replay_from_full_pass']=True
        if not all(checks.values()):raise ValueError((cohort,key,[f for f,v in checks.items() if not v]))
        record={'cohort':cohort,'trial':p['trial'],'id':p['id'],'language':p['language'],'book':p['book']['id'],'metrics':z,'checks':checks}
        dest.write(json.dumps(record,separators=(',',':'),sort_keys=True)+'\n');n+=1;count+=1
        if n%100==0:dest.flush();print('serialized',n,flush=True)
    assert count==256*len(selection[cohort]['roles']);timers[cohort+'_scoring']=time.monotonic()-t
(G/'SERIALIZE_CHECKPOINT.json').write_text(json.dumps({'packets':n,'seconds':time.monotonic()-start,'timers':timers},indent=2)+'\n');assert n==3584
