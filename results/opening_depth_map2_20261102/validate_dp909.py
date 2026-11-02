"""Independent high-precision enumeration of prescribed-order full-tree weights."""
import ctypes as C,decimal,fractions,itertools,json,random
import study909 as s
P=s.P;G=s.G
def run():
    s.clock('stage3_exact_dp_validation_before')
    decimal.getcontext().prec=60;D=decimal.Decimal
    p=D(1)/13;q=D(12)/13
    clades=[set(range(9)),{0,1,2},{3,4,5,6,7,8},{4,6,7,8},{6,7,8}]
    internal_kids=[[1,2],[],[3],[4],[]]
    lib=C.CDLL(str(G/'topology909.dylib'));lib.partition909.argtypes=[C.POINTER(C.c_int),C.POINTER(C.c_double)];lib.partition909.restype=C.c_double
    rng=random.Random(s.r.seed(909,'dp_validation'));maxrel=0.;records=[]
    for i in range(64):
        order=rng.sample(range(9),9);w=[[D(1)]*135 for _ in clades]
        for j,b in enumerate(order[1:],1):
            previous=set(order[:j]);node=min((k for k,c in enumerate(clades) if b in c and c&previous),key=lambda k:len(clades[k]))
            allowed=clades[node]&previous
            for d in range(135):
                mass=D(0)
                for a in allowed:
                    cap=min(s.r.LENGTHS[a],s.r.LENGTHS[b])-2
                    if d<cap:mass+=p*q**d
                    elif d==cap:mass+=q**d
                w[node][d]*=mass/j
        ff=[[D(0)]*135 for _ in clades]
        for node in range(4,-1,-1):
            for d in range(135):
                value=w[node][d]
                for child in internal_kids[node]:value*=sum(ff[child][d+1:])
                ff[node][d]=value
        answer=sum(ff[0]);out=(C.c_double*675)();actual=lib.partition909((C.c_int*9)(*order),out)
        rel=abs(actual-float(answer))/float(answer);maxrel=max(maxrel,rel)
        for expected,observed in zip(itertools.chain.from_iterable(ff),out):
            if expected:rel=abs(observed-float(expected))/float(expected);maxrel=max(maxrel,rel);assert rel<1e-11
            else:assert observed==0
        records.append(dict(order=order,decimal_partition=str(answer),compiled_partition=actual))
    # Independent exact-rational unbounded-depth reference: subset recursion
    # sums compatible order/parent histories, then geometric series sum depths.
    F=fractions.Fraction;prob=[F(0) for _ in range(512)];prob[0]=F(1)
    for mask in range(511):
        seen={b for b in range(9) if mask&(1<<b)};j=len(seen)
        for b in set(range(9))-seen:
            if not j:factor=F(1,9)
            else:
                c=min((c for c in clades if b in c and c&seen),key=len)
                factor=F(len(c&seen),j*(9-j))
            prob[mask|(1<<b)]+=prob[mask]*factor
    pp=F(1,13);qq=F(12,13);z=pp**8/(1-qq**8)
    for e in [2,5,3,2]:z*=qq**e/(1-qq**e)
    unbounded=prob[511]*z
    s.write('DP_VALIDATION.json',dict(status='PASS',prescribed_orders=64,DP_entries_checked=64*675,decimal_digits=60,max_relative_difference=maxrel,records=records,compatible_history_probability_exact=str(prob[511]),uncapped_full_probability_exact=str(unbounded),uncapped_full_probability=float(unbounded),scope='capped partition DP tested against independent Decimal; uncapped rational reference is diagnostic only, not substituted for capped source'))
    s.clock('stage3_exact_dp_validation_complete',status='PASS',orders=64,entries=64*675,max_relative_difference=maxrel)
if __name__=='__main__':run()
