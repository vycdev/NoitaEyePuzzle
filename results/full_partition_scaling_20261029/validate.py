"""Independent integer column enumeration and explicit geometry averaging."""
import collections
import decimal
import itertools
import math
from common import ROOT, clock, save
from source_bounds import parameters,source_entropy,noisy_column

def column_integer(a,k):
    den=a*(25*(a-1))**k
    frequency=collections.Counter()
    for word in itertools.product(range(a),repeat=k):
        counts=[word.count(v) for v in range(a)]
        numerator=sum((22*(a-1))**v*3**(k-v) for v in counts)
        frequency[numerator]+=1
    assert sum(p*mult for p,mult in frequency.items())==den
    with decimal.localcontext() as ctx:
        ctx.prec=80;D=decimal.Decimal;log2=D(2).ln();h=D(0)
        for num,mult in frequency.items():
            p=D(num)/D(den);h-=D(mult)*p*p.ln()/log2
        return float(h)

def explicit_geometry(p,h):
    a=p['a'];lens=p['lengths'];hk=h['H_noisy_columns'];nh=h['per_cell_noise_entropy']
    pre=math.log2(a)+math.log2(math.perm(a,2))+math.log2(math.perm(a,3))
    pre+=math.log2(math.perm(a,2))+math.log2(a)+nh
    pre+=math.log2(math.perm(a,3))+math.log2(a)+2*nh
    pre+=math.log2(math.perm(a,3))+hk[5]
    terms=[]
    for m in range(p['motif_min'],p['motif_max']+1):
        starts=[range(6,lens[i]-m-off+1) for i,off in zip((1,2),p['motif_offsets'])]
        total=0.;count=0
        for s1,s2 in itertools.product(*starts):
            for be in (0,1,2):
                overwritten=set()
                for body,start,off in zip((1,2),(s1,s2),p['motif_offsets']):
                    for shift in (0,off):
                        for t in range(start+shift,start+shift+m):overwritten.add((body,t))
                overwritten.add((be,6))
                tail=math.fsum(hk[sum(t<lens[i] and (i,t) not in overwritten for i in range(9))]
                               for t in range(6,max(lens)))
                total+=pre+tail+(m+5)*math.log2(a);count+=1
        terms.append(total/count)
    return sum(terms)/len(terms)

def main():
    clock('independent_source_entropy_before');out={};maxerr=0.
    for a in (3,4):
        for k in range(10):
            direct=column_integer(a,k);primary=noisy_column(a,k)
            err=abs(direct-primary);maxerr=max(maxerr,err)
            assert err<2e-12
            out[f'A{a}_k{k}']=dict(independent=direct,primary=primary,error=err)
    geometry={}
    for n,scale in itertools.product((5,7,9,11),(1,2,4)):
        p=parameters(n,scale);h=source_entropy(p)
        direct=explicit_geometry(p,h);err=abs(direct-h['H_conditional_text'])
        assert err<1e-8,(n,scale,direct,h['H_conditional_text'])
        geometry[f'N{n}_scale{scale}']=dict(explicit=direct,primary=h['H_conditional_text'],error=err)
    save('SOURCE_ENTROPY_VALIDATION.json',dict(status='PASS',column_checks=out,
        column_max_error=maxerr,explicit_geometry=geometry,
        numeric_outward_padding_bits=1e-8,
        clock=clock('independent_source_entropy_checkpoint')))
    print('PASS:20 integer/80-digit column checks and12 explicit geometry averages')

if __name__=='__main__':main()
