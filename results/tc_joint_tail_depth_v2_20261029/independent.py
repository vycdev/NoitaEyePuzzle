"""Separately written scorer: exact integer midpoint ranks, bisect, scalar loops.

Does not import orthant.py, scipy, or the Step200 rank/depth implementation.
common is used for clock/receipt I/O only. No target vector is used on a stop.
"""
from bisect import bisect_left, bisect_right
from fractions import Fraction


def one(reference, query):
    n=len(reference); d=len(query)
    ordered=[sorted(row[j] for row in reference) for j in range(d)]
    # These integers represent 2*(n+1)*u. Avoid all float rank comparisons.
    def integer_rank(values,value):
        lo=bisect_left(values,value); hi=bisect_right(values,value)
        return lo+hi+1
    rr=[[integer_rank(ordered[j],row[j]) for j in range(d)] for row in reference]
    qr=[integer_rank(ordered[j],query[j]) for j in range(d)]
    signs=[]
    for j in range(d):
        a=sorted(row[j] for row in rr)
        middle=a[(n-1)//2]+a[n//2]
        signs.append((2*qr[j]>middle)-(2*qr[j]<middle))
    count=0
    for row in rr:
        admitted=True
        for j,s in enumerate(signs):
            if (s>0 and row[j]<qr[j]) or (s<0 and row[j]>qr[j]):
                admitted=False;break
        count+=admitted
    return count,signs


def calibrate(reference):
    return [one(reference[:i]+reference[i+1:],reference[i])[0]
            for i in range(len(reference))]


def evaluate(reference,queries,calibration=None):
    n=len(reference)
    calibration=calibrate(reference) if calibration is None else calibration
    output=[]
    for query in queries:
        count,signs=one(reference,query)
        t=Fraction(count,n)
        hits=sum(Fraction(k,n-1)<=t for k in calibration)
        output.append(dict(T_count=count,T_denominator=n,signs=signs,
                           numerator=hits+1,denominator=n+1,p=float(Fraction(hits+1,n+1))))
    return output,calibration


def main():
    from common import OUT,GEN,clock,read,save,pin
    import numpy as np
    clock('stage3 before independent pilot verification; binding evaluation forbidden')
    arrays=np.load(GEN/'pilot_arrays.npz',allow_pickle=False)
    report=read(OUT/'CAPABILITY.json')
    reference=arrays['reference'].tolist();oref=arrays['o3_reference'].tolist()
    tc=calibrate(reference);oc=calibrate(oref)
    assert tc==arrays['calibration'].tolist()
    assert oc==arrays['o3_calibration'].tolist()
    checks=[]
    for name,ref,query,cal in (
        ('own_reference',reference,arrays['query'].tolist(),tc),
        ('moderate_shift',reference,arrays['plant'].tolist(),tc),
        ('failing_cohort',reference,arrays['q4'].tolist(),tc),
        ('O3_to_TB3',reference,arrays['o3_query'].tolist(),tc),
        ('TB3_to_O3',oref,arrays['query'].tolist(),oc),
        ('O3_own',oref,arrays['o3_query'].tolist(),oc)):
        rows,_=evaluate(ref,query,cal)
        expected=report[name]
        assert [z['T_count'] for z in rows]==expected['T_counts']
        assert [z['p'] for z in rows]==expected['pvalues']
        checks.append(dict(name=name,n=len(rows),all_counts_and_rational_p_match=True,
                           detected_at_05=sum(z['p']<=.05 for z in rows)))
    save('INDEPENDENT.json',dict(status='PASS',method='bisect integer midpoint ranks; scalar orthant predicates; Fraction comparisons',
        code=pin(__file__),calibration_counts_checked=len(tc)+len(oc),query_ps_checked=384,
        comparisons=checks,binding_p=None,binding_p_status='NOT_COMPUTED',
        reason='Stage3(b,c) failed. Independent binding Eye p is prohibited by the same gate.',
        Eye_evaluated=False))
    clock('stage3 independent verification checkpoint PASS')


if __name__=='__main__':main()
