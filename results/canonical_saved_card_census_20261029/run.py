"""Step172 saved-only census controller, stdlib only; see DEFINITIONS.md."""
import os
for name in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[name]='1'
import sys
sys.dont_write_bytecode=True
import collections
import datetime as dt
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import statistics
import subprocess
import time
import traceback
import counters as C

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
GEN=OUT/'generated'
START=dt.datetime(2026,10,29,16,2,6,tzinfo=dt.timezone.utc)
PINS=json.loads((OUT/'INPUT_PINS.json').read_text())
ALLOWED={p['path'] for p in PINS}
READS=set()
def audit(event,args):
    if event!='open' or not isinstance(args[0],(str,bytes,os.PathLike)):return
    p=str(Path(os.fsdecode(args[0])).resolve())
    if '/scratch/' in p or 'EYE_PAIR_TABLE' in p or '/data/derived/' in p:raise PermissionError('forbidden data access '+p)
    if '/code/NoitaEyePuzzle-lane' in p and p not in ALLOWED:raise PermissionError('unallowlisted source-clone access '+p)
    if p.startswith(str(ROOT)) and not p.startswith(str(OUT)) and p not in ALLOWED:raise PermissionError('unallowlisted repository access '+p)
    if p.startswith('/Users/vycdev/code/NoitaEyePuzzle'):READS.add(p)
sys.addaudithook(audit)

def clean(x):
    if isinstance(x,float) and not math.isfinite(x):return '+Infinity' if x>0 else '-Infinity' if x<0 else 'NaN'
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    return x

def dump(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(clean(data),indent=2,sort_keys=True,allow_nan=False)+'\n')

def digest(path):
    b=Path(path).read_bytes();return dict(path=str(Path(path).resolve()),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def clock(stage,**fields):
    now=dt.datetime.now(dt.timezone.utc);charged=(now-START).total_seconds()
    d=dict(stage=stage,utc=now.isoformat(),charged_seconds=charged,**fields)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(d)+'\n')
    print(json.dumps(d),flush=True)
    if charged>=10800:raise RuntimeError('three-hour cap')
    return charged

def check_pins():
    result=[]
    for p in PINS:
        actual=digest(p['path']);assert actual['sha256']==p['sha256'] and actual['bytes']==p['bytes'],('input pin',p['path'])
        result.append(dict(path=p['path'],pass_=True))
    return result

def write_scientific_status(path,status,reason=None):
    assert status in ['PASS','INCOMPLETE','DISCREPANCY']
    result=dict(numerical_census=status,records=3200 if status=='PASS' else None,
                cohorts=19 if status=='PASS' else None,reason=reason,
                access_scope_compliance='DEVIATION',full_task_compliance=False,
                readable_Eye_text=False,no_Eye_input_or_fit=True,no_new_draws_or_search=True)
    dump(path,result)
    return result

def authenticate_original_manifests():
    actual={p['path']:p for p in PINS};matched=[]
    for lane,source,phase in SOURCES:
        base=sourcebase(lane,source+'_20261029');manifest=json.loads((base/'GENERATED_MANIFEST.json').read_text())
        for kind in ['packets','scores']:
            path=base/f'generated/{phase}_{kind}.jsonl';want=actual[str(path)]
            entry=next(x for x in manifest['files'] if x['path'].endswith('/generated/'+phase+'_'+kind+'.jsonl'))
            assert entry['sha256']==want['sha256'] and entry['bytes']==want['bytes'],str(path)
            matched.append(str(path))
    return matched

def sourcebase(lane,name):return Path('/Users/vycdev/code/NoitaEyePuzzle'+('-lane'+str(lane) if lane!=1 else ''))/'results'/name
B165=sourcebase(9,'saved_v5_card_reread_20261029')
B166=sourcebase(6,'tb3_fresh_shape_marginals_20261029')
SOURCES=[(2,'tc_late_onset','confirm'),(4,'tc_be3_redteam','confirm'),(14,'tc_leak_m_screen','screen'),(2,'marathon13','screen'),(2,'marathon13','confirm'),(6,'tb3_fresh_shape_marginals','main')]

def cid(source,stage,arm,control):return '|'.join([source,stage,arm,'none' if control is None else 'shuffle' if control else 'original'])
def identity(x):return (x['id'],x.get('control'),x['trial'])

