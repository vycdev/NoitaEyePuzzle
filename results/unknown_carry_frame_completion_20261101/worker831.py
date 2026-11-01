print('ENTRY831_WORKER',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os,sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
import json,copy,datetime,time
from math import factorial
import recipes831 as recipes
import transfer831 as tr
import pipeline831 as pipe

def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(path,obj):(D/path).write_bytes(tr.canonical(obj))
def checkpoint(stage,**kw):
    with (D/'CHECKPOINTS.jsonl').open('ab') as f:f.write(tr.canonical(dict(stage=stage,utc=utc(),**kw)))

def evaluate(queries,engine,oracle=None):
    local=tr.Local(engine);rows=[];framechecks=0
    for q in queries:
        r=tr.solve(q,local)
        if oracle is not None and q['id'] in oracle:
            count,w=oracle[q['id']];assert int(r['count'])==count,('ORACLE_COUNT',q['id'],r,count)
            if count:
                assert [r['witness']['initial'],[int(x) for x in r['witness']['ranks']],r['witness']['wire']]==w,('ORACLE_WITNESS',q['id'])
        framechecks+=pipe.verify(q,r);rows.append(dict(input=q,result=r))
    return rows,local,framechecks

def controls():
    queries=recipes.controls();aa,la,_=evaluate(queries,'A');bb,lb,_=evaluate(queries,'B');assert aa==bb
    assert aa[1]['result']['count']=='6' and aa[0]['result']['count']=='48'
    root=D/'generated/controls';root.mkdir(exist_ok=False)
    pipe.write(root/'baseline',aa);baseline=pipe.consume(root/'baseline',bb)
    receipts=[];allcalls=la.calls+lb.calls;global_queries=len(aa)+len(bb);reports=0
    def fault(name,rows,**kw):
        nonlocal reports
        target=root/name;pipe.write(target,rows,**kw)
        if name=='alter_report':
            obj=json.loads((target/'REPORT.json').read_bytes());obj['rows'][0]['count']='999'
            (target/'REPORT.json').write_bytes(tr.canonical(obj));pipe.seal(target)
        if name=='suppress_discrepancy':
            v=json.loads((target/'VERDICT.json').read_bytes());v['discrepancy']=False
            (target/'VERDICT.json').write_bytes(tr.canonical(v));pipe.seal(target)
        reports+=len(rows)
        try:pipe.consume(target,bb)
        except (AssertionError,ValueError,KeyError,TypeError) as e:receipts.append(dict(name=name,status='DETECTED',reason=str(e)))
        else:raise AssertionError('UNDETECTED:'+name)
    for name,bug in [('break_shared_carry','carry'),('sum_initial_twice','double_initial'),('multiply_marginals','marginals'),('include_unused_rankT','unused')]:
        local=tr.Local('A');rows=[]
        for q in queries:rows.append(dict(input=q,result=tr.solve(q,local,bug if (q['id']=='Ccorrelated' or bug=='unused') else None)))
        allcalls+=local.calls;global_queries+=len(rows);fault(name,rows)
    for name,field in [('drop_endpoint','final'),('drop_crop','crop')]:
        changed=copy.deepcopy(queries);changed[1 if field=='final' else 2][field]=None if field=='final' else []
        rows,local,_=evaluate(changed,'A');allcalls+=local.calls;global_queries+=len(rows);fault(name,rows)
    rows=copy.deepcopy(aa);rows.pop();fault('omit_zero',rows)
    rows=copy.deepcopy(aa);rows[0]['result']['count']='1';fault('omit_multiplicity',rows)
    rows=copy.deepcopy(aa);rows[0]['result']['count']='49';fault('alter_count',rows)
    fault('alter_report',copy.deepcopy(aa));fault('suppress_discrepancy',copy.deepcopy(aa),discrepancy=True)
    fault('cap_called_exact',copy.deepcopy(aa),capped=True)
    nochange=[]
    for name in ('translation','naming'):
        q=copy.deepcopy(queries[1]);q['id']=name
        if name=='translation':q['initial']=(q['initial']+1)%3;q['final']=(q['final']+1)%3
        else:q['names']=[2,0,1]
        a,l,_=evaluate([q],'A');b,k,_=evaluate([q],'B');allcalls+=l.calls+k.calls;global_queries+=2
        assert a==b and a[0]['result']['count']=='6'
        pipe.write(root/name,a);pipe.consume(root/name,b);nochange.append(dict(name=name,status='NO_CHANGE'))
    save('CONTROLS.json',dict(status='PASS',utc=utc(),faults=receipts,nochange=nochange,
        correlated_count=6,incorrect_marginal_product=16,baseline=baseline,local_calls=allcalls,
        global_queries=global_queries,extra_report_rows=reports,route=['physical_input','transfer_carry','count_witness_zero',
        'semantic','verdict','render_report','parse_report','independent_consumer'],repair_count=0))
    checkpoint('controls_complete',faults=len(receipts))

def native_checks(rows):
    by={r['input']['id']:r for r in rows};n=83;t=1<<413
    assert int(by['Nfree']['result']['count'])==n*t*t,'native closed identity'
    q=by['Nfull']['input'];wire=q['crop'];valid=0
    for initial in range(n):
        p=initial;good=True
        for j in range(2):
            rel=[(x-p)%n for x in wire[j*n:(j+1)*n]]
            rank=sum(sum(y<x for y in rel[i+1:])*factorial(n-i-1) for i,x in enumerate(rel))-factorial(n-1)
            good=good and rel[0]!=0 and 0<=rank<t;p=wire[(j+1)*n-1]
        valid+=int(good)
    assert int(by['Nfull']['result']['count'])==valid
    assert by['Nrepeat']['result']['count']=='0'
    return dict(closed_free=str(n*t*t),full_independent_inversion_indicators=83,full_count=valid,
        repeated_inventory_zero=True,native_recipes=4)

def catalogue(engine,name):
    root=D/'generated'/name;assert not root.exists(),'STORAGE_NOT_EMPTY'
    queries,oracle,stats=recipes.tiny()
    extra=recipes.fixtures();native=recipes.native();queries+=extra+native
    rows,local,checks=evaluate(queries,engine,oracle)
    assert all(x['result']['count']=='0' for x in rows if x['input']['id'].startswith('X'))
    native_claim=native_checks(rows)
    assert len(rows)==10465 and local.calls<=1568
    pins=pipe.write(root,rows)
    # This catalogue is sealed before any consumer opens its output, and never reads another catalogue.
    checkpoint(name+'_sealed',engine=engine,rows=len(rows))
    consumer=pipe.consume(root,rows)
    save('generated/'+name+'_local.json',local.receipt())
    tinyrows=[x for x in rows if x['input']['id'].startswith('T')]
    save('generated/'+name+'_receipt.json',dict(engine=engine,utc=utc(),stats=stats,queries=len(rows),
        oracle_queries=10453,oracle_emissions=sum(s['oracle_emissions'] for s in stats),
        full_permutations_scanned=sum(s['full_permutations_scanned'] for s in stats),local_calls=local.calls,
        transfer_requests=local.requests,cache_hits=local.hits,immediate=local.immediate,
        witness_frame_checks=checks+consumer['witness_frame_checks'],seal=pins,consumer=consumer,
        native=native_claim,native_rows=[r for r in rows if r['input']['id'].startswith('N')],
        tiny_supported=sum(int(r['result']['count'])>0 for r in tinyrows),
        tiny_zeros=sum(int(r['result']['count'])==0 for r in tinyrows),
        count_sum=str(sum(int(r['result']['count']) for r in tinyrows))))
    checkpoint(name+'_complete',local_calls=local.calls)

def compare(left,right,output):
    a,b=D/'generated'/left,D/'generated'/right
    # B was sealed in a separate process before the first opening of A here.
    pins={}
    for name in (*pipe.FILES,'SEAL.json'):
        x,y=(a/name).read_bytes(),(b/name).read_bytes();assert x==y,'SEMANTIC_REBUILD_DISCREPANCY:'+name
        pins[name]=dict(bytes=len(x),sha256=tr.digest(x))
    expected=json.loads((b/'SEMANTIC.json').read_bytes())['rows'];consumer=pipe.consume(a,expected)
    save(output,dict(status='PASS',utc=utc(),left=left,right=right,bytes=pins,consumer=consumer,
        local_primitives='shared explicit828 A/B',global_methods='forward counts vs recursive suffix counts',
        physical_oracle='literal permutations + every retained rank tuple + every initial coordinate'))
    checkpoint(output,status='PASS')

def main():
    mode,*args=sys.argv[1:];checkpoint('before_'+mode)
    if mode=='interrupt':print('READY831_INTERRUPT',flush=True);signal.pause()
    elif mode=='controls':controls()
    elif mode=='catalogue':catalogue(*args)
    elif mode=='compare':compare(*args)
    elif mode=='precheck':
        # Arithmetic only, no physical numerical catalogue built here.
        exact=[211*16,247*16,125*25];assert exact==[3376,3952,3125]
        bound=4*22586+2000+2000+400+100;assert bound==94844 and bound<100000
        save('DOMAIN_PRECHECK.json',dict(status='PASS',groups=[211,247,125],queries=exact,total=10453,
             four_global_queries=41812,inclusive_upper_bound=bound,oracle_emissions=1264,
             local_per_catalogue_bound=1191+128+249,catalogues=4))
        checkpoint('precheck_complete')
    else:raise ValueError(mode)
if __name__=='__main__':main()
