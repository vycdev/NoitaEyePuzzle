"""Binding pilot and gated main. All draws are task namespace612000000+."""
import sys,math,time
from engine612 import *
from bridge612 import fast_smc
smc=fast_smc
from finalizer612 import summarize,ratios,verdict,FAMILIES,CELLS

def require_controls():
    names=('FINITE','ANALYTIC','ENCODERS','FINALIZER','REACHABLE','PHYSICAL','MID')
    gate=json.loads((P/'CONTROL_GATE.json').read_text())
    if not gate['pass_control']:raise RuntimeError('binding FAILED_CONTROL '+gate.get('failed','unknown'))
    controls={name:json.loads((P/('CONTROL_'+name+'.json')).read_text()) for name in names}
    failed=[name for name,x in controls.items() if not x['pass_control']]
    census=json.loads((P/'CENSUS_RESULT.json').read_text())
    if census['classification']=='UNPOWERED_CENSUS':raise RuntimeError('binding UNPOWERED census')
    if failed:raise RuntimeError('binding FAILED_CONTROL '+','.join(failed))
    return controls
def freeze():
    files=sorted([*P.glob('*.py'),*P.glob('*.cjs'),*P.glob('reference/*'),P/'PROTOCOL.json',P/'THEORY.md',P/'BOOKS.json'])
    save(P/'IMPLEMENTATION_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'files':[dict(path=str(f.relative_to(P)),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in files if f.is_file()]})
def compact(z):
    return {k:v for k,v in z.items() if k not in ('seconds','survival')}
def run_unit(book,seed,fam,unit,cell,particles,cohort):
    op,at=book.opening(seed);k=family(make_core(seed,book.A),fam);target,source=cell.split('/');rows=[];seconds=0.
    for rep in (0,1):
        z=smc(k,book,op,source,target,particles,seed+1000000+rep*10000+CELLS.index(cell)*100000)
        seconds+=z['seconds'];rows.append(dict(family=fam,language=book.meta['language'],book=book.meta['book'],opening_at=at,
             unit=unit,outer_seed=seed,replicate=rep,cell=cell,cohort=cohort,**compact(z)))
    return rows,seconds
def bootstrap_forecast(x,y,n=96,seed=612170000):
    r=rng('forecast',seed);x=np.asarray(x);y=np.asarray(y);ix=r.integers(len(x),size=(10000,n));a=x[ix].mean(1);b=y[ix].mean(1)
    if np.any(a==0)|np.any(b==0):return dict(interval=[None,None],width_decades=None,finite=False)
    z=np.log10(a/b);lo=float(np.quantile(z,.025));hi=float(np.quantile(z,.975))
    return dict(interval=[lo,hi],width_decades=hi-lo,finite=True)
def evaluate_pilot(rows,elapsed,particles):
    table=summarize(rows);checks={};all_pass=True
    for lang in ('en','fi'):
        details={};vectors={}
        for fam in ('CG8','K0','LF4-TC6','PLANTED'):
            relevant=[x for x in rows if x['language']==lang and x['family']==fam]
            units=sorted({x['unit'] for x in relevant});v=[];diff=[]
            for u in units:
                a,b=sorted([x for x in relevant if x['unit']==u],key=lambda z:z['replicate']);a=a['estimate'];b=b['estimate'];v.append((a+b)/2)
                diff.append(abs(math.log10(a/b)) if a and b else 0. if a==b else math.inf)
            vectors[fam]=v
            details[fam]=dict(mean=float(np.mean(v)),median_replicate_log10_difference=float(np.median(diff)),
                              extinct_inner=sum(x['estimate']==0 for x in relevant),inner_total=len(relevant),
                              extinction_fraction=sum(x['estimate']==0 for x in relevant)/len(relevant))
        a=all(details[f]['median_replicate_log10_difference']<=.5 for f in ('K0','LF4-TC6'))
        b=any(details[f]['extinction_fraction']<.5 for f in ('K0','LF4-TC6'))
        forecast=bootstrap_forecast(vectors['LF4-TC6'],vectors['K0'],seed=612170000+(lang=='fi'))
        k=details['K0']['mean'];cg=details['CG8']['mean'];mix=details['PLANTED']['mean']
        expected_ratio=(7*k+cg)/(8*k) if k else None;observed_ratio=mix/k if k else None
        direction=expected_ratio is not None and observed_ratio is not None and (expected_ratio-1)*(observed_ratio-1)>0
        c=forecast['finite'] and forecast['width_decades']<=2 and direction
        details.update(gate_a=a,gate_b=b,gate_c=c,main96_log_ratio_forecast=forecast,
            planted_expected_ratio_from_component_means=expected_ratio,planted_observed_ratio=observed_ratio,planted_direction_pass=direction)
        checks[lang]=details;all_pass &= a and b and c
    # Four primary cells; conservatively use the maximum measured per-system runtime.
    forecast_seconds=2*elapsed*(96*2*3*4*2/len(rows))
    selected_main=96
    remaining=14400-(time.time()-START['epoch'])
    if forecast_seconds+1500>remaining:
        selected_main=48;forecast_seconds/=2
        for lang in ('en','fi'):
            d=checks[lang];rel=[r for r in rows if r['language']==lang]
            def vec(fam):
                return [sum(x['estimate'] for x in rel if x['family']==fam and x['unit']==u)/2 for u in range(16)]
            forecast=bootstrap_forecast(vec('LF4-TC6'),vec('K0'),n=48,seed=612170010+(lang=='fi'))
            d['main_selected_log_ratio_forecast']=forecast
            all_pass &= forecast['finite'] and forecast['width_decades']<=2
    runtime_pass=forecast_seconds+1500<=remaining
    # Menu-size scaling is indicative only, not a confidence guarantee.
    needed={}
    for lang,d in checks.items():
        width=d['main96_log_ratio_forecast']['width_decades'];diff=max(d[f]['median_replicate_log10_difference'] for f in ('K0','LF4-TC6'))
        needed[lang]=dict(outer_for_two_decades=math.ceil(96*(width/2)**2) if width is not None else None,
            particles_for_half_decade=math.ceil(particles*(diff/.5)**2) if math.isfinite(diff) else None,
            qualification='variance1/n extrapolation only; extinct pilot cannot identify unseen key/source tails')
    return plain(dict(particles=particles,checks=checks,gate_d=runtime_pass,forecast_main_seconds=forecast_seconds,
        selected_main_outer=selected_main,available_seconds=remaining,elapsed_seconds=elapsed,pass_power=bool(all_pass and runtime_pass),needed=needed,
        extinction_bound='No nontrivial distribution-free probability bound from SMC extinction; exact bound0<=P<=1. Particle genealogies are correlated.'))

def pilot():
    require_controls();freeze();clock('pilot_start');bs=books();pilot_begin=time.monotonic();all_receipts=[]
    for particles in (4096,16384,65536):
        if time.monotonic()-pilot_begin>1800:break
        clock('pilot_size_start',particles=particles);begin=time.monotonic();rows=[]
        # Component CG8 is measured before either family or the planted mixture.
        for fam in ('CG8','K0','LF4-TC6','PLANTED'):
            for lang in ('en','fi'):
                pool=[b for b in bs if b.meta['language']==lang]
                chosen=set(rng('planted-allocation',lang).choice(16,2,replace=False).tolist())
                for u in range(16):
                    seed=612100000+(10000 if lang=='fi' else 0)+u;book=pool[u%len(pool)]
                    physical='CG8' if fam=='PLANTED' and u in chosen else 'K0' if fam=='PLANTED' else fam
                    rr,_=run_unit(book,seed,physical,u,'T2/S2',particles,'pilot')
                    for row in rr:row['family']=fam;row['physical_family']=physical
                    rows.extend(rr)
            clock('pilot_component_complete',particles=particles,family=fam)
        elapsed=time.monotonic()-begin;receipt=evaluate_pilot(rows,elapsed,particles);all_receipts.append(receipt)
        save(P/f'PILOT_{particles}.json',receipt)
        (G/f'pilot_{particles}.jsonl').write_text(''.join(canonical(x)+'\n' for x in rows))
        save(P/f'PILOT_TABLE_{particles}.json',summarize(rows));clock('pilot_size_complete',particles=particles,pass_power=receipt['pass_power'])
        if receipt['pass_power']:
            save(P/'PILOT_GATE.json',dict(verdict='POWERED',selected_particles=particles,selected_main_outer=receipt['selected_main_outer'],attempts=all_receipts));return
    save(P/'PILOT_GATE.json',dict(verdict='UNPOWERED',selected_particles=None,attempts=all_receipts));clock('pilot_stopped_unpowered')

def main_run():
    require_controls();gate=json.loads((P/'PILOT_GATE.json').read_text())
    if gate['verdict']!='POWERED':raise RuntimeError('binding UNPOWERED: main prohibited')
    particles=gate['selected_particles'];bs=books();clock('main_start',particles=particles)
    out=G/'main_rows.jsonl'
    if out.exists():raise FileExistsError('main already exists')
    with out.open('w') as stream:
        for lang in ('en','fi'):
            pool=[b for b in bs if b.meta['language']==lang]
            for u in range(gate['selected_main_outer']):
                if time.time()-START['epoch']>14400-1500:raise TimeoutError('delivery reserve: main incomplete')
                book=pool[u%len(pool)];seed=612200000+(10000 if lang=='fi' else 0)+u
                for fam in FAMILIES:
                    for cell in CELLS:
                        rr,_=run_unit(book,seed,fam,u,cell,particles,'main')
                        for row in rr:stream.write(canonical(row)+'\n')
                stream.flush()
                if u%8==0:clock('main_checkpoint',language=lang,outer_done=u+1)
    rows=[json.loads(s) for s in out.read_text().splitlines()];table=summarize(rows);ratio=ratios(table)
    save(P/'MAIN_TABLE.json',table);save(P/'RATIOS.json',ratio);save(P/'VERDICT.json',verdict(table,ratio));clock('main_complete',rows=len(rows))
if __name__=='__main__':{'pilot':pilot,'main':main_run}[sys.argv[1]]()
