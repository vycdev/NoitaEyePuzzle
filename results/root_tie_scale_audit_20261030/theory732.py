from audit732 import *
clock('stage1_theory_before')
cs=[];c=F(7836693,500000000)
for a in (27,30):
 n=83;g=n-a;h=min(a,g);wg=2*(1-c)/F(n*(g-1));wx=c/F(n)*(F(1,a)+F(1,g));z=1-a*wx
 q=wg/z;q0=(1-(g-1)*wg-a*wx)/z;dot=2*q0*q+(g-2)*q*q
 ans=F(a-1,g)+F(h*(h-1),a)*c*c*(dot-F(1,g))
 cs.append(dict(N=n,A=a,F=a,m=1,expected_root_rivals=float(ans),exact=str(ans),zero_shuffle_crossing_reference=float(F(a-1,g)),expected_outside_preimage_pairs=float(h*(h-1)*c*c),law='613 K0 extension: F=ordered reader bank, one transposition per letter, crossing c=.015673386, independent action rejection until no-double; root uniform by letter symmetry',finite_cap_qualification='unbounded action rejection idealization; failure per letter at most (1-c/A)^100000; across A30 keys abort probability<6.1e-22, perturbing the displayed expected count by<2e-20; no claim about Eye key law'))
s=read('STAGE1.json');rs=s['lemma_comparison'];assert len(rs)==108 and all(r['condition'] and r['replay'] and r['root_only'] for r in rs)
save('THEORY.json',dict(status='PASS',condition='For fixed legal readers/actions, Dprime=D composed Ua composed inverse(Ub). Root-only replacement a->b with identical state after update exists iff inverse(Ua)(ra)=inverse(Ub)(rb). This is necessary/sufficient for state coalescence, not for every finite-ciphertext equivalence obtainable with other key changes.',saved_rivals=108,all_predicate_and_physical=True,N83=cs,clock1='After a common unchanged first root a, changing only clock1 from x to y and coalescing at clock2 forces Dprime=D Ua Ux inverse(Uy) inverse(Ua). Both emission equations Dprime(ra)=D(ra), and Dprime(Ua(ry))=D(Ua(rx)) must hold. Second is vx=vy; first additionally requires Ux inverse(Uy) to fix inverse(Ua)(ra). Therefore clock0 lemma alone does not extend. Cost is nine changed characters for one shared clock, eighteen if both change. At1027 these cost0.87634% and1.75268%; at500 cost1.8% and3.6%.',checkpoint=clock('stage1_complete')))
print(cs)
