from common698 import *
from design698 import prototype
from stats698 import solve_x,q_search,ari,SIZES,REPORT_WALL,REPORT_DET
from check698 import certify,passage_certificate,literal_mi
from graph646 import recount
from physical698 import check_original,verify_null
from final698 import finalize,value,decide,evaluate
import numpy as np
import math
from scipy.stats import beta
from functools import lru_cache

def make_jobs(stage,n):
    offset=698010000 if stage=='pilot' else 698100000
    jobs=[];protos={};cursors={'en':offset,'fi':offset};ordinals={'en':0,'fi':0}
    for block in range(n):
        language='en' if block%2==0 else 'fi';t=cursors[language]
        while (t%9<3)!=(language=='en'):t+=1
        cursors[language]=t+1;ordinal=ordinals[language];ordinals[language]+=1
        r=t%9;rot=(r+1)%3 if r<3 else 3+(r-3+1)%6
        tag=str(block);protos[tag]=prototype('DP24',27 if language=='en' else 30,replica=t)
        for arm in ('DP24','K0','R_6_3'):
            jobs.append(dict(stage=stage,trial=t,source_trial=t-r+rot,id=arm,prototype=tag,block=block,language=language,fold=ordinal%2))
    return jobs,protos

def read_packets(path):
    with pathlib.Path(path).open() as f:
        for line in f:
            if line.strip():yield json.loads(line)

def analyze(q):
    start=time.perf_counter()
    base={k:q[k] for k in ('stage','trial','source_trial','id','block','language','fold','book')}
    if q.get('FAIL'):return dict(**base,FAIL=True,reason=q['reason'],J5=None),dict(validation=0,CP=0,Q=0,other=0)
    S,H=q['S'],q['H'];a=time.perf_counter();floors=recount(S,H)
    j5=floors['passages']>=18 and floors['extras']>=13 and floors['closures']>=69 and floors['closure_status']!='UNKNOWN' and floors['noncommuting']>=119 and floors['triangle_agreements']>=25 and floors['triangle_failures']==0
    x=solve_x(H);x32=solve_x(H,sizes=(32,)*5,cap=REPORT_WALL,det=REPORT_DET,exact_sizes=False);b=time.perf_counter()
    certify(S,H,x);certify(S,H,x32,(32,)*5,False)
    qv=q_search(S,H,x);c=time.perf_counter()
    passage_certificate(H,x['selected'],qv['restricted']['partition'],SIZES)
    for name in ('restricted','unrestricted'):
        assert abs(literal_mi(S,qv[name]['partition'])-qv[name]['value'])<1e-10
        assert sorted(__import__('collections').Counter(qv[name]['partition']).values())==[11,24,24,24]
    truth=None;only=None;empty=len(x['selected'])==0;true_count=None
    if q['id']=='DP24':
        k=q['key'];truth=[-1]*83
        for j,g in enumerate(k['voices']):
            for p in range(g['n']):truth[k['D'][g['offset']+p]]=j
        assert all(truth[c]==k['route'][a] for pt,out in zip(q['pt'],S) for a,c in zip(pt,out))
        true=[q['pt'][h['i']][h['start']:h['end']]==q['pt'][h['j']][h['other_start']:h['other_end']] for h in H]
        only=all(true[i] for i in x['selected']);true_count=sum(true[i] for i in x['selected'])
    result=dict(**base,J5=bool(j5),floors=floors,x=x,x32=x32,q=qv,only_true=only,selected_empty=empty,selected_true_count=true_count,selected_count=len(x['selected']),ari_x=ari(truth,x['partition']) if truth else None,ari_q=ari(truth,qv['restricted']['partition']) if truth else None,ari_unrestricted=ari(truth,qv['unrestricted']['partition']) if truth else None,output_sha256=digest(S))
    return result,dict(CP=x['cp_seconds']+x32['cp_seconds'],Q=c-b,other=time.perf_counter()-start-(x['cp_seconds']+x32['cp_seconds'])-(c-b),validation=time.perf_counter()-c)

