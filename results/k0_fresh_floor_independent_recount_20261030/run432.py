#!/usr/bin/env python3
import os
for x in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
import collections, copy, datetime, hashlib, itertools, json, math, pathlib, shutil, sys, time
import recount432 as R
O=pathlib.Path(__file__).resolve().parent; G=O/'generated'; SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/k0_six_floor_fresh_calibration_20261030')
P=SRC/'generated/shadow/results/marathon24_structured_key_late_returns_20261030'
ROOT=pathlib.Path(__file__).resolve().parents[2]; LIMIT=10800; START=datetime.datetime.fromisoformat('2026-10-30T02:34:39+00:00')
BOOKS={'en':{1342,1400,5186},'fi':{11940,13691,13920,36190,45046,7000}}

def clock(stage):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
    q={'stage':stage,'utc':now.isoformat(),'conservative_awake_seconds':elapsed,'remaining_seconds':LIMIT-elapsed}
    with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q,sort_keys=True)+'\n')
    print(json.dumps(q),flush=True)
    if elapsed>LIMIT-1200:raise RuntimeError('delivery reserve reached')
    return elapsed

def write(path,obj):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def trials(stage):return json.loads((SRC/(stage.upper()+'_FREEZE.json')).read_text())['trials']
def hit(v):
    return {k:(None if k=='closures' and v['closure_status']=='UNKNOWN' and v[k]<69 else v[k]>=threshold and (k!='triangle_agreements' or v['triangle_failures']==0)) for k,threshold in R.FLOORS.items()}
def joint(h):return False if False in h.values() else None if None in h.values() else True

def verify(rows,ids):
    assert len(rows)==len(ids) and [r['trial'] for r in rows]==ids and len(set(ids))==len(ids)
    for q in rows:
        assert q['id']=='K0' and q['language'] in BOOKS and q['book']['id'] in BOOKS[q['language']] and q['book']['language']==q['language']
        assert len(q['S'])==9 and all(isinstance(s,list) for s in q['S']) and isinstance(q['H'],list)

def export(stage,dest):
    p=P/stage/'packets.jsonl'; manifest=json.loads((SRC/'GENERATED_MANIFEST.json').read_text())['files'];ref=manifest['shadow/results/marathon24_structured_key_late_returns_20261030/'+stage+'/packets.jsonl']
    assert p.stat().st_size==ref['bytes'] and sha(p)==ref['sha256']
    rows=[]
    with p.open() as f:
        for line in f:
            q=json.loads(line); rows.append({k:q[k] for k in ('id','trial','language','book','S','H')})
    verify(rows,trials(stage));write(dest,rows);return rows

def measure(q):
    S,H=q['S'],q['H'];r=R.returns(S);a,b=R.direct_returns(S);assert (a,b)==(r['lag_counts'],r['opportunities'])
    v=R.structure(S,H,60);assert R.triangle_direct(S,H)==(v['triangle_agreements'],v['triangle_failures']);assert R.direct_noncommuting(H)==v['noncommuting']
    v.update(r);v.update(R.supplemental(S,H,r));v['hits']=hit(v);v['joint']=joint(v['hits'])
    for k in ('id','trial','language','book'):v[k]=q[k]
    return v

def distribution(ps):
    a=[1.]
    for p in ps:
        b=[0.]*(len(a)+1)
        for i,x in enumerate(a):b[i]+=x*(1-p);b[i+1]+=x*p
        a=b
    return a