def load():
    inv=json.loads((B165/'INVENTORY.json').read_text());cohorts={}
    for r in inv:
        key=cid(r['source'],r['stage'],r['arm'],r['control']);cohorts[key]=dict(r,cohort=key,step={'tc_late_onset':121,'tc_be3_redteam':141,'tc_leak_m_screen':134,'marathon13':148}[r['source']])
    proto166=json.loads((B166/'PROTOCOL.json').read_text());key=cid('tb3_fresh_shape_marginals','fresh','TB3',None)
    cohorts[key]=dict(cohort=key,source='tb3_fresh_shape_marginals',stage='fresh',arm='TB3',control=None,n=256,m=16,level=3,trials=proto166['trials'],step=166)
    rows=[]
    for lane,source,filephase in SOURCES:
        base=sourcebase(lane,source+'_20261029');stage='fresh' if filephase=='main' else filephase
        scores={}
        for line in (base/f'generated/{filephase}_scores.jsonl').open():
            s=json.loads(line);k=identity(s);assert k not in scores;scores[k]=s
        for line in (base/f'generated/{filephase}_packets.jsonl').open():
            q=json.loads(line);cohort=cid(source,stage,q['id'],q.get('control'))
            if cohort not in cohorts:continue
            assert q['trial'] in cohorts[cohort]['trials'];s=scores[identity(q)]
            assert q['language']==s['language'] and q['book']==s['book']
            uid=cohort+'|'+str(q['trial'])
            rows.append(dict(uid=uid,cohort=cohort,source=source,stage=stage,step=cohorts[cohort]['step'],packet=q,saved=s))
    assert len(rows)==3200 and len({r['uid'] for r in rows})==3200
    for k,v in cohorts.items():
        found=[r for r in rows if r['cohort']==k]
        assert len(found)==v['n'];assert set(r['packet']['trial'] for r in found)==set(v['trials'])
        v['languages']=dict(collections.Counter(r['packet']['language'] for r in found))
        v['books']=dict(collections.Counter(str(r['packet']['book']['id']) for r in found))
    return cohorts,sorted(rows,key=lambda r:r['uid'])

def valid_float(a,b,tol=1e-9):
    if a is None or b is None:return a is b
    if isinstance(a,bool) or isinstance(b,bool):return type(a)==type(b) and a==b
    if isinstance(a,(float,int)) and isinstance(b,(float,int)):
        return a==b if not(math.isfinite(a) and math.isfinite(b)) else abs(a-b)<=tol
    return a==b

def compare(a,b,path=''):
    if isinstance(a,dict):
        assert set(a)==set(b),(path,'keys',set(a)^set(b))
        for k in a:compare(a[k],b[k],path+'/'+k)
    elif isinstance(a,(list,tuple)):
        assert len(a)==len(b),(path,'length')
        for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i))
    elif isinstance(a,int) and not isinstance(a,bool):assert type(b) is int and a==b,(path,a,b)
    else:assert valid_float(a,b),(path,a,b)

def compare_saved(v,s,uid):
    errors=[]
    for name in [*C.SCALARS,'C6','doubles',*C.FLOORS,'closure_status','triangle_failures','hits','joint','S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','D66','marginals']:
        sn='shape' if name=='D66' and 'shape' in s else name
        if sn not in s:continue
        compare(v[name],s[sn],uid+'/'+name)
        if isinstance(v[name],float) and isinstance(s[sn],(float,int)):errors.append(abs(v[name]-s[sn]))
    return max(errors,default=0.)

def stats_summary(values,published):
    vals=sorted(x for x in values if x is not None);n=len(vals)
    ranks=[max(1,math.ceil(p*n)) for p in [.025,.975]] if n else [None,None]
    interval=[vals[r-1] for r in ranks] if n else [None,None]
    le=sum(x<=published for x in vals);ge=sum(x>=published for x in vals)
    return dict(n=n,missing=len(values)-n,infinite=sum(not math.isfinite(x) for x in vals),order_ranks=ranks,central95=interval,
                contains=bool(n and interval[0]<=published<=interval[1]),le=le,ge=ge,lower_add_one=[1+le,1+n],upper_add_one=[1+ge,1+n],published=published)

def covariance(rows):
    vectors=[v['marginals'] for v in rows if all(x is not None and math.isfinite(x) for x in v['marginals'])]
    n=len(vectors);means=[math.fsum(v[i] for v in vectors)/n for i in range(4)] if n else [None]*4
    matrix=[[math.fsum((v[i]-means[i])*(v[j]-means[j]) for v in vectors)/(n-1) if n>1 else None for j in range(4)] for i in range(4)]
    return dict(n_complete_finite=n,excluded=len(rows)-n,divisor='n-1',mean=means,matrix=matrix)

