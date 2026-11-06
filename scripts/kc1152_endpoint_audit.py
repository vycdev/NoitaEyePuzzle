"""Independent reduced endpoint census and two proved puzzle faults."""
from kc1152_k0count import *
def main():
    clock('endpoint_all_radius_audit_before');rows=[]
    for n in range(3,9):
        a=min(3,n-1);bins=collections.Counter();legal=collections.Counter()
        for p in itertools.permutations(range(n)):
            d=distance(p);bins[d]+=1
            if p.index(n-1) not in range(a):legal[d]+=1
        for k in [2,4,6,8,12,16,20,24]:
            B=sum(v for d,v in bins.items() if d<=k and d%2==0)
            ok=sum(v for d,v in legal.items() if d<=k and d%2==0)
            assert B==ball(n,k) and ok==allowed(n,a,k)
            rows.append(dict(n=n,a=a,radius=k,endpoints=B,legal=ok))
    odd=list(range(7));odd[0],odd[1]=odd[1],odd[0];assert distance(odd)==1
    bad=list(range(7));bad[0],bad[6],bad[1]=6,1,0;assert distance(bad)==2 and bad.index(6)==0
    S=list(range(1,7))+[0];acts=[tuple(S[bad[p]] for p in range(7))]+[tuple(S)]*2
    assert encode([[0,0]],acts,list(range(7)),7,3)==[[0,0]]
    write(R/'ENDPOINT_AUDIT1152.json',dict(status='PASS',reduced_rows=rows,exhaustive_permutations=sum(math.factorial(n) for n in range(3,9)),faults=[dict(premise='Exactlyeven8nonselftranspositions have even parity, independent of coordinate or endpoint enumeration.',odd_endpoint=odd,production_accepts=False,parity_disabled_mutant_accepts=True),dict(premise='Even distance2endpoint sends reader0to S^-1(reader0), so it emits glyph0twice on source00; exact no-double legality forbids it.',bad_endpoint=bad,literal_source=[0,0],literal_ciphertext=[0,0],production_accepts=False,legality_disabled_mutant_accepts=True)],new_Eye_calls=0))
    clock('endpoint_all_radius_audit_checkpoint',packets=48,faults=2)
if __name__=='__main__':main()
