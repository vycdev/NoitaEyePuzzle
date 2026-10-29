"""Independent table/statistic/Holm/tail/permutation audit; then output seal."""
from common_253 import *
from audit_253 import direct_pearson,exhaustive_labels
from study_253 import verify_freeze

def independent_vectors(ns,m):
    # Cartesian enumeration of all but the last coordinate, unlike production recursion.
    for head in itertools.product(*(range(min(n,m)+1) for n in ns[:-1])):
        final=m-sum(head)
        if 0<=final<=ns[-1]:
            x=list(head)+[final];yield x,math.prod(math.comb(n,y) for n,y in zip(ns,x))

def audit_exact(d,x,t):
    obs=direct_pearson(d,x);m=[sum(z) for z in x];hit=allw=0;count=0
    # Direct Fraction cells for each stratum allocation, cached once; joint tails by rational compare.
    lists=[]
    for dd,mm in zip(d,m):
        lists.append([(direct_pearson([dd],[v]),w) for v,w in independent_vectors(dd['ns'],mm)])
    for (s1,w1),(s2,w2) in itertools.product(*lists):
        w=w1*w2;allw+=w;hit+=w if s1+s2>=obs else 0;count+=1
    assert str(hit)==t['tail_numerator'] and str(allw)==t['tail_denominator']
    return count

def independent_samples(ci,d,ms):
    rng=np.random.default_rng(np.random.SeedSequence([253000000,3,ci]));B=131071;chosen={0,1,2,8191,65535,131070};got={}
    for start in range(0,B,8192):
        size=min(8192,B-start);cs=[];ys=[]
        for dd,m,k in zip(d,ms['corner'],ms['onset']):
            remaining=np.repeat(m,size);capacity=sum(dd['ns']);cc=[]
            for j,n in enumerate(dd['ns']):
                if j==len(dd['ns'])-1:value=remaining.copy()
                else:value=rng.hypergeometric(ngood=n,nbad=capacity-n,nsample=remaining)
                cc.append(value);remaining=remaining-value;capacity-=n
            remaining=np.repeat(k,size);capacity=np.repeat(m,size);yy=[]
            for j,nn in enumerate(cc):
                if j==len(cc)-1:value=remaining.copy()
                else:
                    value=np.zeros(size,dtype=np.int64);inds=np.flatnonzero(capacity)
                    value[inds]=rng.hypergeometric(ngood=nn[inds],nbad=capacity[inds]-nn[inds],nsample=remaining[inds])
                yy.append(value);remaining-=value;capacity-=nn
            cs.extend(cc);ys.extend(yy)
        for i in sorted(chosen):
            if start<=i<start+size:got[i]=(list(map(int,(a[i-start] for a in cs))),list(map(int,(a[i-start] for a in ys))))
    return got

