from common602 import *
import collections,math,statistics,sys
import reduce602 as R
from check_path602 import check_fresh_traces
import numpy as np
def analyze(measured,seed):
    x,columns,m,langs,ts,den=R.contrast_matrix(measured);ci=R.simultaneous(x,m,langs,seed)
    primary=dict(columns=columns,margins=m.tolist(),parent_trials=ts,parent_matched_stream_counts=den,**ci)
    if ci['status']=='DEFINED':
        primary['verdict_if_main']=R.verdict(ci,m)
    else:primary['verdict_if_main']='UNRESOLVED'
    #512 is kept as a secondary dose diagnostic with its own simultaneous band.
    y,cols,mm,ls,_,dd=R.contrast_matrix(measured,(512,));secondary=dict(columns=cols,margins=mm.tolist(),matched_counts=dd,**R.simultaneous(y,mm,ls,seed+10))
    splits={}
    for l in ('en','fi'):
        sel=np.array(langs)==l
        # Language-specific bands are descriptive bootstrap bands, not part of
        # the16-contrast simultaneous primary decision.
        a=x[sel];rng=np.random.default_rng(seed+20+(l=='fi'))
        if np.all(np.isfinite(a)):
            boot=a[rng.integers(0,len(a),(20000,len(a)))].mean(axis=1)
            splits[l]=dict(n=len(a),means=a.mean(axis=0).tolist(),percentile95=np.quantile(boot,[.025,.975],axis=0).T.tolist())
        else:splits[l]=dict(n=len(a),status='UNDEFINED')
    lookup={(r['trial'],r['family'],r['h'],r['stream']):r for r in measured};rng=np.random.default_rng(seed+30);original_null={}
    for f in R.FAMILIES:
        for h in R.HS:
            z={}
            for name in R.NAMES:
                diffs=[]
                for t in ts:
                    parent=lookup[t,f,0,-1];nulls=[lookup[t,f,h,s] for s in range(4)]
                    values=[r[name] for r in nulls if r.get(name) is not None and (name in ('joint5','corner582') or r['status']=='SUCCESS')]
                    if values:diffs.append(statistics.mean(values)-parent[name])
                if diffs:
                    a=np.array(diffs);boot=a[rng.integers(0,len(a),(20000,len(a)))].mean(axis=1)
                    z[name]=dict(n_parents=len(a),null_minus_original=float(a.mean()),cluster_percentile95=np.quantile(boot,[.025,.975]).tolist())
                else:z[name]=dict(n_parents=0,status='UNDEFINED')
            original_null[f'{f}:{h}']=z
    return dict(primary=primary,secondary512=secondary,language_contrasts=splits,original_null=original_null,horizons=R.summaries(measured))
def table(a):
    lines=['| Family | h | successful / all streams | S2 median | NC normalized median | five-floor |582 corner | acceptance |',
           '|---|---:|---:|---:|---:|---:|---:|---:|']
    def median(z):return 'undefined' if z['quantiles'] is None else f"{z['quantiles'][2]:.6g}"
    for key in sorted(a['horizons'],key=lambda k:(k.split(':')[0],int(k.split(':')[1]))):
        z=a['horizons'][key]
        f,h=key.split(':');v=z['conditional_success'];b=z['unconditional_binary']
        lines.append(f"|{f}|{h}|{z['n']-z['failures']}/{z['n']}|{median(v['S2'])}|{median(v['nc_normalized'])}|{b['joint5']['mean']:.6g}|{b['corner582']['mean']:.6g}|{z.get('acceptance_rate',0):.6g}|")
    lines+=['','| Primary contrast: h minus32768 | Mean | simultaneous95 interval | margin |','|---|---:|---:|---:|']
    p=a['primary']
    for c,mu,ab,m in zip(p['columns'],p['mean'],p['intervals'],p['margins']):
        lines.append(f'|{c}|{mu:.8g}|[{ab[0]:.8g}, {ab[1]:.8g}]|{m:.6g}|' if ab is not None else f'|{c}|undefined|undefined|{m}|')
    return '\n'.join(lines)+'\n'