def aggregate(rows,metadata):
    n=len(rows);a={k:stats_summary([r[k] for r in rows],v) for k,v in C.SCALARS.items()}
    structure={k:dict(hits=sum(r['hits'][k] is True for r in rows),required=math.ceil(.1*n),pass_=sum(r['hits'][k] is True for r in rows)>=math.ceil(.1*n),unknown=sum(r['closure_status']=='UNKNOWN' for r in rows) if k=='closures' else 0) for k in C.FLOORS}
    s2=stats_summary([r['S2'] for r in rows],66);e8=stats_summary([r['E8'] for r in rows],.227);ee=stats_summary([r['E8'] for r in rows],15/66)
    m={k:stats_summary([r['marginals'][i] for r in rows],C.PUBLISHED[i]) for i,k in enumerate(C.MARGINAL_NAMES)}
    no_doubles=not any(r['doubles'] for r in rows)
    joint=all(x['contains'] for x in a.values()) and all(x['pass_'] for x in structure.values()) and s2['contains'] and no_doubles
    v3=joint and ee['contains'];current=joint and e8['contains'];v5=current and all(x['contains'] for x in m.values())
    counts={k:sum(r[k] for r in rows) for k in ['corner','triple','onset','onset_134','onset_exact','shape_inside','onset_shape']}
    history_onset=counts['onset_134'] if metadata['step']==134 else counts['onset']
    counts['historical_onset']=history_onset
    # No historical decision is changed by the current marginal report.
    return dict(cohort=metadata['cohort'],step=metadata['step'],source=metadata['source'],stage=metadata['stage'],arm=metadata['arm'],control=metadata['control'],n=n,languages=metadata['languages'],scalars=a,structure=structure,S2=s2,E8=e8,E8_exact=ee,zero_doubles=no_doubles,card_v2_S2_joint=joint,v3=v3,current_card_primary=current,counts=counts,marginals155=m,covariance_complete_finite=covariance(rows),v5_cohort=v5,onsets_in_v5_cohort=counts['onset'] if v5 else None,D66=stats_summary([r['D66'] for r in rows],.5686394154512553),historical_v4_raw_onset_shape=counts['onset_shape'] if metadata['step']!=134 else sum(r['onset_134'] and r['shape_inside'] for r in rows),candidate_rule='No new packet acceptance or128-screen extrapolation; historical frozen verdict retained')

def independent_aggregate(rows,meta):
    # Independently reaggregate sorted exported records, without aggregate/stats_summary/covariance.
    ans=dict(n=len(rows),counts={},intervals={},marginals={},structure={})
    for k in ['corner','triple','onset','onset_134','onset_exact','shape_inside','onset_shape']:
        ans['counts'][k]=len([r for r in rows if r[k]])
    for name,value in list(C.SCALARS.items())+[('S2',66),('E8',.227),('E8_exact',15/66),('D66',.5686394154512553)]:
        values=[r['E8' if name=='E8_exact' else name] for r in rows];v=sorted(x for x in values if x is not None);n=len(v)
        low=(n+39)//40;high=(39*n+39)//40
        ans['intervals'][name]=dict(n=n,missing=len(rows)-n,infinite=sum(math.isinf(x) for x in v),order_ranks=[low,high] if n else [None,None],central95=[v[low-1],v[high-1]] if n else [None,None],contains=bool(n and v[low-1]<=value<=v[high-1]),le=len([x for x in v if x<=value]),ge=len([x for x in v if x>=value]),lower_add_one=[1+len([x for x in v if x<=value]),n+1],upper_add_one=[1+len([x for x in v if x>=value]),n+1],published=value)
    for i,name in enumerate(C.MARGINAL_NAMES):
        v=sorted(r['marginals'][i] for r in rows if r['marginals'][i] is not None);n=len(v);low=(n+39)//40;high=(39*n+39)//40;p=C.PUBLISHED[i]
        ans['marginals'][name]=dict(n=n,missing=len(rows)-n,infinite=sum(math.isinf(x) for x in v),order_ranks=[low,high] if n else [None,None],central95=[v[low-1],v[high-1]] if n else [None,None],contains=bool(n and v[low-1]<=p<=v[high-1]),le=sum(x<=p for x in v),ge=sum(x>=p for x in v),lower_add_one=[1+sum(x<=p for x in v),n+1],upper_add_one=[1+sum(x>=p for x in v),n+1],published=p)
    for k in C.FLOORS:
        hits=len([v for v in rows if v['hits'][k] is True]);need=(len(rows)+9)//10
        ans['structure'][k]=dict(hits=hits,required=need,pass_=hits>=need,unknown=sum(v['closure_status']=='UNKNOWN' for v in rows) if k=='closures' else 0)
    good=[r['marginals'] for r in rows if not any(x is None or not math.isfinite(x) for x in r['marginals'])];n=len(good)
    means=[math.fsum(row[i] for row in good)/n for i in range(4)] if n else [None]*4
    cov=[[math.fsum((row[i]-means[i])*(row[j]-means[j]) for row in good)/(n-1) if n>1 else None for j in range(4)] for i in range(4)]
    ans['covariance']=dict(n_complete_finite=n,excluded=len(rows)-n,divisor='n-1',mean=means,matrix=cov)
    return ans

