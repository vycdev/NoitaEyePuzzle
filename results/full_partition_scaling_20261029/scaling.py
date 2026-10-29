"""Post-pilot analytic support tightening and explicitly limited scaling fits.

This supplement changes no generator, main samples, frozen confidence rule or
primary interval. It tightens the legal-key support count using no-double.
"""
import itertools
import json
import math
from common import ROOT, clock, save
from source_bounds import parameters,source_entropy

def linear_fit(xs,ys):
    xbar=sum(xs)/len(xs);ybar=sum(ys)/len(ys)
    slope=sum((x-xbar)*(y-ybar) for x,y in zip(xs,ys))/sum((x-xbar)**2 for x in xs)
    intercept=ybar-slope*xbar
    residual=sum((y-intercept-slope*x)**2 for x,y in zip(xs,ys))
    total=sum((y-ybar)**2 for y in ys)
    return dict(slope=slope,intercept=intercept,R_squared=1-residual/total if total else 1.,
                residuals=[y-intercept-slope*x for x,y in zip(xs,ys)])

def prefix_partition_counts(n):
    # First3 distinct. Left final!=1; three right finals distinct and!=2.
    # Restricted-growth strings directly enumerate each partition once.
    out=[]
    def visit(q):
        if len(q)==7:out.append(tuple(q));return
        i=len(q)
        for x in range(min(max(q)+2,n)):
            if i==3 and x==1:continue
            if i>=4 and (x==2 or x in q[4:]):continue
            visit(q+[x])
    visit([0,1,2]);return len(out)

def main():
    clock('stage4_scaling_before')
    main=json.loads((ROOT/'MAIN.json').read_text())
    forecast=json.loads((ROOT/'ENUMERATION_FORECAST.json').read_text())['cells']
    refined=[];penalties={};rates={}
    for n in (5,7,9,11):
        p=parameters(n,1);a=p['a']
        key_count=math.comb(n,a)*forecast[str(n)]['S_action_tuples_fixed_readers']
        bits=math.log2(key_count);penalties[n]=dict(count=key_count,bits=bits)
        cells=[c for c in main['cells'] if c['N']==n]
        xs=[];ys=[]
        for c in cells:
            h=c['source_entropy'];low=max(0.,h['H_P_lower']-bits)
            prefix_floor=0.
            if n in (5,7):
                prefix=json.loads((ROOT/f'TC_PREFIX_N{n}.json').read_text())
                prefix_floor=max(0.,prefix['observations']['M']['metrics']['I']-1e-8)
            if (ROOT/'MASK_PREFIX_EXACT.json').exists():
                exact_mask=json.loads((ROOT/'MASK_PREFIX_EXACT.json').read_text())
                prefix_floor=max(prefix_floor,exact_mask['cells'][str(n)]['metrics']['I']-1e-8)
            # Outward padding covers all observed numerical differences, and
            # tables additionally round outwards at6 decimals. Exact formulas
            # and rational column probabilities are authoritative.
            row=dict(N=n,scale=c['scale'],L=c['total_characters'],
                H_P_bits=[h['H_P_lower']-1e-8,h['H_P_upper']+1e-8],
                I_full_bits=[max(0.,low-1e-8),h['H_P_upper']+1e-8],
                I_mask_bits=[prefix_floor,min(h['H_P_upper'],c['support_caps']['M']['log2'])+1e-8],
                Bayes_full_class_success=[1/key_count,1.],Bayes_full_lower_exact=f'1/{key_count}',
                Bayes_mask_class_success=[2**(-c['support_caps']['P']['log2']),1.],
                Bayes_mask_log2_lower=-c['support_caps']['P']['log2'],
                Bayes_full_98ball_success=[1/key_count,1.],
                posterior_98_ball_attainability='UNKNOWN',
                source_conditional_entropy=h['H_conditional_text'],key_fiber_bits=bits)
            refined.append(row);xs.append(c['total_characters']);ys.append(sum(row['H_P_bits'])/2)
        hk=cells[0]['source_entropy']['H_noisy_columns'];base=p['lengths']
        coefficient=sum(hk[sum(t<x for x in base)] for t in range(max(base)))
        rates[n]=dict(heuristic_source_midpoint_fit=linear_fit(xs,ys),
            exact_fixed_N_asymptotic_bits_per_character=coefficient/sum(base),
            exact_leading_bits_per_length_scale=coefficient,
            note='Fit is to source-entropy interval midpoints, not measured mutual information. Key penalty only brackets the unknown conditional plaintext entropy.')
    penaltyfit=linear_fit([n*math.log2(n) for n in penalties],[penalties[n]['bits'] for n in penalties])
    # Hypothetical N11 prior with lengths proportional to its frozen reduced
    # generator vector and sum1027 from the task. No new Eye framing/content.
    p=parameters(11,1);ratio=1027/sum(p['lengths'])
    lengths=[round(x*ratio) for x in p['lengths']]
    lengths[-1]+=1027-sum(lengths);p['lengths']=lengths
    h=source_entropy(p);bits=penalties[11]['bits']
    extrap=dict(N=11,total=1027,lengths=lengths,source_entropy=h,
        reduced_model_I_full_bits=[h['H_P_lower']-bits-1e-8,h['H_P_upper']+1e-8],
        gate_verdict='UNKNOWN: neither these bits nor the fitted law establish98% posterior concentration or3/4 recovery.',
        scope='Hypothetical extended N11 anonymous prior only. No N83 or actual Eye information result. N83 changes alphabet, transposition count, block length and fork geometry; this implementation does not silently extrapolate those changes.')
    short={}
    for n in (5,7,9,11):
        a=parameters(n,1)['a'];support=a*a*math.perm(a,2)*math.perm(a,3)//math.factorial(a)
        qcount=prefix_partition_counts(n)
        short[n]=dict(prefix2=dict(chars=18,I_full=0.,I_mask=0.,
            class_probabilities=[1/a,1/a,(a-2)/a],Bayes=max(1/a,(a-2)/a),
            maximum_posterior=max(1/a,(a-2)/a),posterior98='UNATTAINABLE'),
            prefix3=dict(chars=27,source_classes=support,source_entropy=math.log2(support),
                Q_partition_capacity=qcount,MI_full_upper=math.log2(qcount),
                Bayes_full_upper=min(1.,qcount/support)))
    assert short[5]['prefix3']['Q_partition_capacity']==48
    assert all(short[n]['prefix3']['Q_partition_capacity']==60 for n in (7,9,11))
    save('SCALING.json',dict(refined_cells=refined,key_penalties=penalties,
        source_rates=rates,key_penalty_fit_to_N_log2_N=penaltyfit,
        fitted_information_law='I_full is in [max(0,H_source_lower-B_N),H_source_upper]. Heuristic budget ansatz I_full~max(0,H_source(N,L)-kappa_N),0<=kappa_N<=B_N; H_source(N,L)=h_N*L+O(logL). The unknown conditional entropy need not decay. For fixedN, rigorously I_full/L -> h_N as lengths grow proportionally; this does not imply exact or98% recovery.',
        extrapolation_1027=extrap,short_prefix_capacity=short,
        attainability98='No full-length tested cell certifies attainment or nonattainment. Exact N5(extension)/N7 prefix3 and allN prefix2 exclude98% posterior balls at those short projections.',
        checkpoint=clock('stage4_scaling_checkpoint')))
    print(json.dumps(dict(refined_cells=refined,key_penalty_fit=penaltyfit,rates=rates,
        extrapolation=extrap['reduced_model_I_full_bits'])))

if __name__=='__main__':main()
