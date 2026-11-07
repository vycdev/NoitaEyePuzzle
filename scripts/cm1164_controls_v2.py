"""Revalidate exact key sets and add the previously missing prefix-crib control."""
from cm1164_z83_v2 import *
def main():
    import cm1164_controls as checks
    checks.R=G/'control_v2';checks.R.mkdir(exist_ok=True);checks.main()
    original=read(checks.R/'CONTROLS1164.json');extra=[]
    for n,A,lens,horizon,seed in [(5,2,[6,5],4,1164040000),(83,27,L,128,1164040001)]:
        key=draw(seed,n,A);r=random.Random(seed);pt=[[r.randrange(A) for _ in range(l)] for l in lens];ct=emit(key,pt);cy=prefix(ct,horizon);expected=prefix(pt,horizon)
        o=solve(cy,30,n,A,crib=pt,supplied_naming=key['reset'],supplied_shifts=key['shifts']);assert o['status']=='SAT' and o['plaintext']==expected
        extra.append(dict(n=n,A=A,horizon=horizon,full_crib_beyond_prefix=True,exact_prefix=True,status=o['status']))
    write(R/'CONTROLS_V2_1164.json',dict(status='PASS',baseline_controls_repeated=original,prefix_crib_controls=extra,original_consumer=pin(ROOT/'scripts/cm1164_z83.py'),repair_wrapper=pin(ROOT/'scripts/cm1164_z83_v2.py'),scope='Only truncate verifier cribs to observed prefix length. Model, legal key set, branch/search seed, budget and selection unchanged.'))
if __name__=='__main__':main()