def run():
    checkpoint('independent_validation_before');verify_freeze();directory=GEN/'main';rows=list(lines(directory/'rows.jsonl'));tests=read(directory/'tests.json')
    book=read(directory/'BOOK_TABLE.json');cohort=read(directory/'COHORT_TABLE.json');samples=list(lines(directory/'permutation_samples.jsonl'))
    assert len(rows)==3456 and len(tests)==40 and len(book)==360 and len(cohort)==40
    max_stat_error=0.;margins=0
    for t in tests:
        rr=[r for r in rows if r['cohort']==t['cohort']];dd=[];xx=[]
        for lang in ('en','fi'):
            lr=[r for r in rr if r['language']==lang];books=sorted(set(r['book'] for r in lr));ns=[];ys=[]
            for b in books:
                br=[r for r in lr if r['book']==b];n=len(br);m=sum(bool(r[t['response']]) for r in br);ns.append(n);ys.append(m)
                bt=next(z for z in book if (z['cohort'],z['response'],z['language'],z['book'])==(t['cohort'],t['response'],lang,b))
                assert (bt['n'],bt['events'])==(n,m)
                others=[r for r in lr if r['book']!=b];assert bt['leave_one_book_out_n']==len(others) and bt['leave_one_book_out_events']==sum(r[t['response']] for r in others)
                assert bt['rate']==m/n and bt['leave_one_book_out_rate']==sum(r[t['response']] for r in others)/len(others);margins+=1
            dd.append(dict(language=lang,books=books,ns=ns));xx.append(ys)
        independent=direct_pearson(dd,xx);max_stat_error=max(max_stat_error,abs(float(independent)-t['statistic']));assert abs(float(independent)-t['statistic'])<1e-12
        if t['method'].startswith('Monte Carlo'):
            assert t['p']==(t['exceedances']+1)/131072 and t['B']==131071
        else:assert t['p']==float(F(int(t['tail_numerator']),int(t['tail_denominator'])))
    # Independent Holm implementation and all decisions, including table echoes.
    order=sorted(range(40),key=lambda i:tests[i]['p']);prev=0.;rejected=[]
    for rank,i in enumerate(order):
        t=tests[i];adj=min(1,max(prev,(40-rank)*t['p']));prev=adj
        assert abs(t['holm_p']-adj)<1e-15 and t['reject_01']==(adj<=.01)
        ct=next(x for x in cohort if (x['cohort'],x['response'])==(t['cohort'],t['response']));assert ct['holm_p']==adj
        for bt in book:
            if (bt['cohort'],bt['response'])==(t['cohort'],t['response']):assert bt['holm_p']==adj
        if adj<=.01:rejected.append([t['cohort'],t['response'],adj])
    exact_checks=[];sample_checks=[]
    for ci,c in enumerate(sorted({r['cohort'] for r in rows})):
        rr=[r for r in rows if r['cohort']==c];d=designs(rr);ms={k:[sum(v) for v in totals(rr,d,k)] for k in ('corner','onset')}
        for t in [t for t in tests if t['cohort']==c and t['method'].startswith('exact')]:
            states=audit_exact(d,totals(rr,d,t['response']),t);exact_checks.append(dict(cohort=c,response=t['response'],states=states))
        ss=[s for s in samples if s['cohort']==c]
        if not ss:continue
        replay=independent_samples(ci,d,ms)
        for s in ss:
            C=s['corner'];Y=s['onset'];assert (C,Y)==replay[s['index']]
            assert all(0<=y<=a<=n for a,y,n in zip(C,Y,sum((v['ns'] for v in d),[])))
            offset=0
            for dd,m,k in zip(d,ms['corner'],ms['onset']):
                L=len(dd['ns']);assert sum(C[offset:offset+L])==m and sum(Y[offset:offset+L])==k;offset+=L
            for response,A in [('corner',C),('onset',Y)]:
                t=next(t for t in tests if t['cohort']==c and t['response']==response);xs=[A[:len(d[0]['ns'])],A[len(d[0]['ns']):]]
                direct=direct_pearson(d,xs);obs=direct_pearson(d,totals(rr,d,response))
                score,w,scale,const,T=statistic(d,xs);assert (score>=t['score'])==(direct>=obs)
            sample_checks.append(dict(cohort=c,index=s['index']))
        checkpoint('validation_cohort_checkpoint',cohort=c)
    # Independently audit small weighted tails using labelled row subsets again.
    tiny=[]
    for x in [[[0,0],[0,0]],[[1,1],[1,1]],[[2,0],[0,2]],[[2,2],[0,0]]]:
        d=[dict(language='en',ns=[2,2]),dict(language='fi',ns=[2,2])];e=exact_tail(d,x);o=exhaustive_labels(d,x);assert float(o)==e['p'];tiny.append(str(o))
    # All writers are context-closed; the main command returned exit zero before this validator.
    assert read(directory/'FINALIZER.json')['status']=='PASS' and read(directory/'footer.json')['worker_exit']==0
    verify_freeze();result=dict(status='PASS',rows=3456,contingency_margins=margins,tests=40,max_statistic_error=max_stat_error,holm_decisions=40,rejections=rejected,independent_exact_tails=exact_checks,independent_production_permutation_samples=sample_checks,tiny_label_oracle=tiny,worker_exit=0,complete_identity_footer=True,frozen_inputs_unchanged=True)
    dump(OUT/'VALIDATION.json',result)
    files=[directory/n for n in ['rows.jsonl','tests.json','footer.json','permutation_samples.jsonl','BOOK_TABLE.json','COHORT_TABLE.json','FINALIZER.json']]
    dump(OUT/'OUTPUT_SEAL.json',dict(status='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[digest(p) for p in files],validation=digest(OUT/'VALIDATION.json'),writers_closed=True,worker_exit=0))
    checkpoint('independent_validation_checkpoint',status='PASS',samples=len(sample_checks),exact=len(exact_checks))

if __name__=='__main__':
    try:run()
    except Exception as e:
        dump(OUT/'FAILED_validation.json',dict(status='INCOMPLETE' if isinstance(e,(TimeoutError,FileNotFoundError)) else 'DISCREPANCY',error=repr(e)));raise