def summary(rows):
    groups={'overall':rows,'en':[x for x in rows if x['language']=='en'],'fi':[x for x in rows if x['language']=='fi']}
    for q in rows:groups.setdefault('book:'+str(q['book']['id']),[]).append(q)
    out={}
    for group,rs in groups.items():
        if not rs:continue
        out[group]={}
        for k in ['joint']+list(R.FLOORS):
            vals=[x['joint'] if k=='joint' else x['hits'][k] for x in rs];lo=vals.count(True);hi=lo+vals.count(None);n=len(vals)
            out[group][k]={'n':n,'pass_min':lo,'pass_max':hi,'cp95_envelope':[R.cp(lo,n)[0],R.cp(hi,n)[1]]}
    books=sorted(k for k in out if k.startswith('book:')); weighted=[0.,0.]
    for k in books:
        v=out[k]['joint'];n=v['n'];ci=[R.cp(v['pass_min'],n,.05/len(books))[0],R.cp(v['pass_max'],n,.05/len(books))[1]];v['simultaneous95']=ci
        for i in (0,1):weighted[i]+=n*ci[i]/len(rows)
    bounds=[];point=[]
    for lang in ['en','fi']:
        v=out[lang]['joint'];n=v['n'];ci=[R.cp(v['pass_min'],n,.025)[0],R.cp(v['pass_max'],n,.025)[1]];v['simultaneous95']=ci;bounds.append(ci);point.append([v['pass_min']/n,v['pass_max']/n])
    def probs(p,q):
        d=distribution([p]*4+[q]*4);return [d[0],sum(d[:2]),sum(d[2:])]
    lower=probs(bounds[0][0],bounds[1][0]);upper=probs(bounds[0][1],bounds[1][1]);pl=probs(point[0][0],point[1][0]);pu=probs(point[0][1],point[1][1])
    out['planning']={'point_extremes':[[pu[0],pl[0]],[pu[1],pl[1]],[pl[2],pu[2]]],'simultaneous_ranges':[[upper[0],lower[0]],[upper[1],lower[1]],[lower[2],upper[2]]],'language_bounds':bounds}
    out['book_fixed_mixture_simultaneous95']=weighted
    patterns=collections.Counter(''.join('?' if v is None else '1' if v else '0' for v in (x['hits'][k] for k in R.FLOORS)) for x in rows)
    out['patterns']=dict(sorted(patterns.items()));out['triangle_failure_vs_other']={str((x['hits']['triangle_agreements'],sum(x['hits'][k] is False for k in R.FLOORS if k!='triangle_agreements'))):sum(1 for y in rows if (y['hits']['triangle_agreements'],sum(y['hits'][k] is False for k in R.FLOORS if k!='triangle_agreements'))==(x['hits']['triangle_agreements'],sum(x['hits'][k] is False for k in R.FLOORS if k!='triangle_agreements'))) for x in rows}
    return out

def compare(a,b,path=''):
    if type(a)!=type(b) and not (isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool)):return [(path,a,b)]
    if isinstance(a,dict):return sum((compare(a[k],b[k],path+'.'+k) for k in a.keys()&b.keys()),[])+[(path+'.'+k,a.get(k),b.get(k)) for k in a.keys()^b.keys()]
    if isinstance(a,list):return [(path+'.length',len(a),len(b))] if len(a)!=len(b) else sum((compare(x,y,path+f'[{i}]') for i,(x,y) in enumerate(zip(a,b))),[])
    if isinstance(a,float) or isinstance(b,float):return [] if math.isclose(a,b,abs_tol=1e-9,rel_tol=0) else [(path,a,b)]
    return [] if a==b else [(path,a,b)]

def serialized(records,ids,dir):
    # The same identity validator, reducer, comparison, summary and serialization used on packets.
    verify(records,ids);write(dir/'export.json',records)
    loaded=json.loads((dir/'export.json').read_text());verify(loaded,ids)
    rows=[measure(q) for q in loaded];write(dir/'rows.json',rows);write(dir/'summary.json',summary(rows))
    return rows