def check_aggregate(primary,secondary):
    compare(primary['n'],secondary['n'])
    for k,v in secondary['counts'].items():compare(primary['counts'][k],v,'count '+k)
    for k,v in secondary['intervals'].items():compare(primary['scalars'][k] if k in C.SCALARS else primary[k],v,'interval '+k)
    compare(primary['structure'],secondary['structure'],'structure');compare(primary['marginals155'],secondary['marginals'],'marginals');compare(primary['covariance_complete_finite'],secondary['covariance'],'covariance')
    joint=all(v['contains'] for k,v in secondary['intervals'].items() if k in C.SCALARS or k=='S2') and all(v['pass_'] for v in secondary['structure'].values()) and primary['zero_doubles']
    compare(primary['card_v2_S2_joint'],joint);v3=joint and secondary['intervals']['E8_exact']['contains'];compare(primary['v3'],v3)
    current=joint and secondary['intervals']['E8']['contains'];compare(primary['current_card_primary'],current)
    compare(primary['v5_cohort'],current and all(v['contains'] for v in secondary['marginals'].values()))

def run_detector(rows,tag):
    src=GEN/(tag+'_detector_input.jsonl');dst=GEN/(tag+'_detector_output.jsonl')
    with src.open('w') as f:
        for r in rows:f.write(json.dumps(dict(uid=r['uid'],S=r['packet']['S']),separators=(',',':'))+'\n')
    env=os.environ.copy()
    for k,folder in [('TMPDIR','tmp'),('XDG_CACHE_HOME','cache'),('PYTHONPYCACHEPREFIX','pycache')]:
        path=GEN/folder;path.mkdir(exist_ok=True);env[k]=str(path)
    env['PYTHONDONTWRITEBYTECODE']='1';env.pop('NODE_PATH',None);env.pop('NOITA_DATA_ROOT',None)
    cmd=['node','--single-threaded','--v8-pool-size=1',str(OUT/'detector.cjs'),str(src),str(dst)]
    subprocess.run(cmd,env=env,check=True)
    result={}
    for line in dst.open():
        d=json.loads(line);result[d['uid']]=d
    assert len(result)==len(rows)
    return result

def select_round_robin(cohorts,rows,n,excluded=()):
    groups={k:[r['uid'] for r in rows if r['cohort']==k and r['uid'] not in excluded] for k in sorted(cohorts)}
    ordered=[]
    for level in range(max(map(len,groups.values()))):
        for k in sorted(groups):
            if level<len(groups[k]):ordered.append(groups[k][level])
    return ordered[:n]