def stage(stage,n):
    clock(stage+'_before');start=time.perf_counter();jobs,protos=make_jobs(stage,n)
    save(G/f'{stage}_jobs.json',jobs);save(G/f'{stage}_prototypes.json',protos)
    setup=time.perf_counter()-start
    os.environ['RESEARCH_DEADLINE']=str(min(DEADLINE-1200,time.time()+2700 if stage=='main' else time.time()+1800))
    a=time.perf_counter();node(P/'worker698.cjs',G/f'{stage}_jobs.json',G/f'{stage}_prototypes.json',G/f'{stage}_packets.jsonl');generation=time.perf_counter()-a
    rows=[];timings=dict(CP=0.,Q=0.,other=0.,validation=0.);characters=0;nulls=0;original=None
    with (G/f'{stage}_rows.jsonl').open('x') as dst:
        for i,q in enumerate(read_packets(G/f'{stage}_packets.jsonl')):
            if q['id']=='DP24':original=q
            a=time.perf_counter()
            if q['id']=='DP24_NULL':
                if not q.get('FAIL'):verify_null(original,q);nulls+=1
            else:characters+=check_original(q)
            timings['validation']+=time.perf_counter()-a
            row,tm=analyze(q);rows.append(row);dst.write(json.dumps(row,sort_keys=True)+'\n');dst.flush()
            for k,v in tm.items():timings[k]+=v
            if (i+1)%32==0:clock(f'{stage}_checkpoint_{i+1}_groups')
            assert time.time()<float(os.environ['RESEARCH_DEADLINE']),'stage time limit'
    save(G/f'{stage}_ROWS.json',rows)
    compact=[dict(block=r['block'],id=r['id'],language=r['language'],fold=r['fold'],trial=r['trial'],J5=r.get('J5'),FAIL=r.get('FAIL',False),X_lower=r.get('x',{}).get('lower'),X_upper=r.get('x',{}).get('upper'),X_exact=r.get('x',{}).get('exact'),Q=r.get('q',{}).get('restricted',{}).get('value'),Q_unrestricted=r.get('q',{}).get('unrestricted',{}).get('value'),X32_lower=r.get('x32',{}).get('lower'),X32_upper=r.get('x32',{}).get('upper'),ARI_X=r.get('ari_x'),ARI_Q=r.get('ari_q'),only_true=r.get('only_true'),selected=r.get('selected_count'),empty_selected=r.get('selected_empty')) for r in rows]
    for arm in ('DP24','K0','R_6_3','DP24_NULL'):save(P/f'{stage.upper()}_{arm}_ROWS.json',[r for r in compact if r['id']==arm])
    total=time.perf_counter()-start
    timing=dict(blocks=n,groups=len(rows),setup=setup,generation_including_null=generation,**timings,total=total,physical_characters=characters,checked_nulls=nulls)
    save(P/f'{stage.upper()}_TIMING.json',timing)
    clock(stage+'_checkpoint');return rows,timing

def signflip(differences):
    d=np.array([d for d in differences if abs(d)>1e-12],dtype=float);half=len(d)//2
    def sums(v):
        x=np.zeros(1)
        for d in v:x=np.concatenate([x,x+d])
        return x
    left=sums(d[:half]);right=np.sort(sums(d[half:]));count=int(np.searchsorted(right,-left+1e-10,side='right').sum())
    return dict(n_nonzero=len(d),numerator=count,denominator=2**len(d),p=count/2**len(d),sum_difference=float(d.sum()))

def pilot_gate(rows):
    tests={}
    for stat in ('X','Q'):
        diff=[]
        for block in range(32):
            pair={r['id']:r for r in rows if r['block']==block}
            diff.append(value(pair['DP24'],stat)-value(pair['K0'],stat,True))
        tests[stat]=dict(**signflip(diff),differences=diff)
    passed=any(v['p']<=.05 and v['sum_difference']>0 for v in tests.values())
    out=dict(pass_gate=passed,tests=tests,conservative_intervals=True)
    save(P/'PILOT_GATE.json',out);return passed

