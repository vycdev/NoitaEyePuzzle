"""Exact support counts and measured pipeline forecasts, not entropy claims."""
import itertools
import math
from common import clock, save
from source_bounds import parameters, source_entropy

def action_domain(n,m):
    ident=tuple(range(n));swaps=list(itertools.combinations(range(n),2))
    current={ident}
    for _ in range(m):
        following=set()
        for t in current:
            for x,y in swaps:
                v=list(t);v[x],v[y]=v[y],v[x];following.add(tuple(v))
        current=following
    return current

def main():
    clock('enumeration_forecast_before');cells={}
    for n in (5,7,9,11):
        p=parameters(n,1);a=p['a'];domain=action_domain(n,p['m']);r=set(range(a))
        din=sum(0 not in {t[x] for x in r} for t in domain)
        dout=sum(a not in {t[x] for x in r} for t in domain)
        count=sum(math.factorial(a)*math.factorial(n-a)*math.comb(a,k)*math.comb(n-a,k)
                  *din**(a-k)*dout**k for k in range(min(a,n-a)+1))
        classes=a*math.perm(a,2)*a*math.perm(a,3)//math.factorial(a)
        cases=count*classes
        # Rate is the actual same-machine N7 C++ primary receipt. Forecasts
        # describe this enumeration pipeline, not a universal complexity bound.
        seconds=cases/(390168576/37.0275)
        h=source_entropy(p)
        cells[n]=dict(action_domain=len(domain),legal_T_in=din,legal_T_out=dout,
            S_action_tuples_fixed_readers=count,prefix3_source_classes=classes,
            prefix3_key_class_cases=cases,forecast_seconds_primary=seconds,
            forecast_hours_primary=seconds/3600,
            source_class_support_lower_log2=h['positive_source_support_lower_log2']-math.log2(math.factorial(a)),
            N5_boundary_extension=(n==5))
    assert cells[5]['S_action_tuples_fixed_readers']==5640
    assert cells[7]['S_action_tuples_fixed_readers']==7225344
    save('ENUMERATION_FORECAST.json',dict(cells=cells,
        N7_measured_primary_seconds=37.0275,N7_measured_cases=390168576,
        conclusion='Even prefix3N9/11 exceeds the cap in this pipeline. Full source direct enumeration has astronomical positive support even for one fixed legal key. Certified bounds required.',
        checkpoint=clock('enumeration_forecast_checkpoint')))
    print(cells)

if __name__=='__main__':main()