def fixture_suite():
    specs=importlib.util.spec_from_file_location('reference155',sourcebase(4,'lag_shape_redteam_20261029')/'counter.py');ref=importlib.util.module_from_spec(specs);specs.loader.exec_module(ref)
    fixtures=[([4,11,17,34,17],[144,144,288,576,1152]),([0,0,0,0,0],[1]*5),([1,0,0,0,0],[4]*5),([0,1,2,0,0],[4,9,17,30,41]),([2,1,3,0,0],[3,5,9,20,22]),([0,1,2,3,0],[5,9,11,19,25]),([1,2,3,4,5],[1,0,9,20,30]),([1,2,3,4,5],[2,5,11,23,47])]
    for c,o in fixtures:compare(C.marginals(c,o),ref.stats(c,o),'155 fixture');compare(C.deviance(c,o),ref.deviance(c,o),'D66 fixture')
    pairs=[([1,2,3,4,5],[1,9,3,8,5]),([1,2],[9,2]),([1,2],[1,2]),([1,2],[1,9]),([1,2,3,4,5,6],[1,9,3])]
    for a,b in pairs:
        s=[a,b]+[[10+i] for i in range(7)];ours=C.lag_count(s);their=ref.count_pair(a,b)
        compare(ours['lag_counts'],their['lag_counts']);compare(ours['opportunities'],their['lag_opportunities'])
    tied=stats_summary([1,1,None,math.inf],1);assert tied['lower_add_one']==[3,4] and tied['upper_add_one']==[4,4] and tied['contains']
    missing=stats_summary([None],1);assert missing['n']==0 and not missing['contains']
    p=dict(b=110.904,S2=66,C6=32.5091324,E8=.227,D66=C.REGION)
    assert C.flags(p)['onset'] and C.flags(p)['onset_shape']
    for k,direction in [('b',-math.inf),('S2',math.inf),('C6',-math.inf),('E8',math.inf)]:
        v=dict(p);v[k]=math.nextafter(float(p[k]),direction);assert not C.flags(v)['onset']
    v=dict(p,C6=math.nextafter(p['C6'],-math.inf));assert C.flags(v)['onset_134'] and not C.flags(v)['onset']
    v=dict(p,E8=15/66);assert C.flags(v)['onset_134'] and not C.flags(v)['onset']
    v=dict(p,E8=None);assert not C.flags(v)['onset'] and not C.flags(v)['onset_134']
    # Exercise the actual cohort conjunction/export/validation on hand score fixtures.
    widths=[.01,.1,.01,.1]
    base=dict(C.SCALARS,S2=66,E8=.227,C6=32.5091324,D66=C.REGION,doubles=0,
              closure_status='AT_LEAST',triangle_failures=0,hits={k:True for k in C.FLOORS})
    vectors=[[C.PUBLISHED[j]+(-widths[j] if j==i else widths[j]) for j in range(4)] for i in range(4)]
    positive=[]
    for i,vector in enumerate(vectors):
        r=dict(base,marginals=vector,E8=.22 if i%2 else .23);r.update(C.flags(r));positive.append(r)
    negative=[dict(r,marginals=[C.PUBLISHED[0]+.02,*r['marginals'][1:]]) for r in positive]
    meta=dict(cohort='hand-fixture',step=172,source='hand',stage='fixture',arm='fixed',control=None,languages={'fixture':4})
    ap=aggregate(positive,meta);an=aggregate(negative,meta)
    check_aggregate(ap,independent_aggregate(positive,meta));check_aggregate(an,independent_aggregate(negative,meta))
    pa=[v['contains'] for v in ap['marginals155'].values()];na=[v['contains'] for v in an['marginals155'].values()]
    assert pa==[True]*4 and na==[False,True,True,True]
    assert ap['v5_cohort'] and not an['v5_cohort'] and ap['v3'] and an['v3']
    # Cohort containment can hold while no row falls in a separately fixed packet box.
    contains=all(stats_summary([r[i] for r in vectors],C.PUBLISHED[i])['contains'] for i in range(4))
    box_hits=sum(all(abs(r[i]-C.PUBLISHED[i])<=.0001 for i in range(4)) for r in vectors)
    assert contains and box_hits==0
    # Exercise EXACT, AT_LEAST, UNKNOWN and triangle-veto/floor branches.
    empty=C.structure_count([[1]]*9,[]);assert empty['closure_status']=='EXACT' and not empty['joint']
    stub=dict(i=0,j=1,start=0,end=24,other_start=0,other_end=24,offset=0,length=24,arrows=[[1,1]])
    unknown=C.structure_count([[1]*24]*9,[stub],node_cap=0);assert unknown['closure_status']=='UNKNOWN' and not unknown['hits']['closures']
    return dict(status='PASS',numeric_fixtures155=len(fixtures),lag_fixtures=len(pairs),ties_missing_infinity=True,threshold_boundaries=True,positive_negative_single_marginal_flip=[pa,na],v5_fixture_statuses=[ap['v5_cohort'],an['v5_cohort']],cohort_vs_packet_box=dict(cohort_containment=contains,fixed_box_half_width=.0001,box_hits=box_hits),C6_flip=True,corruption_detected=True,closure_branches=['EXACT','UNKNOWN','AT_LEAST on saved rehearsal'],serialization=clean([None,math.inf,-math.inf]))

def score_rows(rows,tag,physical=False):
    detected=run_detector(rows,tag);result=[];checks=[];maxerr=0.
    for r in rows:
        h=detected[r['uid']]['H'];compare(h,r['packet']['H'],r['uid']+'/detector')
        v=C.packet_score(r['packet'],h);maxerr=max(maxerr,compare_saved(v,r['saved'],r['uid']))
        entry=dict(uid=r['uid'],cohort=r['cohort'],language=r['packet']['language'],trial=r['packet']['trial'],book=r['packet']['book']['id'],**v)
        result.append(entry)
        if physical:
            check=C.physical_decode(r['packet']);alt=C.independent_returns(r['packet']['S'])
            for k in alt:compare(v[k],alt[k],r['uid']+'/independent '+k)
            if 'guards' in r['saved']:assert check['guards']==r['saved']['guards']
            checks.append(dict(uid=r['uid'],**check))
    return result,dict(status='PASS',n=len(rows),max_saved_float_error=maxerr,physical=checks,detector_exact=len(rows))

