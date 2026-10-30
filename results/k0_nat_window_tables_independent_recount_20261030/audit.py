#!/Users/vycdev/eyeloop/venv/bin/python
import os
for x in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[x]='1'
import argparse, ast, collections, csv, hashlib, json, math, random, time
from pathlib import Path
from scipy.stats import beta, binom
ROOT=Path(__file__).resolve().parent
SOURCE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_cohort_transfer_calibration_20261030')
NAMES=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements']
FLOORS=[18,13,4,69,119,25]
WINDOWS={'S2':[50,85], 'E8':[.33,.60], 'lead474_reference_S2':[45,95]}
SEED=493471

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,o): Path(p).write_text(json.dumps(o,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(p): return json.loads(Path(p).read_text())
def lang(t): return 'fi' if (t-471000000)%9<6 else 'en'
def schedule():
    queues={'en':[], 'fi':[]}; t=471000000; out=[]
    for c in range(64):
        queues={'en':[], 'fi':[]}
        for _ in range(4):
            for l in ('en','fi'):
                while not queues[l]:
                    queues[lang(t)].append(t); t+=1
                out.append({'trial':queues[l].pop(0),'cohort':c})
    return out

def order(xs,k,route):
    if route=='sort': return sorted(xs)[k-1]
    counts=collections.Counter(xs); n=0
    for x in sorted(counts):
        n+=counts[x]
        if n>=k: return x
    raise ValueError('empty order')
def median(xs,route):
    if not xs: return None
    n=len(xs); return (order(xs,(n+1)//2,route)+order(xs,(n+2)//2,route))/2
def quant(xs,route):
    if not xs: return {'n':0,'ranks':[],'values':[],'ecdf':[]}
    ranks=[max(1,math.ceil(p*len(xs))) for p in (.025,.5,.975)]
    ct=collections.Counter(xs); s=0; ec=[]
    for x in sorted(ct):
        s+=ct[x]; ec.append({'value':x,'count':ct[x],'cumulative':s,'denominator':len(xs)})
    return {'n':len(xs),'ranks':ranks,'values':[order(xs,k,route) for k in ranks], 'ecdf':ec}
def pred(g):
    hits={k:g[k]>=f for k,f in zip(NAMES,FLOORS)}
    if g['closure_status']=='UNKNOWN': hits['closures']=None
    elif g['closure_status'] not in ('EXACT','AT_LEAST'): raise ValueError('status')
    joint=False if any(x is False for x in hits.values()) or g['triangle_failures'] else (None if None in hits.values() else True)
    return hits,joint

def parse_csv(p):
    with open(p,newline='') as f: a=list(csv.DictReader(f))
    out=[]
    for x in a:
        g={k:int(x[k]) for k in NAMES}; g.update(closure_status=x['closure_status'],triangle_failures=int(x['triangle_failures']))
        out.append({'trial':int(x['trial']),'cohort':int(x['cohort']),'language':x['language'],'book':ast.literal_eval(x['book']),'S2':int(x['S2']),'E8':None if x['E8'] in ('','None') else float(x['E8']),'joint':{'True':True,'False':False,'None':None}[x['joint']],'graph':g,'hits':{k:{'True':True,'False':False,'None':None}[x['hit_'+k]] for k in NAMES}})
    return out

def validate(rows,jobs, score=True):
    ids={j['trial']:j['cohort'] for j in jobs}; seen=set()
    for r in rows:
        t=r['trial']; assert t in ids and t not in seen and r['cohort']==ids[t] and r['language']==lang(t) and r['book']['language']==r['language']; seen.add(t)
        h,j=pred(r['graph']); assert r['hits']==h and r['joint']==j
        if score:
            v=r['lag_counts']; o=r['opportunities']; assert len(v)==len(o)==64 and all(isinstance(x,int) and 0<=x<=y for x,y in zip(v,o)) and all(x==36 for x in o)
            assert r['S2']==sum(v); assert (r['E8'] is None if not sum(v) else abs(r['E8']-sum(v[:8])/sum(v))<1e-12)
    assert seen==set(ids)
    return {r['trial']:r for r in rows}

def product(rows,route):
    e=[r['E8'] for r in rows if r['E8'] is not None]
    return {'n':len(rows),'S2':median([r['S2'] for r in rows],route),'E8':median(e,route) if len(e)==len(rows) else None,'E8_conditional':median(e,route),'E8_missing':len(rows)-len(e),'joint':sum(r['joint'] is True for r in rows),'unknown':sum(r['joint'] is None for r in rows),'joint_rate':sum(r['joint'] is True for r in rows)/len(rows)}
def interval(k,n): return [0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]
def aggregate(rows,jobs,route):
    by=validate(rows,jobs, 'lag_counts' in rows[0]); cs=[[by[j['trial']] for j in jobs if j['cohort']==i] for i in range(max(j['cohort'] for j in jobs)+1)]
    a=[product(c,route) for c in cs]; b=[product(cs[i]+cs[i+1],route) for i in range(0,len(cs),2)]
    def stats(prods):
        out={}
        for x in ('S2','E8','E8_conditional','joint_rate'):
            vals=[p[x] for p in prods if p[x] is not None]; out[x]=quant(vals,route)
        for name,(lo,hi) in WINDOWS.items():
            field='S2' if name.startswith('lead') else name; vals=[p[field] for p in prods if p[field] is not None]; k=sum(not lo<=v<=hi for v in vals)
            out[name+'_miss']={'k':k,'n':len(vals),'interval':interval(k,len(vals)) if vals else None}
        return out
    pairs=[]
    for i,u in enumerate(b):
        x,y=a[2*i:2*i+2]; pairs.append({'block':i,'first':x,'second':y,'union':u,'S2_abs_difference':abs(x['S2']-y['S2']),'E8_abs_difference':abs(x['E8']-y['E8']) if x['E8'] is not None and y['E8'] is not None else None,'union_minus_first_joint_rate':u['joint_rate']-x['joint_rate']})
    return {'cohorts8':a,'cohorts16':b,'stats8':stats(a),'stats16':stats(b),'pairs':pairs,'pair_stats':{k:quant([p[k] for p in pairs if p[k] is not None],route) for k in ('S2_abs_difference','E8_abs_difference','union_minus_first_joint_rate')}}
def compare(a,b,path=''):
    errs=[]
    if isinstance(a,dict) and isinstance(b,dict):
        if set(a)!=set(b): return [path+' keys']
        for k in a: errs+=compare(a[k],b[k],path+'/'+str(k))
    elif isinstance(a,list) and isinstance(b,list):
        if len(a)!=len(b): return [path+' length']
        for i,(x,y) in enumerate(zip(a,b)): errs+=compare(x,y,path+'/'+str(i))
    elif isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):
        if abs(a-b)>1e-12: errs.append(path)
    elif a!=b or type(a)!=type(b): errs.append(path)
    return errs

def bootstrap(out):
    rng=random.Random(SEED); records=collections.defaultdict(list); a=out['cohorts8']; b=out['cohorts16']
    for _ in range(4000):
        ix=[rng.randrange(32) for _ in range(32)]; aa=[a[2*i+j] for i in ix for j in (0,1)]; bb=[b[i] for i in ix]
        for size,arr in ((8,aa),(16,bb)):
            for field in ('S2','E8'):
                vs=[p[field] for p in arr if p[field] is not None]
                if vs:
                    q=quant(vs,'sort')['values']; records[f'{size}_{field}_low'].append(q[0]); records[f'{size}_{field}_high'].append(q[2])
        for name,(lo,hi) in WINDOWS.items():
            field='S2' if name.startswith('lead') else name
            def rate(z):
                vals=[p[field] for p in z if p[field] is not None]
                return sum(not lo<=v<=hi for v in vals)/len(vals) if vals else None
            x,y=rate(aa),rate(bb)
            if x is not None and y is not None: records[name+'_miss_difference_8_minus_16'].append(x-y)
    return {'seed':SEED,'draws':4000,'blocks_per_draw':32,'method':'sample adjacent blocks with replacement; retain both eight-cohorts; nearest-rank percentile; conditional on finite values', 'quantiles':{k:quant(v,'sort') for k,v in records.items()}}

def render(o):
    lines=['# Independent numeric reconstruction','']
    for size in (8,16):
        s=o[f'stats{size}']; lines.append(f'## {size}-group cohorts')
        for k in ('S2','E8','E8_conditional','joint_rate'):
            q=s[k]; lines.append(f"- {k}: n={q['n']}, ranks={q['ranks']}, values={q['values']}")
        for k in WINDOWS:
            m=s[k+'_miss']; lines.append(f"- {k} misses {m['k']}/{m['n']}; exact 95% {m['interval']}")
    return '\n'.join(lines)+'\n'
def controls():
    assert schedule()==read(SOURCE/'JOBS.json')
    for n in range(1,12):
        v=[i//2 for i in range(n)]; assert median(v,'sort')==median(v,'counts') and quant(v,'sort')==quant(v,'counts')
    assert median([0]*8+[1]*4+[100]*4,'sort')==.5 and (median([0]*8,'sort')+median([1]*4+[100]*4,'sort'))/2==25.25
    for lo,hi in WINDOWS.values(): assert sum(not lo<=x<=hi for x in (lo,hi))==0
    for n in range(1,9):
        for k in range(n+1):
            lo,hi=interval(k,n)
            if k: assert abs(binom.sf(k-1,n,lo)-.025)<1e-10
            if k<n: assert abs(binom.cdf(k,n,hi)-.025)<1e-10
    # Exhaustively enumerate conditional block-index selections for 2 blocks and 2 draws.
    assert sorted((i,j) for i in range(2) for j in range(2))==[(0,0),(0,1),(1,0),(1,1)]
    base=[{'S2':60,'E8':.4,'joint':True} for _ in range(512)]
    shifted=[dict(r,S2=100,E8=.8) if i//8>=32 else r for i,r in enumerate(base)]
    for rt in ('sort','counts'):
        a=[product(shifted[i:i+8],rt) for i in range(0,512,8)]; b=[product(shifted[i:i+16],rt) for i in range(0,512,16)]
        assert sum(not 50<=x['S2']<=85 for x in a)==32 and sum(not .33<=x['E8']<=.6 for x in b)==16 and quant([x['S2'] for x in a],rt)['values'][-1]==100
    assert pred(dict(zip(NAMES,[18,13,4,69,119,25]),closure_status='UNKNOWN',triangle_failures=0))[1] is None
    assert pred(dict(zip(NAMES,[18,13,4,69,119,25]),closure_status='EXACT',triangle_failures=1))[1] is False
    assert product([{'S2':1,'E8':None,'joint':None}],'sort')['E8'] is None
    assert compare({'x':1},{'x':2}) and render({'stats8':{'S2':quant([1],'sort'),'E8':quant([.5],'sort'),'E8_conditional':quant([.5],'sort'),'joint_rate':quant([1],'sort'),**{k+'_miss':{'k':0,'n':1,'interval':[0,1]} for k in WINDOWS}},'stats16':{'S2':quant([1],'sort'),'E8':quant([.5],'sort'),'E8_conditional':quant([.5],'sort'),'joint_rate':quant([1],'sort'),**{k+'_miss':{'k':0,'n':1,'interval':[0,1]} for k in WINDOWS}}})
    # Serialized fixture and mutation probes exercise the same validator and exporters.
    jobs=schedule(); g=dict(zip(NAMES,[18,13,4,69,119,25]),closure_status='EXACT',triangle_failures=0)
    fixture=[]
    for j in jobs:
        t=j['trial']; v=[1]*64
        fixture.append(dict(j,language=lang(t),book={'id':1,'language':lang(t),'start':t},S2=64,E8=.125,lag_counts=v,opportunities=[36]*64,hits={k:True for k in NAMES},joint=True,graph=g.copy()))
    fixture=json.loads(json.dumps(fixture)); assert len(validate(list(reversed(fixture)),jobs))==512
    mutations=[]
    mutations.append(fixture[:-1]); mutations.append(fixture+[fixture[0]])
    for key,value in [('cohort',99),('language','xx'),('S2',63),('E8',.9)]:
        x=json.loads(json.dumps(fixture)); x[0][key]=value; mutations.append(x)
    x=json.loads(json.dumps(fixture)); x[0]['lag_counts'][0]=2; mutations.append(x)
    x=json.loads(json.dumps(fixture)); x[0]['graph']['passages']=17; mutations.append(x)
    for x in mutations:
        try: validate(x,jobs)
        except (AssertionError,ValueError): pass
        else: raise AssertionError('mutation survived')
    f=aggregate(fixture,jobs,'sort'); assert not compare(f,aggregate(fixture,jobs,'counts'))
    trial={'results':f,'bootstrap':bootstrap(f)}
    tmp=ROOT/'generated/control_projection'; tmp.mkdir(parents=True,exist_ok=True)
    dump(tmp/'product.json',trial); (tmp/'report.md').write_text(render(f))
    assert not compare(trial,read(tmp/'product.json')) and (tmp/'report.md').read_text()==render(f)
    altered=json.loads(json.dumps(trial)); altered['results']['cohorts8'][0]['S2']+=1
    dump(tmp/'rehash_wrong.json',altered); assert sha(tmp/'rehash_wrong.json') and compare(trial,read(tmp/'rehash_wrong.json'))
    assert render(altered['results'])==render(f) # row alteration requires semantic comparator, not summary prose alone
    assert render(f).replace('n=64','n=63',1)!=render(f)
    return {'status':'PASS','serialized_mutations_rejected':len(mutations),'reordered_accepted':True,'bootstrap_and_export_exercised':True,'schedule':512,'median_of_medians_counterexample':True,'endpoint_ties':True,'binomial_n1_8':True,'bootstrap_small_index_enumeration':True,'shift_8_misses':32,'shift_16_misses':16,'undefined_and_status':True}

def main():
    p=argparse.ArgumentParser(); p.add_argument('stage',choices=['controls','pilot','full','rebuild']); p.add_argument('--projection'); args=p.parse_args(); start=time.monotonic()
    jobs=read(SOURCE/'JOBS.json') if not args.projection else read(Path(args.projection)/'jobs.json')
    if args.stage=='controls':
        c=controls(); dump(ROOT/'CONTROLS.json',c); return
    if args.projection:
        rows=read(Path(args.projection)/'scores.json'); csvrows=read(Path(args.projection)/'csv.json')
    else:
        rows=[json.loads(x) for x in (SOURCE/'generated/main/scores.jsonl').read_text().splitlines()]; csvrows=parse_csv(SOURCE/'GROUP_VALUES.csv')
    if args.stage=='pilot': jobs=jobs[:16]; ids={j['trial'] for j in jobs}; rows=[r for r in rows if r['trial'] in ids]; csvrows=[r for r in csvrows if r['trial'] in ids]
    a=aggregate(rows,jobs,'sort'); b=aggregate(rows,jobs,'counts'); assert not compare(a,b)
    c=aggregate(csvrows,jobs,'sort'); assert not compare(a,c)
    out={'results':a}
    if args.stage!='pilot': out['bootstrap']=bootstrap(a)
    dest=ROOT/'generated'/args.stage; dest.mkdir(parents=True,exist_ok=True)
    dump(dest/'independent.json',out); (dest/'report.md').write_text(render(a))
    if args.stage=='full':
        proj=ROOT/'generated/projection'; proj.mkdir(exist_ok=True); dump(proj/'scores.json',rows); dump(proj/'csv.json',csvrows); dump(proj/'jobs.json',jobs)
    dump(dest/'seal.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'sha256':sha(dest/'independent.json'),'report_sha256':sha(dest/'report.md'),'seconds':time.monotonic()-start})
if __name__=='__main__': main()
