"""Polynomial exact TC mask moments, including a purely synthetic N83 check.

Track one and two marked reader images under the m-transposition walk.
P(Td=v,q notin T(R)) = P(Td=v)-sum_einR P(Td=v,Te=q).
Class-summed complete-graph transitions update the two-point kernel in O(mN²)
big-integer operations. This is independent of enumerating the factor words.
"""
import collections
import json
import math
from fractions import Fraction as F
from common import ROOT,clock,save
from source_bounds import old
from regression import metrics
from mask_exact import C,transposition_prior

def walk(n,f,m):
    g=n-f
    weights=[F(2,n*(f-1))*(1-C),F(2,n*(g-1))*(1-C),C*F(1,n)*(F(1,f)+F(1,g))]
    den=math.lcm(*(w.denominator for w in weights));ff,gg,cross=[int(w*den) for w in weights]
    assert math.comb(f,2)*ff+math.comb(g,2)*gg+f*g*cross==den
    incident=[(f-1)*ff+g*cross if x<f else (g-1)*gg+f*cross for x in range(n)]
    same=[ff if x<f else gg for x in range(n)]
    one=[0]*n;one[0]=1;pair=[[0]*n for _ in range(n)];pair[0][1]=1
    denominator=1
    for step in range(m):
        sumf=sum(one[:f]);sumg=sum(one[f:]);following_one=[]
        for x in range(n):
            weighted=ff*sumf+cross*sumg if x<f else cross*sumf+gg*sumg
            following_one.append((den-incident[x]-same[x])*one[x]+weighted)
        rowf=[sum(row[:f]) for row in pair];rowg=[sum(row[f:]) for row in pair]
        colf=[sum(pair[z][y] for z in range(f)) for y in range(n)]
        colg=[sum(pair[z][y] for z in range(f,n)) for y in range(n)]
        following=[[0]*n for _ in range(n)]
        for x in range(n):
            for y in range(n):
                if x==y:continue
                wxy=ff if x<f and y<f else gg if x>=f and y>=f else cross
                columns=ff*colf[y]+cross*colg[y] if x<f else cross*colf[y]+gg*colg[y]
                rows=ff*rowf[x]+cross*rowg[x] if y<f else cross*rowf[x]+gg*rowg[x]
                following[x][y]=(den-incident[x]-incident[y]+wxy-same[x]-same[y])*pair[x][y]+wxy*pair[y][x]+columns+rows
                assert following[x][y]>=0
        denominator*=den;one=following_one;pair=following
        assert sum(one)==sum(map(sum,pair))==denominator
        assert [sum(row) for row in pair]==one
    return one,pair,denominator

def swapmap(n,x,y):
    p=list(range(n));p[x],p[y]=p[y],p[x];return p

def ordered_map(n,d,e):
    p=swapmap(n,d,0);j=p.index(1);p[e],p[j]=p[j],p[e]
    assert p[d]==0 and p[e]==1
    return p