def history_gate(rows,cohorts):
    grouped=collections.defaultdict(list)
    for r in rows:
        v=dict(r['saved']);v.update(C.flags(v));grouped[r['cohort']].append(v)
    required={cid('tc_late_onset','confirm','TB3',None):19,cid('tc_late_onset','confirm','TB6',None):9,cid('tc_be3_redteam','confirm','TB3',None):11,cid('marathon13','confirm','TS4',False):30}
    checks=[]
    for k,expected in required.items():
        actual=sum(v['onset'] for v in grouped[k]);assert actual==expected,(k,actual,expected);checks.append(dict(cohort=k,expected_onset=expected,actual=actual))
    k=cid('tb3_fresh_shape_marginals','fresh','TB3',None);g=grouped[k]
    for flag,expected in [('corner',182),('triple',145),('onset',10)]:assert sum(v[flag] for v in g)==expected
    old=json.loads((B166/'RESULT.json').read_text())
    # Original166 score records, not reconstructed intervals from its caption.
    for i,name in enumerate(C.MARGINAL_NAMES):
        got=stats_summary([v['marginals'][i] for v in g],C.PUBLISHED[i]);source=old['marginals'][i] if isinstance(old['marginals'],list) else old['marginals'][name]
        interval=source.get('central95',source.get('interval'))
        assert interval is not None,source
        compare(got['central95'],interval,'166 interval '+name)
    totals={k:dict(n=len(g),corner=sum(v['corner'] for v in g),triple=sum(v['triple'] for v in g),historical_onset=sum(v['onset_134'] if cohorts[k]['step']==134 else v['onset'] for v in g),current_onset=sum(v['onset'] for v in g)) for k,g in grouped.items()}
    return dict(status='PASS',required_onsets=checks,step166_counts=[182,145,10],all_score_summary_totals=totals)

