"""Exact abstract key-family cardinalities; no scientific sampling."""
from common419 import *
def stir(n,dmax=8):
    # c(n,n-d), unsigned Stirling numbers of first kind.
    row=[1]+[0]*dmax
    for m in range(1,n+1):row=[row[d]+(m-1)*(row[d-1] if d else 0) for d in range(dmax+1)]
    return row

def key_counts(A):
    N=sum(stir(83)[d] for d in range(0,9,2));F=sum(stir(82)[d] for d in range(0,9,2));assert (N-F)%82==0
    moved=(N-F)//82;Lo=N-A*moved;Li=(83-A)*moved
    # Q inverse maps h of the A named readers into the read bank.
    scaffold_sum=sum(math.comb(A,h)*math.comb(83-A,A-h)*Li**h*Lo**(A-h) for h in range(A+1))
    full=math.factorial(83)**2*math.factorial(A)*scaffold_sum
    return dict(N=N,F=F,L_out=Lo,L_in=Li,exclusions=149,L_random_nonstructured=Lo-149,full_K0=full,ring=6806*Lo**A)

def tiny_check():
    checked=0
    for n in [5,6,7]:
        for A in [2,3]:
            vals=[]
            for p in itertools.permutations(range(n)):
                seen=set();cy=0
                for a in range(n):
                    if a not in seen:
                        cy+=1;j=a
                        while j not in seen:seen.add(j);j=p[j]
                if (n-cy)%2==0 and n-cy<=4:vals.append(p)
            N=len(vals);F=sum(p[0]==0 for p in vals);assert (N-F)%(n-1)==0
            for x in range(n):
                got=sum(all(p[r]!=x for r in range(A)) for p in vals)
                want=(n-A)*(N-F)//(n-1) if x<A else N-A*(N-F)//(n-1)
                assert got==want;checked+=1
    return checked

def main():
    clock('Stage1 before dose design freeze')
    levels={};counts={A:key_counts(A) for A in [27,30]};fracs=[0,.125,.25,.5,.75]
    pred={'OR':[(.184,455),(.205,320),(.235,220),(.285,140),(.330,100)],'AP':[(.229,453),(.245,310),(.270,210),(.315,130),(.350,95)]}
    axes={}
    for axis in ['OR','AP']:
        axes[axis]=[]
        for j,d in enumerate(fracs):
            a=f'{axis}{j}';x=dict(axis=axis,dose=d,description='Public prefix of letters3..A-1 replaced by random8 actions; anchors0/1/2 retained.',pred_E8=pred[axis][j][0],pred_S2=pred[axis][j][1])
            for lang,A in [('en',27),('fi',30)]:
                m=math.floor(d*(A-3)+.5);size=6806*37*3**(A-3-m)*(counts[A]['L_out']-149)**m
                x['m_'+lang]=m;x['key_count_'+lang]=str(size);x['bits_'+lang]=math.log2(size)
            levels[a]=x;axes[axis].append(a)
        axes[axis]+=['R8','K0']
    for a,d,e,s in [('R8',.875,.39,85),('K0',1,.43,90)]:
        x=dict(axis='shared endpoint',dose=d,pred_E8=e,pred_S2=s)
        for lang,A in [('en',27),('fi',30)]:
            size=counts[A]['ring' if a=='R8' else 'full_K0'];x['key_count_'+lang]=str(size);x['bits_'+lang]=math.log2(size)
        levels[a]=x
    description='Two one-parameter letter-contamination paths start at OR10 and AP10. At doses0/.125/.25/.5/.75, replace round(d*(A-3)) public leading letters among3..A-1 by historical random8 actions on the same +1 ring, fixed even readers and affine face deck. Each random action excludes the149 possible AP10/OR10 aperture permutations (identity plus4 per37 anchors), making this family count exact. Anchors0/1/2 retain fixed exponents0/1/2. Dose.875 (R8) releases all letter actions to unrestricted random8 on that ring; dose1 is the exact unmodified full406 K0 sampler, including its arbitrary scaffold. Thus these are discrete paths; the final scaffold release is explicitly a discontinuity, not an unmeasured smooth morph. Both paths use identical random replacement actions for each matched source group; each level has its own null.'
    count_scope='Counts are exact cardinalities of the declared factorized mathematical key family (D,R,Q,T_a), not PRNG seed coverage, probability entropy, or ciphertext-equivalence classes. Structured/mixed counts are also distinct physical (D,R,actions) keys, because anchor1 identifies the aperture. Every T is an even permutation of transposition distance≤8, realizable by exactly8 swaps with cancelling padding. The unconditioned K0 count includes all face permutations, ordered reader injections and common Q, and counts Q as a formal key parameter; distinct Q factorizations can encode the same physical action bank. Reader/deck slot gauge and factorization ambiguity are discussed separately in placement. The eight-group gate is tested on full K0, never substituted by the conditioned ring endpoint.'
    save('DESIGN.json',dict(before_new_draw=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),description=description,count_scope=count_scope,axes=axes,levels=levels,crossing_prediction='Predicted S2 never crosses80 on either frozen path: minima85 at the fully random ring endpoint; the late-E8 threshold is predicted to be lost before S2 approaches80. Piecewise-linear pilot interpolation will report any actual crossing, without extrapolation.',cardinality_formula=dict(structured_mixed='6806*37*3^(A-3-m)*(L_out-149)^m',ring='6806*L_out^A',full='(83!)^2*A! * sum_h C(A,h) C(83-A,A-h) L_in^h L_out^(A-h)',N='sum even d=0,2,4,6,8 c(83,83-d)',F='sum even d=0,2,4,6,8 c(82,82-d)',L_out='N-A*(N-F)/82',L_in='(83-A)*(N-F)/82'),integer_constants={str(A):{k:str(v) for k,v in c.items()} for A,c in counts.items()},tiny_exhaustive_checks=tiny_check(),pilot_trials=balanced(419100000,8),main_trials=balanced(419200000,32),bootstrap_seed=419300000))
    print(json.dumps({a:{k:x[k] for k in ['bits_en','bits_fi','pred_E8','pred_S2']} for a,x in levels.items()},indent=2))
    clock('Stage1 design complete')
if __name__=='__main__':main()
