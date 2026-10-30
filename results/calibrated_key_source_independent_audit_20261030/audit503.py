#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 503: ciphertext projection, independent counters and fixed reducer."""
import collections, hashlib, itertools, json, math, pathlib, statistics, sys, time
import numpy as np
from scipy.stats import beta, binom
ROOT=pathlib.Path(__file__).resolve().parent
GEN=ROOT/'generated'
SOURCE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/key_source_calibrated_window_fresh_run_20261030')
PREFIX='factory/results/key_source_two_lever_corner_20261030/generated/'
ARMS=['NAT','OR4_SUF_0.375','OR3_SUF_0.875','OR2_FULL_0.3125']
FLOORS={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def dump(path,obj): path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def median(xs):
    return statistics.median(xs) if xs and all(x is not None for x in xs) else None

def counters(s):
    r=[0]*64; e=[0]*64; q=[0]*64
    for a,b in itertools.combinations(s,2):
        n=min(len(a),len(b)); d=next((i for i in range(n) if a[i]!=b[i]),n)
        if d==0 or d==n: continue
        active=True
        for k in range(1,min(64,n-d-1)+1):
            same=a[d+k]==b[d+k]; r[k-1]+=same
            if active:
                q[k-1]+=1
                if same: e[k-1]+=1; active=False
    return r,e,q

def counters2(s):
    r=[0]*64;e=[0]*64;q=[0]*64
    for i in range(len(s)):
        for j in range(i+1,len(s)):
            a,b=s[i],s[j]; n=min(len(a),len(b))
            mismatch=[t for t in range(n) if a[t]!=b[t]]
            if not mismatch or mismatch[0]==0: continue
            d=mismatch[0]; end=min(64,n-d-1)
            matches=[t-d for t in range(d+1,d+end+1) if a[t]==b[t]]
            for k in matches:r[k-1]+=1
            first=matches[0] if matches else end+1
            if matches:e[first-1]+=1
            for k in range(min(first,end)):q[k]+=1
    return r,e,q

def is_corner(s2,e8,joint):
    return bool(joint and 55<=s2<=80 and e8 is not None and e8<=.227)

def measure(p,g):
    s=p['S']; r,e,q=counters(s); assert (r,e,q)==counters2(s)
    for h in p['H']:
        a=s[h['i']][h['start']:h['end']]; b=s[h['j']][h['other_start']:h['other_end']]
        assert len(a)==len(b)==h['length'] and h['other_start']-h['start']==h['offset']
        pairs=sorted(set(zip(a,b)))
        assert [list(x) for x in pairs]==h['arrows']
        assert len({x for x,y in pairs})==len({y for x,y in pairs})==len(pairs)
    hits={k:g[k]>=v for k,v in FLOORS.items()}
    hits['closures'] &= g['closure_status']!='UNKNOWN'
    hits['triangle_agreements'] &= g['triangle_failures']==0
    s2=sum(r[:32]); e8=sum(r[:8])/s2 if s2 else None
    joint=all(hits.values())
    return dict(stage=p['stage'],id=p['id'],trial=p['trial'],language=p['language'],book=p['book'],lag_counts=r,events=e,risk=q,S2=s2,E8=e8,hits=hits,joint=joint,corner=is_corner(s2,e8,joint))

def aggregate(rows,seed=503000001,reps=4000):
    rng=np.random.default_rng(seed); out={}
    for ident in sorted({r['id'] for r in rows}):
        rr=[r for r in rows if r['id']==ident]; n=len(rr); k=sum(x['joint'] for x in rr)
        vals=[x['E8'] for x in rr]; by=[[x for x in rr if x['language']==l] for l in ('en','fi')]
        ci=None
        if all(x is not None for x in vals) and all(by):
            draws=[]
            for _ in range(reps):
                sample=[g[int(i)]['E8'] for g in by for i in rng.integers(0,len(g),len(g))]
                draws.append(median(sample))
            ci=[float(x) for x in np.quantile(draws,[.025,.975])]
        ev=[sum(x['events'][i] for x in rr) for i in range(8)]; risk=[sum(x['risk'][i] for x in rr) for i in range(8)]
        e1,e2=sum(ev[:4]),sum(ev[4:]); q1,q2=sum(risk[:4]),sum(risk[4:]); H=(e2/q2)/(e1/q1) if q1 and q2 and e1 else None
        out[ident]=dict(n=n,S2=median([x['S2'] for x in rr]),E8=median(vals),E8_CI=ci,joint=k,joint_CI=[float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.],corner=sum(x['corner'] for x in rr),floor_hits={f:sum(x['hits'][f] for x in rr) for f in FLOORS},events_1_4=e1,risk_1_4=q1,events_5_8=e2,risk_5_8=q2,H=H)
    return out

def verdict(agg,control=True):
    cells=ARMS[1:]; best=min(cells,key=lambda a:(-agg[a]['corner'],agg[a]['E8'] if agg[a]['E8'] is not None else math.inf,abs(agg[a]['S2']-67),cells.index(a)))
    b=agg[best]; null=agg[best+'_NULL']; killed=b['corner']>0 and null['corner']>=b['corner']
    escape=[a for a in cells if agg[a]['E8'] is not None and agg[a]['E8']<=.227 and 55<=agg[a]['S2']<=80 and agg[a]['joint']>=10]
    no_escape=all(agg[a]['E8_CI'] is not None and agg[a]['E8_CI'][0]>.227 for a in cells)
    v='FAILED_CONTROL' if not control else 'NULL_REACHES' if killed else 'NO_TWO_LEVER_ESCAPE' if no_escape else 'TWO_LEVER_ESCAPE' if escape else 'TWO_LEVER_PARTIAL'
    return dict(best=best,null_kill=killed,escape=escape,verdict=v,hazard_mismatch=[a for a in escape if agg[a]['H'] is not None and agg[a]['H']<=1] if v=='TWO_LEVER_ESCAPE' else [])

def inference(rows):
    p=[]
    for arm in ARMS[1:]:
        for ref in ('NAT',arm+'_NULL'):
            a={r['trial']:r['E8'] for r in rows if r['id']==arm}; b={r['trial']:r['E8'] for r in rows if r['id']==ref}; assert a.keys()==b.keys()
            d=[a[k]-b[k] for k in a if a[k] is not None and b[k] is not None]; neg=sum(x<0 for x in d); pos=sum(x>0 for x in d)
            p.append(dict(arm=arm,ref=ref,negative=neg,positive=pos,ties=len(d)-neg-pos,p=float(binom.cdf(neg,neg+pos,.5) if False else binom.sf(neg-1,neg+pos,.5))))
    order=sorted(range(len(p)),key=lambda i:p[i]['p']); current=0
    for rank,i in enumerate(order):
        current=max(current,min(1.,p[i]['p']*(len(p)-rank)));p[i]['holm']=current
    return p

def report(a,v):
    lines=['# Independent numerical report','',f"Verdict: {v['verdict']}; best: {v['best']}; null kill: {v['null_kill']}.",'','| arm | n | S2 | E8 | E8 CI | joint | corner | H |','|---|---:|---:|---:|---|---:|---:|---:|']
    for name,x in a.items():
        lines.append(f"| {name} | {x['n']} | {x['S2']} | {x['E8']} | {x['E8_CI']} | {x['joint']} | {x['corner']} | {x['H']} |")
    return '\n'.join(lines)+'\n'

def compare(x,y):
    if type(x)!=type(y): return False
    if isinstance(x,dict): return x.keys()==y.keys() and all(compare(x[k],y[k]) for k in x)
    if isinstance(x,list): return len(x)==len(y) and all(compare(a,b) for a,b in zip(x,y))
    if isinstance(x,float): return abs(x-y)<=1e-9
    return x==y

def preparation():
    GEN.mkdir(exist_ok=True)
    # Each independent pair shares its first position, diverges at one, then has designated return clocks.
    def packet(lags,ident='NAT',trial=1,lang='en',length=70):
        a=[0]*length; b=[1]*length; b[0]=0
        for k in lags:
            if 1+k<length:b[1+k]=0
        return dict(stage='artificial',id=ident,trial=trial,language=lang,book={'id':'artificial'},S=[a,b],H=[])
    g={**FLOORS,'closure_status':'SAT','triangle_failures':0}
    for k in (8,9,32,33):
        r=measure(packet([k]),g); assert r['lag_counts'][k-1]==1 and sum(r['events'])==1 and sum(r['risk'])==k
        assert r['S2']==int(k<=32)
    for lags in ([],[1,8,9,32,33]):
        x=packet(lags); assert counters(x['S'])==counters2(x['S'])
    z=measure(packet([]),g); assert z['E8'] is None and sum(z['events'])==0
    assert measure(packet([],length=4),g)['risk'][:4]==[1,1,0,0]
    assert aggregate([z],reps=4)['NAT']['E8_CI'] is None
    assert aggregate([z],reps=4)['NAT']['H'] is None
    hazard=aggregate([measure(packet([1],trial=1,lang='en'),g),measure(packet([5],trial=2,lang='fi'),g)],reps=4)['NAT']
    assert (hazard['events_1_4'],hazard['risk_1_4'],hazard['events_5_8'],hazard['risk_5_8'],hazard['H'])==(1,5,1,1,5.0)
    marginal=[]
    for i,key in enumerate(FLOORS):
        bad=dict(g);bad[key]-=1;marginal.append(measure(packet([8],trial=i,lang='en' if i<3 else 'fi'),bad))
    am=aggregate(marginal,reps=4)['NAT'];assert all(n==5 for n in am['floor_hits'].values()) and am['joint']==0
    for key in FLOORS:
        bad=dict(g); bad[key]-=1; assert not measure(packet([8]),bad)['joint']
    for key,value in [('closure_status','UNKNOWN'),('triangle_failures',1)]:
        bad=dict(g);bad[key]=value;assert not measure(packet([8]),bad)['joint']
    # Serialize coherent 32-group carriers and graph projections, then use the actual pipeline.
    packets=[];graphs=[]
    for t in range(32):
        lang='en' if t<16 else 'fi'
        for ident in ARMS+[a+'_NULL' for a in ARMS]:
            lags=list(range(9,33)) if ident in ARMS[1:] else list(range(1,9))
            packets.append(packet(lags,ident,t,lang));graphs.append(dict(g))
    dump(GEN/'instrument_packets.json',packets);dump(GEN/'instrument_graph.json',graphs)
    pp=json.loads((GEN/'instrument_packets.json').read_text());gg=json.loads((GEN/'instrument_graph.json').read_text())
    rows=[measure(p,x) for p,x in zip(pp,gg)];dump(GEN/'instrument_rows.json',rows)
    agg=aggregate(rows); tests=inference(rows); assert all(x['negative']==32 and x['holm']<.001 for x in tests)
    assert all(r['E8']==0 for r in rows if r['id'] in ARMS[1:])
    # Eleven sequences yield 55 pairwise late returns and a real corner.
    cp=packet([],length=12); cp['S']=[[0,i+1]+[i+1]*8+[0, i+1] for i in range(11)]
    corner=measure(cp,g); assert corner['S2']==55 and corner['E8']==0 and corner['corner']
    for key in FLOORS:
        bad=dict(g); bad[key]-=1; assert not measure(cp,bad)['corner']
    for s2,e8,joint,expected in [(55,.227,True,True),(80,.227,True,True),(54,.227,True,False),(81,.227,True,False),(55,.22700001,True,False),(55,None,True,False),(55,.227,False,False)]:
        assert is_corner(s2,e8,joint)==expected
    a={x:dict(S2=67,E8=.2,E8_CI=[.1,.3],joint=10,corner=0,H=.8) for x in ARMS+[x+'_NULL' for x in ARMS]}
    assert verdict(a)['verdict']=='TWO_LEVER_ESCAPE' and verdict(a)['best']==ARMS[1]
    assert verdict(a)['hazard_mismatch']==ARMS[1:]
    assert not verdict(a)['null_kill']
    assert verdict(a,False)['verdict']=='FAILED_CONTROL'
    a[ARMS[1]]['corner']=1;a[ARMS[1]+'_NULL']['corner']=1;assert verdict(a)['verdict']=='NULL_REACHES'
    a[ARMS[1]+'_NULL']['corner']=0
    for arm in ARMS[1:]:a[arm].update(E8=.3,E8_CI=[.228,.4],joint=0)
    assert verdict(a)['verdict']=='NO_TWO_LEVER_ESCAPE'
    a[ARMS[1]]['E8_CI']=[.227,.4];assert verdict(a)['verdict']=='TWO_LEVER_PARTIAL'
    a[ARMS[1]]['E8']=None;a[ARMS[1]]['E8_CI']=None;assert verdict(a)['verdict']=='TWO_LEVER_PARTIAL'
    # exact sign, Holm, exact binomial interval and stable seeded group indices
    assert abs(binom.sf(3,4,.5)-.0625)<1e-15
    assert abs(beta.ppf(.975,1,32)-(1-.025**(1/32)))<1e-12
    rng=np.random.default_rng(7); inds=rng.integers(0,3,3).tolist(); assert inds==[2,1,2]
    v=verdict(agg); payload={'rows':rows,'aggregate':agg,'inference':tests,'decision':v,'prose':report(agg,v)}
    dump(GEN/'instrument_result.json',payload); restored=json.loads((GEN/'instrument_result.json').read_text()); assert compare(payload,restored)
    for field in ('identity','count','verdict','prose'):
        altered=json.loads(json.dumps(restored))
        if field=='identity':altered['rows'][0]['trial']+=1
        elif field=='count':altered['aggregate']['NAT']['joint']+=1
        elif field=='verdict':altered['decision']['verdict']='CORRUPT'
        else:altered['prose']+='corrupt'
        dump(GEN/('instrument_corrupt_'+field+'.json'),altered)
        assert sha(GEN/('instrument_corrupt_'+field+'.json'))!=sha(GEN/'instrument_result.json') and not compare(restored,altered)
    rows2=[measure(p,x) for p,x in zip(json.loads((GEN/'instrument_packets.json').read_text()),json.loads((GEN/'instrument_graph.json').read_text()))]
    a2=aggregate(rows2);v2=verdict(a2); rebuilt={'rows':rows2,'aggregate':a2,'inference':inference(rows2),'decision':v2,'prose':report(a2,v2)}
    assert compare(payload,rebuilt)
    dump(ROOT/'PREPARATION.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'status':'PASS','carriers':len(rows),'late_contrast':'32/32 paired E8 reductions, Holm < .001','checks':['lag 8/9/32/33','censoring and undefined','six floor boundaries and unknown/conflicts','group decisions and best tie','null zero/zero and positive kill','verdict branches','exact sign, Holm, binomial and bootstrap index','serialized route, rehashed semantic corruptions and empty reconstruction']})

if __name__=='__main__' and sys.argv[1]=='prepare': preparation()

def authenticate():
    entries={x['path']:x for x in json.loads((SOURCE/'GENERATED_MANIFEST.json').read_text())['files']}
    found=[]
    for name in ('pilot_jobs.json','main_jobs.json','pilot/packets.jsonl','main/packets.jsonl','pilot/scores.jsonl','main/scores.jsonl'):
        rel=PREFIX+name; entry=entries[rel]; path=SOURCE/rel
        assert path.stat().st_size==entry['bytes'] and sha(path)==entry['sha256'],rel
        found.append(entry)
    dump(ROOT/'INPUT_AUTHENTICATION.json',{'files':found,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})

def project(stage,pilot=False):
    base=SOURCE/PREFIX; jobs=json.loads((base/(stage+'_jobs.json')).read_text()); assert len(jobs)==(40 if stage=='pilot' else 128)
    jobmap={(j['id'],j['trial']):j for j in jobs}; assert len(jobmap)==len(jobs)
    # Only language is observed here to identify the first scheduled group in each language.
    if pilot:
        langs={}
        for line in (base/stage/'packets.jsonl').open():
            obj=json.loads(line); langs[obj['trial']]=obj['language']
        first={}
        for job in jobs:
            lang=langs[job['trial']];first.setdefault(lang,job['trial'])
        assert set(first)=={'en','fi'}; selected=set(first.values())
    else:selected={j['trial'] for j in jobs}
    packets=[]; seen=set()
    for line in (base/stage/'packets.jsonl').open():
        x=json.loads(line)
        if x['trial'] not in selected:continue
        name=x['id']; null=name.endswith('_NULL'); parent=name[:-5] if null else name
        j=jobmap[(parent,x['trial'])]; assert x['stage']==stage and x['control']==null
        assert all(x[k]==j[k] for k in ('key_level','source_path','dose'))
        ident=(name,x['trial']);assert ident not in seen;seen.add(ident)
        packets.append({k:x[k] for k in ('id','trial','stage','control','language','book','S','H')})
    assert len(packets)==sum(2 for j in jobs if j['trial'] in selected)
    # Score file is accessed only for the six shared graph fields and identity at this stage.
    graph={}
    for line in (base/stage/'scores.jsonl').open():
        x=json.loads(line); ident=(x['id'],x['trial'])
        if ident not in seen:continue
        assert ident not in graph
        graph[ident]={k:x[k] for k in list(FLOORS)+['closure_status','triangle_failures']}
    assert set(graph)==seen
    label=stage+('_included' if pilot else '_full')
    dump(GEN/(label+'_projection.json'),packets)
    dump(GEN/(label+'_shared_graph.json'),[dict(id=p['id'],trial=p['trial'],**graph[(p['id'],p['trial'])]) for p in packets])
    return label

def run_measure(label):
    packets=json.loads((GEN/(label+'_projection.json')).read_text());graph=json.loads((GEN/(label+'_shared_graph.json')).read_text());assert len(packets)==len(graph)
    rows=[]
    for p,g in zip(packets,graph):
        assert (p['id'],p['trial'])==(g['id'],g['trial']);rows.append(measure(p,g))
    return rows

def compare_scores(label,rows):
    stage=label.split('_')[0]; scores={}
    for line in (SOURCE/PREFIX/stage/'scores.jsonl').open():
        x=json.loads(line); key=(x['id'],x['trial'])
        if key in {(r['id'],r['trial']) for r in rows}: scores[key]=x
    differences=[]
    for r in rows:
        x=scores[(r['id'],r['trial'])]
        for a,b in [('lag_counts','lag_counts'),('S2','S2'),('E8','E8'),('hits','hits'),('joint','joint')]:
            if not compare(r[a],x[b]): differences.append([r['id'],r['trial'],a])
        for a in ('events','risk'):
            if not compare(r[a],x['first_returns'][a]):differences.append([r['id'],r['trial'],a])
        for a in ('id','trial','stage','language'):
            if not compare(r[a],x[a]):differences.append([r['id'],r['trial'],a])
    return differences

def execute_pilot():
    t=time.monotonic(); result={}
    for stage in ('pilot','main'):
        label=project(stage,True); rows=run_measure(label);dump(GEN/(label+'_sealed_rows.json'),rows)
        result[stage]={'rows':len(rows),'trials':sorted({r['trial'] for r in rows}),'sha256':sha(GEN/(label+'_sealed_rows.json'))}
        diffs=compare_scores(label,rows);result[stage]['differences']=diffs;assert not diffs,diffs[:5]
    elapsed=time.monotonic()-t; forecast=2*(elapsed*336/sum(v['rows'] for v in result.values())+60)
    assert forecast<10800-900
    dump(ROOT/'INCLUDED_PILOT.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'result':result,'elapsed_seconds':elapsed,'doubled_forecast_seconds_including_inference_and_rebuild_allowance':forecast,'reserve_seconds':900})

def execute_full():
    allrows=[]
    for stage in ('pilot','main'):
        label=project(stage);rows=run_measure(label);dump(GEN/(label+'_sealed_rows.json'),rows);allrows+=rows
    assert len(allrows)==336 and sum(not r['id'].endswith('_NULL') for r in allrows)==168
    pilot=[r for r in allrows if r['stage']=='pilot']; main=[r for r in allrows if r['stage']=='main']
    pa=aggregate(pilot); ma=aggregate(main)
    control=.3344155844155844<=pa['NAT']['E8']<=.5120736237757514 and all(45<=pa[a]['S2']<=95 for a in ARMS[1:])
    v=verdict(ma,control); result={'pilot':pa,'main':ma,'pilot_control':control,'inference':inference(main),'decision':v,'prose':report(ma,v)}
    dump(GEN/'sealed_result.json',result)
    dump(ROOT/'CENSUS_SEAL.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'pilot_rows_sha256':sha(GEN/'pilot_full_sealed_rows.json'),'main_rows_sha256':sha(GEN/'main_full_sealed_rows.json'),'result_sha256':sha(GEN/'sealed_result.json'),'rows':len(allrows),'bootstrap':'independent seed 503000001, 4000 draws per arm, stratified whole groups; linear quantiles'})
    diffs=[]
    for stage in ('pilot','main'):
        rr=[r for r in allrows if r['stage']==stage]; diffs+=compare_scores(stage+'_full',rr)
    dump(ROOT/'SCORE_COMPARISON.json',{'rows':len(allrows),'differences':diffs});assert not diffs,diffs[:10]
    rr=[]
    for stage in ('pilot','main'):rr+=run_measure(stage+'_full')
    pp=[r for r in rr if r['stage']=='pilot'];mm=[r for r in rr if r['stage']=='main']; p2=aggregate(pp);m2=aggregate(mm)
    c2=.3344155844155844<=p2['NAT']['E8']<=.5120736237757514 and all(45<=p2[a]['S2']<=95 for a in ARMS[1:]);v2=verdict(m2,c2)
    rebuilt={'pilot':p2,'main':m2,'pilot_control':c2,'inference':inference(mm),'decision':v2,'prose':report(m2,v2)}
    dump(GEN/'rebuild_result.json',rebuilt);assert sha(GEN/'rebuild_result.json')==sha(GEN/'sealed_result.json')
    dump(ROOT/'REBUILD.json',{'sealed':sha(GEN/'sealed_result.json'),'rebuilt':sha(GEN/'rebuild_result.json'),'equal':True,'from':'owned ciphertext and shared graph projections'})
    (ROOT/'NUMERICAL_REPORT.md').write_text(result['prose'])

if __name__=='__main__':
    if sys.argv[1]=='pilot':authenticate();execute_pilot()
    if sys.argv[1]=='full':execute_full()
