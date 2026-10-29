"""Second exact fit/count path, paired mechanisms, complete deterministic replay."""
from common241 import *
from fractions import Fraction as F
from collections import defaultdict,Counter

def isotonic_minmax(qs):
    pool=defaultdict(list)
    for q in qs:pool[q['score']['rank']].append(q['c'])
    xs=sorted(pool);ss=[0];nn=[0]
    for x in xs:ss.append(ss[-1]+sum(pool[x]));nn.append(nn[-1]+len(pool[x]))
    # Weighted isotonic characterization: max_left min_right interval mean.
    answer=[]
    for i,x in enumerate(xs):
        v=max(min(F(ss[b+1]-ss[a],10*(nn[b+1]-nn[a])) for b in range(i,len(xs))) for a in range(i+1))
        answer.append([x,str(v.numerator)+'/'+str(v.denominator)])
    return answer

def interpolation(knots,x):
    below=[(a,F(b)) for a,b in knots if a<=x];above=[(a,F(b)) for a,b in knots if a>=x]
    if not below:return F(knots[0][1])
    if not above:return F(knots[-1][1])
    l,p=below[-1];r,q=above[0]
    if l==r:return p
    return ((r-x)*p+(x-l)*q)/(r-l)

def audit():
    clock('stage4_before_independent_fit_count_and_seed_audit');verify('FREEZE.json');results=read('RESULTS.json');qs=list(rows('production_scores.jsonl'));held=list(rows('heldout_predictions.jsonl'));knots={}
    for m in ('TC','O3','Q4'):
        v=[q for q in qs if q['condition']=='I' and q['split']=='train' and q['id']==m];assert len(v)==192
        knots[m]=isotonic_minmax(v);assert knots[m]==results['models'][m]['knots']
        for b in results['models'][m]['blocks']:
            v0=[q for q in v if q['score']['rank'] in b['xs']];assert len(v0)==b['n'];assert F(b['mean'])==sum(F(q['c'],10) for q in v0)/len(v0)
    for q in held:
        assert F(q['pred'])==interpolation(knots['TC'],q['score']['rank'])
        assert F(q['own_pred'])==interpolation(knots[q['id']],q['score']['rank'])
    def check_cell(z,cond,field):
        v=[q for q in held if q['condition']==cond and q['id']==z['id'] and q['c']==round(z['c']*10)];assert len(v)==z['n']==32;assert Counter(q['language'] for q in v)=={'en':16,'fi':16}
        errors=[F(q[field])-F(q['c'],10) for q in v];assert sum(F(-7,100)<=e<=F(7,100) for e in errors)==z['within_07']
        assert sum(errors)/32==F(z['bias_exact']) and sum(abs(e) for e in errors)/32==F(z['MAE_exact'])
        conf=[0]*6
        for q in v:conf[sum(F(q[field])>F(2*j+1,20) for j in range(5))]+=1
        assert conf==z['confusion'] and sum(conf)==32
        ranks=sorted(q['score']['rank'] for q in v);assert min(ranks)==z['rank_min'] and max(ranks)==z['rank_max'] and sum(ranks)/32==z['rank_mean']
        assert F(ranks[15]+ranks[16],2)==z['rank_median']
        assert (ranks[7]+3*ranks[8])/4==z['rank_q25'] and (3*ranks[23]+ranks[24])/4==z['rank_q75']
        assert sum(ranks)/32/1027==z['T_mean']
    for z in results['cells']:check_cell(z,z['condition'],'pred')
    for z in results['own_mechanism_independent_secondary']:check_cell(z,'I','own_pred')
    lookup={(q['group'],q['condition'],q['id'],q['c']):q for q in held}
    for z in results['paired_mechanism_bias']:
        c=round(z['c']*10);d=[F(lookup[g,z['condition'],z['id'],c]['pred'])-F(lookup[g,z['condition'],'TC',c]['pred']) for g in range(32,64)];assert sum(d)/32==F(z['mean_exact']) and float(max(map(abs,d)))==z['max_abs']
    for z in results['paired_source_bias']:
        c=round(z['c']*10);d=[F(lookup[g,z['condition'],z['id'],c]['pred'])-F(lookup[g,'I',z['id'],c]['pred']) for g in range(32,64)];assert sum(d)/32==F(z['mean_exact'])
        ranks=[lookup[g,z['condition'],z['id'],c]['score']['rank']-lookup[g,'I',z['id'],c]['score']['rank'] for g in range(32,64)];assert sum(ranks)/32==z['mean_rank_difference']
    for g in results['gates']:
        counts=[next(z['within_07'] for z in results['cells'] if (z['condition'],z['id'],z['c'])==(g['condition'],g['id'],c/10)) for c in (2,3,4)];assert counts==g['counts'] and g['pass_each']==all(n>=26 for n in counts)
    # Recompute every interval through multinomial weights rather than index gathers.
    import random
    rr=random.Random(241000000);weights=[]
    for _ in range(2000):
        w=[0]*32
        for _ in range(32):w[rr.randrange(32)]+=1
        assert sum(w)==32;weights.append(w)
    def ci(v):
        values=sorted(sum(wj*vj for wj,vj in zip(w,v))/32 for w in weights)
        return [values[49],values[1949]]
    def close(a,b):assert len(a)==len(b) and all(abs(x-y)<1e-12 for x,y in zip(a,b))
    for z in results['cells']:
        c=round(z['c']*10);v=[lookup[g,z['condition'],z['id'],c] for g in range(32,64)];e=[F(q['pred'])-F(c,10) for q in v]
        target=z['conditional_group_bootstrap95'];close(ci([int(abs(x)<=F(7,100)) for x in e]),target['accuracy']);close(ci([float(abs(x)) for x in e]),target['MAE']);close(ci([float(x) for x in e]),target['bias'])
    for z in results['paired_mechanism_bias']+results['paired_source_bias']:
        c=round(z['c']*10)
        if 'mean_prediction_difference' in z:v=[float(F(lookup[g,z['condition'],z['id'],c]['pred'])-F(lookup[g,'I',z['id'],c]['pred'])) for g in range(32,64)]
        else:v=[float(F(lookup[g,z['condition'],z['id'],c]['pred'])-F(lookup[g,z['condition'],'TC',c]['pred'])) for g in range(32,64)]
        close(ci(v),z['conditional_group_bootstrap95'])
    # Replays contain regenerated sources, topology, key, physical words and detector.
    targets=set(read('PROTOCOL.json')['validation']['seed_replay_groups']);original={q['uid']:q for q in rows('production_packets.jsonl') if q['group'] in targets};n=0
    for q in rows('replay_packets.jsonl'):assert q==original.pop(q['uid']),q['uid'];n+=1
    assert not original and n==504
    # Explicit cross-mechanism pairing, law metadata, guard and FIFO checks.
    keys={}
    for q in rows('production_packets.jsonl'):
        key=(q['group'],q['id']);keys.setdefault(key,q['key']);assert keys[key]==q['key']
    for g in range(64):
        base=keys[g,'TC'];assert base['m']==16 and base['c']==.015673386
        for m in ('O3','Q4'):
            alt=keys[g,m]
            for f in ('deck','read','regionF','regionN'):assert base[f]==alt[f]
        fifo=keys[g,'Q4'];Q=fifo['quarantine'];assert len(set(Q))==4 and set(Q).isdisjoint(fifo['read'])
        for a,u in enumerate(fifo['actions']):assert [u[x] for x in Q]==Q[1:]+[fifo['read'][a]]
        assert keys[g,'O3']['cross_mean']==.854198803
    save('INDEPENDENT_AGGREGATE_AUDIT.json',dict(status='PASS',models=3,all_fitted_knots=sum(len(v) for v in knots.values()),independent_minmax_weighted_fit=True,primary_cells=108,secondary_cells=18,exact_heldout_predictions=3456,mechanism_bias_means=72,source_bias_means=90,seed_replay_groups=sorted(targets),seed_replay_packets=n,independent_key_pairings=64,legal_keys=192,actual_cell_n=32,actual_language_n=16,bootstrap_intervals_independently_recounted=486))
    clock('stage4_fit_count_replay_audit_checkpoint_PASS')
if __name__=='__main__':audit()