def power_simulation(rows,n):
    rng=np.random.default_rng(698000950);arms=('DP24','K0','R_6_3','DP24_NULL');by={(r['block'],r['id']):r for r in rows}
    actual=np.zeros((32,4,2));cal=np.zeros_like(actual);j5=np.zeros((32,4),bool);failed=np.zeros((32,4),bool)
    for b in range(32):
        for a,arm in enumerate(arms):
            r=by[b,arm];j5[b,a]=r.get('J5',False) is True;failed[b,a]=r.get('FAIL',False)
            for s,stat in enumerate(('X','Q')):
                actual[b,a,s]=value(r,stat) or 0.;cal[b,a,s]=value(r,stat,True) or 0.
    @lru_cache(None)
    def lower(k,m):return float(beta.ppf(.025,k,m-k+1)) if k else 0.
    successes=0;primary=[0,0];simulations=1000
    for rep in range(simulations):
        draw=np.empty(n,int);draw[::2]=2*rng.integers(0,16,n//2);draw[1::2]=2*rng.integers(0,16,n//2)+1
        vals=actual[draw];calib=cal[draw];js=j5[draw];fs=failed[draw]
        language=np.arange(n)%2;fold=(np.arange(n)//2)%2;passed=[]
        for s in range(2):
            detection=np.zeros((n,4),bool)
            for f in (0,1):
                train=calib[fold!=f,1:3,s].ravel();threshold=np.sort(train)[max(0,math.ceil(.99*len(train))-1)]
                detection[fold==f]=vals[fold==f,:,s]>threshold+1e-12
            detection[:,1:]|=fs[:,1:]
            good=True
            for lang in (-1,0,1):
                lm=np.ones(n,bool) if lang<0 else language==lang
                for usej in (False,True):
                    for a in range(4):
                        mask=lm & (js[:,a] if usej else np.ones(n,bool));m=int(mask.sum());k=int(detection[mask,a].sum())
                        if not m or (a==0 and (k/m<.8 or lower(k,m)<.65)) or (a>0 and k/m>.03):good=False
            passed.append(good);primary[s]+=good
        successes+=any(passed)
    from final698 import interval
    out=dict(n=n,simulations=simulations,successes=successes,power=successes/simulations,ci95=interval(successes,simulations),by_primary=dict(zip(('X','Q'),primary)),pass_gate=successes/simulations>=.80,method='stratified empirical paired-block bootstrap, observed joint pilot separation; not a guaranteed population power bound')
    save(P/'POWER_GATE.json',dict(out,**{'pass':out['pass_gate']}));return out

def run():
    assert (P/'PRE_PILOT_SEAL.json').exists()
    clock('stage3_before');rows,timing=stage('pilot',32)
    preliminary=finalize(rows,G/'pilot_report',metadata=dict(cohort='pilot',excluded_from_main=True))
    if not pilot_gate(rows):
        save(P/'STOP.json',dict(verdict='STATISTIC_WEAK',stage='pilot gate a',reason='Neither X nor Q achieves the frozen one-sided exact paired sign-flip p<=.05'))
        finalize(rows,P/'FINAL',power=False,metadata=dict(cohort='pilot_only',reason='STATISTIC_WEAK gate a'));clock('stage3_checkpoint_stop');return
    # Whole generation includes null time; show it explicitly rather than
    # pretending to have measured an uninstrumented subcomponent separately.
    forecasts=[];chosen=None
    for n in (512,256):
        per=timing['total']/32
        components=dict(setup=timing['setup']*n/32,generation_and_null=timing['generation_including_null']*n/32,CP=timing['CP']*n/32,Q=timing['Q']*n/32,other=timing['other']*n/32,validation=max(30.,timing['validation']*n/32)+90.)
        forecast=2*sum(components.values());fits=forecast<=2700 and forecast<DEADLINE-time.time()-1200
        forecasts.append(dict(n=n,components=components,doubled_seconds=forecast,fits=fits))
        if chosen is None and fits:chosen=n
    save(P/'RUNTIME_FORECAST.json',dict(candidates=forecasts,chosen=chosen,CP_caps_unchanged=True))
    if chosen is None:
        save(P/'STOP.json',dict(verdict='STATISTIC_WEAK',stage='pilot gate c',reason='Doubled 256-block forecast exceeds 45-minute main or delivery reserve'))
        finalize(rows,P/'FINAL',power=False,metadata=dict(cohort='pilot_only',reason='runtime gate c'));clock('stage3_checkpoint_stop');return
    power=power_simulation(rows,chosen);clock('stage3_checkpoint')
    seal('PRE_MAIN_SEAL.json',[P/'PRE_PILOT_SEAL.json',G/'pilot_ROWS.json',P/'PILOT_GATE.json',P/'RUNTIME_FORECAST.json',P/'POWER_GATE.json'])
    main,tm=stage('main',chosen);finalize(main,P/'FINAL',power=power['pass_gate'],metadata=dict(cohort='fresh_main',blocks=chosen,power=power))
    clock('stage4_checkpoint')

if __name__=='__main__':
    try:run()
    except Exception as e:
        import traceback
        save(P/'FAILED_CONTROL.json',dict(verdict='FAILED_CONTROL',error=repr(e),traceback=traceback.format_exc(),reason='Second logic/execution failure; no repair allowed'))
        raise