def graph_control():
    edges=list(itertools.combinations(range(4),2)); total=0
    for mask in range(1<<len(edges)):
        S=[[0,1] for _ in range(4)];H=[];E=set()
        for i,(a,b) in enumerate(edges):
            if mask>>i&1:
                E.add((a,b));H.append(dict(i=a,j=b,start=0,end=2,other_start=0,other_end=2,offset=0,length=2,arrows=[[0,0],[1,1]]))
        v=R.structure(S,H);assert R.triangle_direct(S,H)==(v['triangle_agreements'],v['triangle_failures'])
        cycles=set()
        for n in (3,4):
            for seq in itertools.permutations(range(4),n):
                if seq[0]!=min(seq) or seq[1]>seq[-1]:continue
                if all(tuple(sorted((seq[i],seq[(i+1)%n]))) in E for i in range(n)):cycles.add(seq)
        assert v['closures']==len(cycles), (mask,v['closures'],len(cycles))
        assert v['noncommuting']==R.direct_noncommuting(H)==0
        assert v['triangle_agreements']==(2 if any(all(tuple(sorted(e)) in E for e in ((a,b),(a,c),(b,c))) for a,b,c in itertools.combinations(range(4),3)) else 0)
        total+=1
    # All labelled permutations of a three-label alphabet; direct truth table.
    for f,g in itertools.product(itertools.permutations(range(3)),repeat=2):
        H=[{'i':0,'j':1,'start':0,'other_start':0,'length':3,'arrows':list(enumerate(f))},{'i':0,'j':2,'start':0,'other_start':0,'length':3,'arrows':list(enumerate(g))}]
        assert R.direct_noncommuting(H)==sum(f[g[x]]!=g[f[x]] for x in range(3))
    return {'simple_labelled_graphs':total,'permutation_pairs':36}

def fixture(trial,lang,book):
    S=[[0,1]*15 for i in range(9)];H=[]
    for a,b in ((0,1),(0,2),(1,2)):
        H.append(dict(i=a,j=b,start=0,end=2,other_start=0,other_end=2,offset=0,length=2,arrows=[[0,0],[1,1]]))
    return dict(id='K0',trial=trial,language=lang,book={'id':book,'language':lang,'start':0},S=S,H=H)

