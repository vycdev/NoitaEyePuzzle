"""Synthetic N83 support/source ceilings; never imports an Eye input."""
import json
import math
from common import ROOT,clock,save
from source_bounds import old,openings

def key_count(n,a,m):
    domain=old.transposition_domain(n,m)
    fixed=old.transposition_domain(n-1,m)
    assert (domain-fixed)%(n-1)==0
    off=(domain-fixed)//(n-1)
    # Conjugation-invariant exact-m support. A specified fixed point leaves
    # D(n-1,m) permutations; every off-diagonal image has equal support.
    din=(n-a)*off;dout=domain-a*off
    count=math.factorial(n)*sum(math.comb(a,k)*math.comb(n-a,k)*din**(a-k)*dout**k
                              for k in range(min(a,n-a)+1))
    return count,domain,din,dout

def main():
    clock('synthetic_large_N_bound_before')
    small=json.loads((ROOT/'SCALING.json').read_text());checks={}
    for n in (5,7,9,11):
        p=old.params(n);count,d,din,dout=key_count(n,p['a'],p['m'])
        assert count==small['key_penalties'][str(n)]['count']
        checks[n]=dict(support=count,domain=d,D_in=din,D_out=dout)
    p=old.params(83);a=p['a'];lens=p['lengths'];opens=openings(p)
    count,domain,din,dout=key_count(83,a,p['m']);bits=math.log2(count)
    noise=-(.88*math.log2(.88)+.12*math.log2(.12/(a-1)))
    base=max(lens)*math.log2(a)
    fork=sum(math.log2(math.perm(a,len(ch))) for t,g,ch in p['forks'])
    edits=sum(lens[i]-opens[i]-1 for i in range(9))*noise
    geometries=[]
    for m in range(p['motif_min'],p['motif_max']+1):
        starts=[lens[i]-m-off-opens[i] for i,off in zip((1,2),p['motif_offsets'])]
        assert min(starts)>0
        geometries.append(sum(math.log2(z) for z in starts)+m*math.log2(a))
    motif=math.log2(len(geometries))+sum(geometries)/len(geometries)
    # First BE's3-symbol span erases the right fork at5; left is forced.
    # All other BE spans stop before their next nested fork, hence survive.
    be_choices=sum(math.log2(len(ch)) for t,g,ch in p['forks'])-1
    be_tokens=len(p['forks'])*p['block_length']*math.log2(a)
    latent=base+fork+edits+motif+be_choices+be_tokens
    fit=small['key_penalty_fit_to_N_log2_N'];naive=fit['intercept']+fit['slope']*83*math.log2(83)
    local=json.loads((ROOT/'WALK_MARGINALS.json').read_text())['cells']['83']['binary_root_return_information']['I']
    save('SYNTHETIC_N83_BOUNDS.json',dict(N=83,A=a,F=p['f'],m=p['m'],total=sum(lens),
        complete_key_support_ceiling=count,key_support_bits=bits,
        exact_m_action_domain=domain,D_in=din,D_out=dout,
        small_N_support_formula_checks=checks,source_latent_entropy_upper_bits=latent+1e-8,
        latent_terms=dict(base=base,forks=fork,edits=edits,motif=motif,BE_choices=be_choices,BE_tokens=be_tokens),
        synthetic_full_MI_Q_bits=[0.,latent+1e-8],synthetic_full_MI_M_bits=[max(0.,local-1e-8),latent+1e-8],
        small_N_penalty_fit_extrapolated_bits=naive,exact_support_ceiling_divided_by_fit=bits/naive,
        posterior98_attainability='UNKNOWN; support ceiling exceeds even latent source entropy upper bound, so this lower-information argument is trivial at83.',
        scope='Analytic synthetic TC source/key model only; inherited generator metadata, no ciphertext, fit or Eye information claim. Source upper bound counts latent entropy and does not assume a free27! plaintext orbit.',
        checkpoint=clock('synthetic_large_N_bound_checkpoint')))
    print(dict(key_bits=bits,source_entropy_upper=latent,fit_extrapolation=naive,mask_lower=local))

if __name__=='__main__':main()
