import hashlib, json
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
ROOT_RESULT='results/recency_complement_root_v1/actual/result.json'
PRODUCER_RESULT='results/recency_complement_actual_v1/attempt_05/result.json'
PRODUCER_SOURCE='results/recency_complement_actual_v1/attempt_05/run.py'
N=83

def main():
    root_path=ROOT/ROOT_RESULT
    data=json.loads(root_path.read_bytes())
    eligible=data['eligible_pools']
    L=[4]*N
    counts={}
    for size_text,pools in eligible.items():
        size=int(size_text)
        counts[size_text]=len(pools)
        for pool in pools:
            assert len(pool)==size
            for x in pool:
                assert 0<=x<N
                L[x]=min(L[x],size)
    hist={str(k):L.count(k) for k in sorted(set(L))}
    exact=sum((Fraction(1,x) for x in L),Fraction(0))
    assert counts=={'1':2,'2':7,'3':52}
    assert hist=={'1':2,'2':7,'3':19,'4':55}
    assert exact==Fraction(307,12)
    out={'schema':'recency-complement-L-min-review-v1','status':'PASS_FROM_SAVED_ELIGIBLE_FAMILY','actual_input_read':False,'method':'L(a)=minimum size among eligible pools containing a; default 4 if none. This is the safe per-label lower-size bound because every valid partition pool is in the eligible family.','eligible_family_source':ROOT_RESULT,'eligible_family_sha256':hashlib.sha256(root_path.read_bytes()).hexdigest(),'eligible_counts_by_size':counts,'L_min_eligible_size_per_label':L,'L_histogram':hist,'sum_reciprocal_L_exact':str(exact),'floor_sum_reciprocal_L':exact.numerator//exact.denominator,'interpretation':'This per-label reciprocal cardinality bound gives K<=25; it is separate from the independently certified packing bound K<=24.','producer_attempt05_source':'results/recency_complement_actual_v1/attempt_05/run.py','producer_attempt05_source_sha256':hashlib.sha256((ROOT/PRODUCER_SOURCE).read_bytes()).hexdigest(),'producer_attempt05_result':'results/recency_complement_actual_v1/attempt_05/result.json','producer_attempt05_result_sha256':hashlib.sha256((ROOT/PRODUCER_RESULT).read_bytes()).hexdigest(),'withdrawn_attempt05_aggregation':{'formula':'maximum eligible pool size per label, default 4','histogram':{'3':28,'4':55},'sum_reciprocal':'277/12','status':'WITHDRAWN_INVALID_FOR_BOUND'}}
    Path(__file__).with_name('result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__': main()