def preflight():
    start=clock('preflight');d=G/'preflight432';shutil.rmtree(d,ignore_errors=True);d.mkdir(parents=True)
    base={**R.FLOORS,'triangle_failures':0,'closure_status':'EXACT'}
    for k,v in R.FLOORS.items():
        for delta in (-1,0,1):
            x=base.copy();x[k]=v+delta;assert hit(x)[k]==(delta>=0)
    x=base.copy();x['closure_status']='UNKNOWN';x['closures']=68;assert hit(x)['closures'] is None
    # Two separate abstract geometrically aligned triangles: one 25-label
    # identity closure and one conflict caused by a swap in its final map.
    identity={i:i for i in range(25)}; swapped=dict(identity);swapped[0],swapped[1]=1,0
    def abstract_triangle(f,g,h):
        good={x for x in identity if h[g[f[x]]]==x};bad={x for x in identity if h[g[f[x]]]!=x};return len(good),len(bad)
    qualifying=abstract_triangle(identity,identity,identity);conflicting=abstract_triangle(identity,identity,swapped)
    assert qualifying==(25,0) and conflicting==(23,2)
    x=base.copy();x['triangle_agreements']=qualifying[0];x['triangle_failures']=6*conflicting[1];assert hit(x)['triangle_agreements'] is False
    allpass=hit(base);allfail=hit({**base,**{k:0 for k in R.FLOORS}});assert joint(allpass) is True and joint(allfail) is False
    aa=list(range(50));bb=aa[:2]+list(range(100,148));bb[10]=aa[10];assert R.returns([aa,bb])['E8']==1;bb[10]=200;bb[11]=aa[11];assert R.returns([aa,bb])['E8']==0
    for n in (1,8,32,64):
        from scipy.stats import beta
        for k in range(n+1):
            ci=R.cp(k,n);ref=[0 if k==0 else beta.ppf(.025,k,n-k+1),1 if k==n else beta.ppf(.975,k+1,n-k)]
            assert max(abs(a-b) for a,b in zip(ci,ref))<1e-10
            for m in (2,9):
                ci=R.cp(k,n,.05/m);ref=[0 if k==0 else beta.ppf(.025/m,k,n-k+1),1 if k==n else beta.ppf(1-.025/m,k+1,n-k)];assert max(abs(a-b) for a,b in zip(ci,ref))<1e-10
    for p in ([.1,.2,.3,.4,.5,.6,.7,.8],[.01,.99,.23,.77,.15,.31,.44,.62],[0,1,0,1,.1,.2,.8,.9]):
        dist=[0.]*9
        for bits in itertools.product((0,1),repeat=8):
            v=math.prod(q if b else 1-q for q,b in zip(p,bits));dist[sum(bits)]+=v
        assert max(abs(x-y) for x,y in zip(dist,distribution(p)))<1e-14
    graph=graph_control()
    records=[fixture(i,'en' if i%2==0 else 'fi',1342 if i%2==0 else 11940) for i in range(64)];ids=list(range(64));rows=serialized(records,ids,d/'a');rows2=serialized(copy.deepcopy(records),ids,d/'empty')
    assert not compare(rows,rows2) and (d/'a/summary.json').read_bytes()==(d/'empty/summary.json').read_bytes()
    # Exercise producer comparison and freshly rehashed changes, not just hashes.
    for key,value in [('S2',999),('closure_status','UNKNOWN'),('hits',{**rows[0]['hits'],'passages':True})]:
        x=copy.deepcopy(rows);x[0][key]=value;write(d/'mutated.json',x);sha(d/'mutated.json');assert compare(rows,json.loads((d/'mutated.json').read_text()))
    x=copy.deepcopy(records);x[0]['H'][0]['arrows'][0][1]=1;write(d/'mutated.json',x);sha(d/'mutated.json')
    try:measure(x[0]);raise RuntimeError('changed map accepted')
    except AssertionError:pass
    for field in ('duplicate','missing','language','book'):
        x=copy.deepcopy(records)
        if field=='duplicate':x[1]=copy.deepcopy(x[0])
        elif field=='missing':x.pop()
        elif field=='language':x[0]['language']='fi'
        else:x[0]['book']['id']=11940
        write(d/'mutated.json',x);sha(d/'mutated.json')
        try:verify(x,ids);raise RuntimeError('identity tamper accepted '+field)
        except AssertionError:pass
    a=copy.deepcopy(rows);b=copy.deepcopy(rows)
    for i,x in enumerate(a):x['hits']=allpass.copy();x['joint']=True
    for i,x in enumerate(b):x['hits']=allpass.copy();x['joint']=i<50
    sa,sb=summary(a),summary(b);assert sa['overall']['joint']['pass_min']==64 and sb['overall']['joint']['pass_min']==50 and sa['planning']!=sb['planning']
    write(d/'a/carrier64.json',sa);write(d/'a/carrier50.json',sb);write(d/'empty/carrier64.json',summary(a));write(d/'empty/carrier50.json',summary(b));assert (d/'a/carrier64.json').read_bytes()==(d/'empty/carrier64.json').read_bytes()
    out={'status':'PASS','boundaries':18,'triangle_qualifying_plus_separate_conflict':'abstract flag carrier','unknown':True,'lag8_9':True,'serialized64_and_empty_rebuild':True,'rehash_mutations':['count','map','status','language','book','duplicate','missing'],'cp_all_k':[1,8,32,64],'simultaneous_families':[2,9],'heterogeneous_convolution_256_outcomes':3,'graphs':graph,'carrier_passes':[64,50]}
    write(O/'PREFLIGHT432.json',out);clock('preflight passed');return out

def prose(s):
    def fmt(k):
        v=s[k]['joint'];return f"{v['pass_min']}–{v['pass_max']}/{v['n']}"
    p=s['planning'];return 'Overall '+fmt('overall')+'; English '+fmt('en')+'; Finnish '+fmt('fi')+'. Fixed-mixture bounds '+str(s['book_fixed_mixture_simultaneous95'])+'. Planning '+str(p)+'.\n'

def execute(stage,directory):
    clock(stage+' export');start=time.monotonic();rows=export(stage,directory/'export.json');out=serialized(rows,trials(stage),directory/'measure');elapsed=time.monotonic()-start
    s=summary(out);write(directory/'summary.json',s);(directory/'prose.txt').write_text(prose(s));clock(stage+' measured')
    return elapsed