def measure(stage,base,n):
    clock('before_'+stage);checkfreeze('FREEZE.json');start=time.monotonic()
    originals,nulls=generate(G/stage,base,n);measured=R.make_rows(originals,nulls)
    save(D/(stage.upper()+'_TRACE_CONSUMER.json'),check_fresh_traces(originals,nulls,rows(G/stage/'traces.jsonl')))
    save(G/stage/'rows.json',measured)
    # Seal all raw measurements before reduction.
    save(D/(stage.upper()+'_MEASUREMENT_SEAL.json'),{name:pin(G/stage/name) for name in ('jobs.json','originals.jsonl','nulls.jsonl','traces.jsonl','rows.json')})
    a=analyze(measured,602702 if stage=='pilot' else 602701);save(D/(stage.upper()+'_SUMMARY.json'),a)
    (D/(stage.upper()+'_TABLE.md')).write_text(table(a))
    elapsed=time.monotonic()-start;checkfreeze('FREEZE.json');clock('checkpoint_'+stage)
    return measured,a,elapsed
def pilot():
    assert load(D/'CONTROLS.json')['status']=='PASS'
    measured,a,elapsed=measure('pilot',602000000,8);clock('before_pilot_power');start=time.monotonic()
    x,cols,m,langs,_,_=R.contrast_matrix(measured);p=R.power(x,m,langs);p['columns']=cols
    p['seconds']=time.monotonic()-start;save(D/'PILOT_POWER.json',p)
    total_elapsed=elapsed+p['seconds'];left=clock('checkpoint_pilot_power')
    forecast=2*(total_elapsed/8)*(32+4)+1200
    runtime=forecast<=left;status='UNPOWERED' if p['status']!='PASS' else 'PASS' if runtime else 'RUNTIME_STOP'
    save(D/'PILOT_GATE.json',dict(status=status,power_status=p['status'],minimum_power=p.get('minimum'),power_seconds=p['seconds'],measurement_seconds=elapsed,
      full_pilot_seconds=total_elapsed,doubled_remaining_forecast_plus20min=forecast,remaining_seconds=left,runtime_pass=runtime,
      parents=8,originals=16,null_calls=256,failures=sum(r['status']=='FAIL' for r in measured),main_authorized=status=='PASS'))
    if status=='PASS':freeze('MAIN_FREEZE.json')
def main():
    assert load(D/'PILOT_GATE.json')['status']=='PASS','main forbidden by pilot gate'
    checkfreeze('MAIN_FREEZE.json');measured,a,elapsed=measure('main',602100000,32)
    save(D/'MAIN_RESULT.json',dict(status=R.verdict(a['primary'],a['primary']['margins']),seconds=elapsed,parents=32,null_calls=1024,failures=sum(r['status']=='FAIL' for r in measured)))
def rebuild():
    clock('before_empty_regeneration');checkfreeze('FREEZE.json')
    stage='main' if (G/'main/rows.json').exists() else 'pilot';source_stage=stage;base=602100000 if stage=='main' else 602000000
    selected=trials(base,4);jobs=[dict(id=f,trial=t,stage=stage) for t in selected for f in R.FAMILIES]
    original,null=generate_jobs(G/'regeneration',jobs);r=R.make_rows(original,null);save(G/'regeneration/rows.json',r)
    save(G/'regeneration/trace_consumer.json',check_fresh_traces(original,null,rows(G/'regeneration/traces.jsonl')))
    comparisons={}
    for name,new in (('originals.jsonl',original),('nulls.jsonl',null),('traces.jsonl',rows(G/'regeneration/traces.jsonl')),('rows.json',r)):
        old=load(G/stage/name) if name.endswith('.json') else rows(G/stage/name)
        old=[z for z in old if z['trial'] in selected]
        canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
        assert canonical(old)==canonical(new),name
        comparisons[name]=dict(records=len(new),canonical_json_sha256=hashlib.sha256(canonical(new).encode()).hexdigest(),equal=True)
    # Rebuild all pilot/main reductions and tables solely from saved rows.
    tables={}
    for stage,seed in (('pilot',602702),('main',602701)):
        if not (G/stage/'rows.json').exists():continue
        a=analyze(load(G/stage/'rows.json'),seed);text=table(a)
        assert a==load(D/(stage.upper()+'_SUMMARY.json')) and text==(D/(stage.upper()+'_TABLE.md')).read_text()
        save(G/'regeneration'/(stage+'_summary.json'),a);(G/'regeneration'/(stage+'_table.md')).write_text(text);tables[stage]=True
    save(D/'REGENERATION.json',dict(status='PASS',source_stage=source_stage,paired_parents=4,language_counts=dict(en=2,fi=2),selected_trials=selected,products=comparisons,tables_rebuilt=tables))
    checkfreeze('FREEZE.json');clock('checkpoint_empty_regeneration')
if __name__=='__main__':globals()[sys.argv[1]]()
