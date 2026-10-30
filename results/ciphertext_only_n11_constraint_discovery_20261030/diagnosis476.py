"""Certified same-effective-action base subset, not an all-equivalent-key claim."""
import itertools,json,math
from fractions import Fraction as Q
import common476 as c
c.install(); c.history()
from controls349 import exact_domain

def main():
    before=c.clock('stage0_diagnosis_before'); rows=[]
    prior=c.REPO/'results/ciphertext_only_n11_v5_pruning_20261030'
    pins=json.loads((prior/'FREEZE.json').read_text())['pins']
    checks=[dict(path=x,match=c.digest(prior/x)==h,sha256=h) for x,h in pins.items()]
    assert all(x['match'] for x in checks)
    for tag in (425200002,425200006):
        packet=json.loads((c.ROOT/f'generated/solver/packet{tag}.input.json').read_text());p=packet['params']
        key=json.loads((c.ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text())['key']
        n,a,f=p['n'],p['a'],p['f']; R=tuple(sorted(key['read'])); U=key['actions']; dom=[t for t,w in exact_domain(n,f,p['m'],range(f))]; ds=set(dom)
        bases=set()
        for t in dom:
            S=[None]*n
            for x in range(n):S[t[x]]=U[0][x]
            inv=[S.index(x) for x in range(n)]
            if all(tuple(inv[u[x]] for x in range(n)) in ds for u in U):bases.add(tuple(S))
        cross=Q(7836693,500000000); hit=Q(0); hist={}
        for S in sorted(bases):
            for extra in itertools.combinations(sorted(set(range(n))-set(R)),f-a):
                F=set(R)|set(extra); k=sum(S[x] not in F for x in F)
                bm=Q(math.factorial(k),math.factorial(f)*math.factorial(n-f)*math.perm(max(f,n-f),k))*cross**k*(1-cross)**(min(f,n-f)-k)
                # v4 proposal conditions the reader subset on first label.
                hit+=bm/math.comb(n-1,a-1)/math.comb(n-a,f-a)
                hist[k]=hist.get(k,0)+1
        count=len(bases)*math.comb(n-a,f-a); total=math.comb(n-1,a-1)*math.comb(n-a,f-a)*math.factorial(n)
        stats=[r for r in json.loads((prior/'PILOT.json').read_text())['rows'] if r['tag']==tag and r['version']=='v5'][0]['stats']; rate=stats['draws']/stats['seconds']
        rows.append(dict(tag=tag,same_U_shuffles=len(bases),same_U_bases=count,compatible_base_count_certified_interval=[count,total],same_U_crossing_histogram=hist,same_U_hit_probability_exact=str(hit),hit_probability_certified_interval=[float(hit),1],expected_draws_certified_interval=[1,float(1/hit)],expected_draws_to_same_U_subset=float(1/hit),v5_draws_per_native_second=rate,expected_native_seconds_to_same_U_subset=float(1/hit)/rate,qualification='Exact count and proposal mass for bases admitting the planted effective actions and reader set. Other observationally equivalent actions/readers may add bases, so this is a certified lower bound on total compatible bases/hit probability and upper bound on true expected draws. No uniform-base assumption.'))
    c.save('BASE_DIAGNOSIS.json',dict(status='PASS',v5_freeze_pins=checks,rows=rows,checkpoint=c.clock('stage0_checkpoint')))
    print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