def freeze():
    c={'created':datetime.datetime.now(datetime.timezone.utc).isoformat(),'code':{x:sha(O/x) for x in ('recount432.py','run432.py')},'trials':{s:trials(s) for s in ('pilot','main')},'packet_sha256':{s:json.loads((SRC/(s.upper()+'_SEAL.json')).read_text())['packets_sha256'] for s in ('pilot','main')},'closure_awake_cap_seconds':60,'orientation':'edges i<j, forward offset other_start-start; reverse inverse map and negative offset; literal identities retained','closure':'simple vertices, length at most 8, nonempty aligned interval, zero offset; canonical root minimum vertex and first directed edge less than reverse final edge; stop at 69','triangle':'unordered vertex triples and edge choices; distinct labels within common aligned interval, agreeing support is max conflict-free triangle; every oriented triangle contributes conflicts; any conflict fails floor','H':'shared saved detector spans; maps verified against S','budget_seconds':10800,'reserve_seconds':1200,'gate':'preflight must pass, forecast twice remaining full measurement/inference/comparison/rebuild plus reserve; no observed frequency gate'}
    write(O/'FREEZE432.json',c)

def validate_frozen():
    f=json.loads((O/'FREEZE432.json').read_text());assert all(sha(O/k)==v for k,v in f['code'].items())

def pilot():
    validate_frozen();t=execute('pilot',G/'initial/pilot');left=LIMIT-clock('pilot forecast');estimate=t/8*64*2+30
    passed=estimate+1200<left;write(O/'FORECAST432.json',{'pilot_seconds':t,'twice_remaining_full_measurement_and_rebuild_plus_inference_comparison_seconds':estimate,'reserve_seconds':1200,'remaining_seconds':left,'advance':passed,'outcomes_used':False});assert passed

def main():
    validate_frozen();assert json.loads((O/'FORECAST432.json').read_text())['advance'];execute('main',G/'initial/main')
    seal={s:{k:sha(G/'initial'/s/k) for k in ('export.json','measure/rows.json','summary.json','prose.txt')} for s in ('pilot','main')};seal['before_producer_open']=True;write(O/'MEASUREMENT_SEAL432.json',seal);clock('both measurements sealed')

def producer_compare():
    validate_frozen();assert (O/'MEASUREMENT_SEAL432.json').exists();clock('producer comparison')
    all_diff=[];rowsout=[]
    for s in ('pilot','main'):
        own=json.loads((G/'initial'/s/'measure/rows.json').read_text());p=P/s/'scores.jsonl'
        ref=[json.loads(x) for x in p.read_text().splitlines()];assert len(ref)==len(own)
        for a,b in zip(own,ref):
            dif=[]
            for k in a.keys() & b.keys():dif+=compare(a[k],b[k],k)
            absent=sorted((a.keys()-b.keys())-{'id','trial','language','book'})
            rowsout.append({'stage':s,'trial':a['trial'],'differences':len(dif),'fields_compared':len(a.keys()&b.keys()),'own_fields_absent_in_producer':absent,'witnesses':dif[:5]})
            all_diff.extend([{'stage':s,'trial':a['trial'],'field':x,'own':y,'producer':z} for x,y,z in dif])
    write(O/'COMPARISON432.json',{'rows':rowsout,'differences':all_diff,'count':len(all_diff)})
    return all_diff

def rebuild():
    validate_frozen();clock('empty rebuild');d=G/'rebuild';shutil.rmtree(d,ignore_errors=True)
    for s in ('pilot','main'):
        execute(s,d/s)
        for f in ('export.json','measure/rows.json','summary.json','prose.txt'):
            assert (d/s/f).read_bytes()==(G/'initial'/s/f).read_bytes(),(s,f)
    write(O/'REBUILD432.json',{'status':'PASS','empty_owned_storage':True,'byte_equal':['exports','counts flags','inference and planning','numerical prose'],'stages':['pilot','main']});clock('rebuild complete')

def manifest():
    files={str(p.relative_to(G)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(G.rglob('*')) if p.is_file()};write(O/'GENERATED_MANIFEST432.json',{'files':files})

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='preflight':preflight()
    elif mode=='freeze':freeze()
    elif mode=='pilot':pilot()
    elif mode=='main':main()
    elif mode=='compare':producer_compare()
    elif mode=='rebuild':rebuild()
    elif mode=='manifest':manifest()