def result(n):
    p=old.params(n);p['f']=max(p['a'],p['f']);a,f,m=p['a'],p['f'],p['m'];g=n-f
    one,pair,den=walk(n,f,m)
    smallcheck=n<=11
    if smallcheck:
        prior=transposition_prior(n,f,m);one_expected=collections.defaultdict(F);two_expected=collections.defaultdict(F)
        for t,w in prior.items():one_expected[t[0]]+=w;two_expected[t[0],t[1]]+=w
        assert all(F(one[v],den)==one_expected[v] for v in range(n))
        assert all(F(pair[x][y],den)==two_expected[x,y] for x in range(n) for y in range(n))
    maps=[swapmap(n,0,e) for e in range(a)]
    normalizers=[den-sum(one[maps[e][q]] for e in range(a)) for q in range(n)]
    assert all(z>0 for z in normalizers)
    arrays=[]
    for d in (0,1):
        pairs={e:ordered_map(n,d,e) for e in range(a) if e!=d};rows=[]
        for q in range(n):
            nums=[]
            for v in range(n):
                value=0 if v==q else one[maps[d][v]]-sum(pair[h[v]][h[q]] for h in pairs.values())
                assert value>=0;nums.append(value)
            assert sum(nums)==normalizers[q];rows.append(nums)
        arrays.append(rows)
    def kind(q):return 0 if q<a else 1 if q<f else 2
    zkind={kind(q):normalizers[q] for q in range(n)}
    assert all(normalizers[q]==zkind[kind(q)] for q in range(n))
    s=min(f,g);ek=s*C;efall=s*(s-1)*C*C
    qff=1-2*ek/f+efall/(f*(f-1));qfg=((f-1)*ek-efall)/(f*(f-1));qgg=efall/(f*(f-1))
    def pw(k1,k2):
        if k1<2 and k2<2:return qff/math.perm(f,2)
        if k1==2 and k2==2:return qgg/math.perm(g,2)
        return qfg/(f*g)
    overlaps=[]
    for second in (0,1):
        sums=collections.defaultdict(int)
        for q1 in range(n):
            for q2 in range(n):
                if q1==q2:continue
                sums[kind(q1),kind(q2)]+=sum(x*y for x,y in zip(arrays[0][q1],arrays[second][q2]))
        overlaps.append(sum(pw(k1,k2)*F(num,zkind[k1]*zkind[k2]) for (k1,k2),num in sums.items()))
    same,different=overlaps
    if smallcheck:
        direct=json.loads((ROOT/'MASK_PREFIX_EXACT.json').read_text())['cells'][str(n)]
        assert same==F(direct['G_same']) and different==F(direct['G_different'])
    # One root-return bit and its underlying equal/different source token bit.
    joint={(1,(1,)):same/a,(1,(0,)):(1-same)/a,
           (0,(1,)):(a-1)*different/a,(0,(0,)):(a-1)*(1-different)/a}
    binary=metrics(joint)
    return dict(N=n,A=a,f=f,m=m,G_same=str(same),G_different=str(different),
        gap=float(same-different),binary_root_return_information=binary,
        denominator_digits=len(str(den)),two_particle_states=n*(n-1),
        direct_factor_enumeration_match=smallcheck,
        scope='Exact synthetic TC key prior. The binary source target is equality of independent uniform next tokens at the root fork. ForN83 the first3-symbol BE must select the left root child because the right choice destroys fork5; conditioning leaves those two tokens independent uniform. No Eye ciphertext or Eye-information claim.')

def main():
    clock('exact_transposition_walk_before');cells={n:result(n) for n in (5,7,9,11,83)}
    # Freeze a small-N local-law fit separately from evaluating its N83 error.
    xs=[cells[n]['gap']*math.log2(cells[n]['A'])/cells[n]['A'] for n in (5,7,9,11)]
    ys=[cells[n]['binary_root_return_information']['I'] for n in (5,7,9,11)]
    beta=sum(x*y for x,y in zip(xs,ys))/sum(x*x for x in xs)
    pred=beta*cells[83]['gap']*math.log2(cells[83]['A'])/cells[83]['A']
    actual=cells[83]['binary_root_return_information']['I']
    save('WALK_MARGINALS.json',dict(status='PASS:exact one/two-particle integer kernels',cells=cells,
        local_heuristic_fit=dict(formula='I_single_return~beta*(G_same-G_different)*log2(A)/A',
          beta=beta,small_N=[5,7,9,11],fit_residuals=[y-beta*x for x,y in zip(xs,ys)],
          extrapolated_N83=pred,exact_synthetic_N83=actual,relative_error=(pred-actual)/actual,
          warning='Local return-bit fit, not full-partition MI or a recovery law. ExactN83 is a theoretical synthetic-prior check, not held-out Eye validation.'),
        checkpoint=clock('exact_transposition_walk_checkpoint')))
    print({n:(v['binary_root_return_information']['I'],v['gap']) for n,v in cells.items()})

if __name__=='__main__':main()