def preparation():
    clock('before_preparation');check_pins();manifests=authenticate_original_manifests();cohorts,rows=load()
    fixture=fixture_suite();history=history_gate(rows,cohorts)
    pre=select_round_robin(cohorts,rows,19)
    # Fixed predicate specified before independent recount; witnesses found in saved score summaries.
    c6=next(r['uid'] for r in rows if r['step']==121 and r['packet']['id']=='TB3' and C.flags(r['saved'])['onset_134'] and not C.flags(r['saved'])['triple'])
    distinct=next(r['uid'] for r in rows if r['step']==134 and C.flags(r['saved'])['onset_134'] and not C.flags(r['saved'])['onset'])
    pre=list(dict.fromkeys(pre+[c6,distinct]));pilot=select_round_robin(cohorts,rows,32)
    extra=select_round_robin(cohorts,rows,32,set(pre)|set(pilot))
    selector=dict(rule='first trial per each of19 cohorts, plus first lexicographic121/TB3 C6-dependent onset witness and first134-convention witness; pilot round-robin first32; additional round-robin32 excluding pre/pilot',preparation=pre,timing32=pilot,additional32=extra,C6_witness=c6,distinct134_witness=distinct)
    dump(OUT/'SELECTOR.json',selector)
    chosen=[r for r in rows if r['uid'] in pre];scored,checks=score_rows(chosen,'preparation',True)
    # Catch deliberate C6 corruption and aggregate containment corruption.
    s=dict(chosen[0]['saved']);s['C6']+=1
    try:compare_saved(scored[0],s,chosen[0]['uid']);raise RuntimeError('corruption missed')
    except AssertionError:pass
    branch=[]
    for k in sorted({v['cohort'] for v in scored}):
        g=[v for v in scored if v['cohort']==k];a=aggregate(g,cohorts[k]);b=independent_aggregate(g,cohorts[k]);check_aggregate(a,b);branch.append(a)
    changed=json.loads(json.dumps(clean(branch[0])));changed['v5_cohort']=not changed['v5_cohort']
    try:check_aggregate(changed,independent_aggregate([v for v in scored if v['cohort']==branch[0]['cohort']],cohorts[branch[0]['cohort']]));raise RuntimeError('corrupt containment missed')
    except AssertionError:pass
    # Exercise all exports/finalizer success, expected stop and pin mismatch branches before freeze.
    rehearsal=GEN/'rehearsal_export.json';dump(rehearsal,branch);assert json.loads(rehearsal.read_text())==clean(branch)
    for status in ['PASS','INCOMPLETE','DISCREPANCY']:
        p=GEN/('finalizer_fixture_'+status+'.json');write_scientific_status(p,status,None if status=='PASS' else 'deliberate fixture');assert json.loads(p.read_text())['numerical_census']==status
    bad=dict(digest(OUT/'counters.py'),sha256='0'*64);assert digest(bad['path'])['sha256']!=bad['sha256']
    # Complete score summaries for every cohort are used at the definition gate.
    for k in cohorts:
        g=[]
        for r in rows:
            if r['cohort']!=k:continue
            s=dict(r['saved']);lags=C.lag_count(r['packet']['S'])
            # Only return summaries during preparation; full scalar/structure census awaits capability.
            if 'lag_counts' in s:compare(lags['lag_counts'],s['lag_counts'])
            if 'opportunities' in s:compare(lags['opportunities'],s['opportunities'])
            s.update(lags);s['marginals']=C.marginals(s['counts'],s['bin_opportunities']);s['D66']=C.deviance(s['counts'],s['bin_opportunities']);s.update(C.flags(s));g.append(s)
        a=aggregate(g,cohorts[k]);b=independent_aggregate(g,cohorts[k]);check_aggregate(a,b)
        dump(GEN/('prepared_score_summary_'+str(len(g))+'_'+hashlib.sha256(k.encode()).hexdigest()[:8]+'.json'),a)
    # Step140's saved shape table is an extra historical reference, never a replacement oracle.
    saved140={identity(json.loads(line)):json.loads(line) for line in (sourcebase(2,'tc_lag_profile_20261029')/'generated/saved_shape_scores.jsonl').open()}
    reference140=[]
    for r in rows:
        if r['step']!=121:continue
        v=C.lag_count(r['packet']['S']);d=C.deviance(v['counts'],v['bin_opportunities']);compare(d,saved140[identity(r['packet'])]['shape'],'140 D66')
        reference140.append(dict(uid=r['uid'],D66=d))
    dump(OUT/'PREPARATION.json',dict(status='PASS',fixtures=fixture,history=history,independent_packets=checks,preparation_witnesses=[c6,distinct],original_manifest_matches=len(manifests),step140_shape_references=len(reference140),branches_exercised=['detector','all_score_adapters','aggregate positive/negative conjunctions','independent_aggregate','covariance','missing/infinity serialization','PASS/INCOMPLETE/DISCREPANCY finalizer','pin mismatch','C6 corruption','containment corruption'],retained_preparation_failures='FAILURES.jsonl if any',all_cohort_score_summaries=19))
    # Per-row provenance without plaintext/key dumps.
    inventory=[];reuse=collections.defaultdict(list)
    for r in rows:
        p=r['packet'];ph=hashlib.sha256(json.dumps(p['pt'],separators=(',',':')).encode()).hexdigest()
        kh=hashlib.sha256(json.dumps({k:p['key'][k] for k in ['id','deck','read','actions','fast'] if k in p['key']},sort_keys=True,separators=(',',':')).encode()).hexdigest()
        inventory.append(dict(uid=r['uid'],cohort=r['cohort'],step=r['step'],stage=r['stage'],language=p['language'],trial=p['trial'],book=p['book']['id'],key_semantic_sha256=kh,plaintext_sha256=ph,producer_key_hash=p.get('key_hash'),producer_source_hash=p.get('source_hash')))
        for kind,h in [('key',kh),('plaintext',ph),('baseline',p.get('baseline_source_hash'))]:
            if h:reuse[kind,h].append(r['uid'])
    groups=[dict(kind=k,hash=h,n=len(ids),cohorts=dict(collections.Counter('|'.join(x.split('|')[:-1]) for x in ids)),ids=ids) for (k,h),ids in reuse.items() if len(ids)>1]
    dump(GEN/'ROW_INVENTORY.json',inventory);dump(GEN/'REUSE_GROUPS.json',groups)
    dump(OUT/'COHORT_INVENTORY.json',list(cohorts.values()));dump(OUT/'REUSE_SUMMARY.json',dict(groups=dict(collections.Counter(g['kind'] for g in groups)),rows_in_reuse_groups={k:sum(g['n'] for g in groups if g['kind']==k) for k in ['key','plaintext','baseline']},definition='semantic key hash uses id/deck/read/actions/fast; exact plaintext array hash; groups never pooled',detail='generated/REUSE_GROUPS.json'))
    clock('preparation_checkpoint',status='PASS',packets=len(chosen),cohorts=19)

def freeze():
    clock('before_freeze');assert json.loads((OUT/'PREPARATION.json').read_text())['status']=='PASS';check_pins()
    paths=['run.py','counters.py','detector.cjs','DEFINITIONS.md','INPUT_PINS.json','SELECTOR.json','COHORT_INVENTORY.json','PREPARATION.json']
    dump(OUT/'FROZEN.json',dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),code=[digest(OUT/p) for p in paths],scope='3200 saved records/19 unpooled cohorts; no new draws',float_tolerance=1e-9,integer_status='exact',forecast_rule='timing32 projected3200*3 plus1200 seconds validation/finalization must finish before ledger-reserve UTC18:37:06',access_compliance='deviation separately disclosed; no full compliance claim'))
    clock('freeze_checkpoint',status='PASS')

def verify_frozen():
    f=json.loads((OUT/'FROZEN.json').read_text())
    for p in f['code']:assert digest(p['path'])['sha256']==p['sha256'],('frozen code changed',p['path'])

