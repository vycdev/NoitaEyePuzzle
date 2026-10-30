#!/Users/vycdev/eyeloop/venv/bin/python
import collections,json,math,pathlib,sys,time
from science711 import score,physical
from slow711 import audit
from controls711 import render
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results');mode=sys.argv[1]
selection=json.loads((G/'SELECTION.json').read_text()); timers=collections.Counter(); own=[];counts=collections.Counter(); witness=None
for cohort,name in [('661','repeat_map_delay_tension_20261030'),('680','repeat_map_repair_frontier_20261030')]:
    t=time.monotonic(); picked={x['trial'] for x in selection[cohort]['selected']}; rows={}
    for line in (ROOT/name/'generated/main/rows.jsonl').open():
        r=json.loads(line)
        if r['trial'] in picked:rows[r['trial'],r['id']]=r
    timers['row_stream']+=time.monotonic()-t
    prefix=f'pilot_{cohort}' if mode=='pilot' else cohort
    path=G/f'{prefix}_packets.jsonl'; disc=G/f'{mode}_{cohort}_discovery.jsonl'
    slow=G/f'slow_{cohort}_discovery.jsonl' if mode=='pilot' else None
    with path.open() as pf,disc.open() as df:
      sf=slow.open() if slow else None
      try:
       for line,dl in zip(pf,df):
        p=json.loads(line); found=json.loads(dl); key=(p['trial'],p['id']); assert key==(found['trial'],found['id']); H=found['H'];r=rows[key]
        if p['H']!=H:raise ValueError(('passages',key,p['H'],H))
        if sf:
            sh=json.loads(next(sf)); assert key==(sh['trial'],sh['id'])
            if sh['H']!=H:raise ValueError(('slow passages',key,H,sh['H']))
        t=time.monotonic(); z=score(p['S'],H);timers['reducers']+=time.monotonic()-t
        if sf:
            t=time.monotonic();slowval=audit(p['S'],H);timers['slow_floor']+=time.monotonic()-t
            for f,v in slowval.items():
                if z[f]!=v:raise ValueError(('slow floor',key,f,z[f],v))
        t=time.monotonic()
        for pt,ct in zip(p['pt'],p['S']):
            if physical(p['key'],pt)!=ct or physical(p['key'],ct,True)!=pt:raise ValueError(('physical',key))
        timers['physical']+=time.monotonic()-t
        fields=['passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets','hits','joint','b','lag_counts','opportunities','first_counts','risk_counts','S2','E8','R','J','M','group_corner','E','component_histogram']
        for f in fields:
            a,b=z[f],r[f]
            if f=='component_histogram':a={str(k):v for k,v in a.items()}
            same=math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-10) if isinstance(a,float) and isinstance(b,(float,int)) else a==b
            if not same:raise ValueError(('field',cohort,key,f,a,b))
            counts[f]+=1
        if (len(own)+1)%100==0:print('progress',mode,cohort,len(own)+1,dict(timers),flush=True)
        own.append({'cohort':cohort,'trial':p['trial'],'id':p['id'],'language':p['language'],'book':p['book']['id'],'Q':z['Q'],'corner':z['group_corner'],'E':z['E'],'E8':z['E8'],'R':z['R'],'J':z['J'],'M':z['M']})
      finally:
       if sf:sf.close()
    expected=(8 if mode=='pilot' else 256)*len(selection[cohort]['roles'])
    assert sum(x['cohort']==cohort for x in own)==expected,('packet count',cohort,expected)
    print(cohort,'complete',expected,'timers',dict(timers),flush=True)
t=time.monotonic();report={}
for c in ('661','680'):
 for lang in ('all','en','fi'):
    subset=[x for x in own if x['cohort']==c and (lang=='all' or x['language']==lang)]
    roles=selection[c]['roles'];report[c+'/'+lang]=render(subset,roles)[0]
timers['report']+=time.monotonic()-t
(G/f'{mode.upper()}_ROWS.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in own))
(G/f'{mode.upper()}_CHECKPOINT.json').write_text(json.dumps({'counts':dict(counts),'packets':len(own),'timers':dict(timers),'tables':report},indent=2,sort_keys=True)+'\n')
print('DONE',len(own),dict(timers),flush=True)