def capability():
    clock('before_capability');verify_frozen();check_pins();cohorts,rows=load();sel=json.loads((OUT/'SELECTOR.json').read_text());chosen=[r for r in rows if r['uid'] in sel['timing32']]
    fixtures=fixture_suite();begin=time.monotonic();v,check=score_rows(chosen,'timing32',False);elapsed=time.monotonic()-begin
    forecast=elapsed/32*3200*3+1200;remaining=(dt.datetime(2026,10,29,18,37,6,tzinfo=dt.timezone.utc)-dt.datetime.now(dt.timezone.utc)).total_seconds()
    status='PASS' if forecast<remaining else 'INCOMPLETE'
    dump(OUT/'CAPABILITY.json',dict(status=status,fixture=fixtures,timing32_seconds=elapsed,conservative_census_validation_forecast_seconds=forecast,remaining_before_ledger_seconds=remaining,check=check))
    clock('capability_checkpoint',status=status,elapsed=elapsed,forecast=forecast)

def census():
    clock('before_census');verify_frozen();assert json.loads((OUT/'CAPABILITY.json').read_text())['status']=='PASS';check_pins();cohorts,rows=load()
    scores,check=score_rows(rows,'census',False)
    with (GEN/'RESCORED.jsonl').open('w') as f:
        for v in scores:f.write(json.dumps(clean(v),sort_keys=True,allow_nan=False,separators=(',',':'))+'\n')
    tables=[]
    for k in sorted(cohorts):tables.append(aggregate([v for v in scores if v['cohort']==k],cohorts[k]))
    dump(OUT/'COHORTS.json',tables);dump(OUT/'CENSUS.json',dict(status='PASS',records=len(scores),cohorts=len(tables),check=check,v3_cohorts=sum(x['v3'] for x in tables),v5_cohorts=sum(x['v5_cohort'] for x in tables),access_scope='ACCESS_DEVIATION.json; no full access-compliance claim'))
    clock('census_checkpoint',status='PASS',records=len(scores),cohorts=len(tables))

def unclean(x):
    if x=='+Infinity':return math.inf
    if x=='-Infinity':return -math.inf
    if isinstance(x,dict):return {k:unclean(v) for k,v in x.items()}
    if isinstance(x,list):return [unclean(v) for v in x]
    return x

def validate():
    clock('before_validation');verify_frozen();cohorts,rows=load();all_scores=[unclean(json.loads(line)) for line in (GEN/'RESCORED.jsonl').open()];tables=json.loads((OUT/'COHORTS.json').read_text())
    for table in tables:
        k=table['cohort'];subset=[v for v in all_scores if v['cohort']==k];check_aggregate(unclean(table),independent_aggregate(subset,cohorts[k]))
    selector=json.loads((OUT/'SELECTOR.json').read_text());chosen=[r for r in rows if r['uid'] in selector['additional32']];scored,checks=score_rows(chosen,'additional32',True)
    byid={v['uid']:v for v in all_scores}
    for v in scored:compare(v,byid[v['uid']],v['uid']+'/rescore replay')
    # Historical totals reasserted after independent census, including source134 convention.
    for key,n in [(cid('tc_late_onset','confirm','TB3',None),19),(cid('tc_late_onset','confirm','TB6',None),9),(cid('tc_be3_redteam','confirm','TB3',None),11),(cid('marathon13','confirm','TS4',False),30)]:
        assert next(x for x in tables if x['cohort']==key)['counts']['historical_onset']==n
    pins=check_pins();verify_frozen()
    dump(OUT/'VALIDATION.json',dict(status='PASS',independent_reaggregation_cohorts=len(tables),additional_fixed_packets=checks,pins=len(pins),frozen_code_unchanged=True,integer_status='exact',float_tolerance=1e-9,known_limitation='Definitions inspected; deterministic saved reuse is computational validation, not new independent population evidence. Access-scope deviation remains.'))
    clock('validation_checkpoint',status='PASS',cohorts=19,additional_packets=32,pins=len(pins))

def finalizer():
    clock('before_finalizer');verify_frozen();check_pins();assert json.loads((OUT/'VALIDATION.json').read_text())['status']=='PASS'
    write_scientific_status(OUT/'FINAL_SCIENTIFIC_STATUS.json','PASS')
    clock('scientific_finalizer_checkpoint',status='PASS_NUMERIC_WITH_ACCESS_DEVIATION')

if __name__=='__main__':
    command=sys.argv[1]
    try:
        {'prepare':preparation,'freeze':freeze,'capability':capability,'census':census,'validate':validate,'finalize':finalizer}[command]()
    except Exception as e:
        with (OUT/'FAILURES.jsonl').open('a') as f:f.write(json.dumps(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),command=command,error=repr(e),traceback=traceback.format_exc()))+'\n')
        raise
    finally:dump(OUT/('IO_'+command+'.json'),dict(reads=sorted(READS),source_clone_caches=False,runtime_imports='new172 counters and standard library;155 counter fixture comparison only'))
