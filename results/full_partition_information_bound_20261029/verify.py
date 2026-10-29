"""Independent physical-deck enumerator and exhaustive small controls for step181."""
import collections
import hashlib
import itertools
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

from census import ROOT, clock, save


def restricted(seq):
    seen=[]; result=[]
    for value in seq:
        if value not in seen: seen.append(value)
        result.append(seen.index(value))
    return tuple(result)


def independent_sources():
    bodies=list(itertools.product((0,1),repeat=4))
    return [x+y for x in bodies for y in bodies if x[0]==y[0] and x[1]!=y[1]]


def independent_keys(n):
    permutations=list(itertools.permutations(range(n)))
    swaps=[t for t in permutations if sum(i!=t[i] for i in range(n))==2]
    result=[]
    for s in permutations:
        at=0; visited=set()
        while at not in visited:
            visited.add(at); at=s[at]
        if len(visited)!=n: continue
        for t0 in swaps:
            for t1 in swaps:
                us=(tuple(s[t0[i]] for i in range(n)),tuple(s[t1[i]] for i in range(n)))
                for r0 in range(n):
                    for r1 in range(n):
                        if r0==r1:continue
                        rs=(r0,r1)
                        if any(us[a][rs[b]]==rs[a] for a in (0,1) for b in (0,1)):continue
                        result.append(((s,rs,t0,t1),(rs,*us)))
    return result


def encrypt(e,text,deck=None):
    rs,*us=e; n=len(us[0]); out=[]
    initial=list(range(n)) if deck is None else list(deck)
    for body in (text[0:4],text[4:8]):
        cards=initial.copy()
        for a in body:
            out.append(cards[rs[a]])
            cards=[cards[us[a][p]] for p in range(n)]
    return tuple(out)


def backward(e,text):
    rs,*us=e; out=[]
    for start in (0,4):
        for t in range(4):
            v=rs[text[start+t]]
            for previous in range(t-1,-1,-1): v=us[text[start+previous]][v]
            out.append(v)
    return tuple(out)


def raw_table(n,explicit=False):
    ks=independent_keys(n); src=independent_sources()
    es=sorted({e for k,e in ks}); ids={e:i for i,e in enumerate(es)}
    ps=sorted({restricted(t) for t in src}); pids={p:i for i,p in enumerate(ps)}
    cube=collections.Counter(); paths=collections.Counter(); named=collections.Counter()
    decks=list(itertools.permutations(range(n))) if explicit else []
    for text in src:
        pid=pids[restricted(text)]
        for k,e in ks:
            sites=encrypt(e,text)
            assert sites==backward(e,text)
            q=restricted(sites); cube[ids[e],pid,q]+=1; paths[sites]+=1
            for deck in decks:
                named[tuple(deck[s] for s in sites)]+=1
    return ks,src,es,ps,cube,paths,named


def pilot():
    import census
    clock('pilot_before')
    t0=time.monotonic()
    primary=census.make(4)
    ks,es,mult,src,ps,cube,reps=primary
    second=raw_table(4,explicit=True)
    sk,ss,se,sp,sc,paths,named=second
    assert set(ks)==set(sk) and sorted(src)==sorted(ss) and es==se and ps==sp and cube==sc
    assert mult==collections.Counter(e for k,e in sk)
    # Derive named-output integer frequencies analytically from partition counts.
    partition_counts=collections.Counter()
    for (eid,pid,q),c in cube.items():partition_counts[q]+=c
    analytic=collections.Counter()
    for q,c in partition_counts.items():
        r=max(q)+1
        for labels in itertools.permutations(range(4),r):
            analytic[tuple(labels[i] for i in q)]+=c*math.factorial(4-r)
    assert analytic==named
    assert sum(named.values())==len(ks)*64*math.factorial(4)
    # Every distinct generated site path: all D0 explicitly, exact orbit law.
    checked=0; label_invariance_checks=0
    for sites in paths:
        conditional=collections.Counter(tuple(d[s] for s in sites) for d in itertools.permutations(range(4)))
        q=restricted(sites); r=len(set(sites))
        assert len(conditional)==math.factorial(4)//math.factorial(4-r)
        assert set(conditional.values())=={math.factorial(4-r)}
        assert Fraction(next(iter(conditional.values())),24)==Fraction(1,math.perm(4,r))
        assert sum(conditional.values())==24
        for c in conditional:
            assert restricted(c)==q
            for perm in itertools.permutations(range(4)):
                assert restricted(tuple(perm[v] for v in c))==q
                label_invariance_checks+=1
        checked+=1
    # Capability on a constructed finite path domain: exactly one bit is lost.
    x=(0,1,0,1,0,2,3,2); y=(0,1,2,1,0,2,3,2)
    assert census.obs(x)==census.obs(y) and restricted(x)!=restricted(y)
    assert all(v[i]!=v[i+1] for v in (x,y) for i in (0,1,2,4,5,6))
    binary_named=[collections.Counter(tuple(d[s] for s in v) for d in itertools.permutations(range(4))) for v in (x,y)]
    assert not (set(binary_named[0]) & set(binary_named[1]))
    # A nonuniform independent D0 makes named output informative inside one orbit.
    # Two coordinate-permuted hypotheses have identical Q; D0=id assigns disjoint C.
    z=tuple((v+1)%4 for v in x)
    assert restricted(x)==restricted(z) and x!=z
    nonuniform={'D0_prior':{'identity':'1/1'},'hypotheses':[x,z],
        'same_partition':restricted(x),'named_output_x_given_hypotheses':['1/1','0/1'],
        'MI_named_bits':1,'MI_partition_bits':0,
        'reason':'Independent but nonuniform D0; likelihoods differ within a ciphertext label orbit.'}
    # Legal fixture witness: same return mask, distinct full Q.
    groups=collections.defaultdict(list)
    for q in sorted(partition_counts):groups[census.obs(q)[0]].append(q)
    group=next((m,qs) for m,qs in sorted(groups.items()) if len(qs)>1)
    legal=[]
    for q in group[1][:2]:
        (qq,pid)=next((qq,pid) for qq,pid in reps if qq==q)
        e,text,sites=reps[q,pid]
        k=next(k for k,ee in ks if ee==e)
        legal.append({'key':k,'effective':e,'plaintext':text,'D0':list(range(4)),
                      'ciphertext':sites,'Q':q,'M':group[0]})
    invalid=(0,)*8
    wrong_opening=(0,1,0,1,1,0,1,0)
    assert restricted(invalid) not in partition_counts and restricted(wrong_opening) not in partition_counts
    # Compute empirical tiny MI by the primary analysis, independently checked counts.
    tiny=census.analyze(es,mult,ps,cube)
    save('generated/AUXILIARY_N4.json',{'keys':[k for k,e in ks],'paths':[[p,c] for p,c in sorted(paths.items())],
                                      'named_counts':[[p,c] for p,c in sorted(named.items())]})
    save('AUXILIARY.json',{'N':4,'factorized_keys':len(ks),'sources':len(src),'effective_encoders':len(es),
        'source_probability':'1/64','joint_denominator':len(ks)*64,'explicit_D0_denominator':len(ks)*64*24,
        'source_class_masses':{'classes':len(ps),'members_each':2,'probability_each':'1/32'},
        'exact_primary_secondary_joint_match':True,'named_frequency_cells':len(named),
        'all_named_mass':sum(named.values()),'distinct_site_paths_verified':checked,
        'global_label_invariance_checks':label_invariance_checks,
        'all_conditional_likelihoods_match':True,'normalization_exact':True,
        'zero_support_controls':[invalid,wrong_opening],
        'constructed_capability':{'paths':[x,y],'Q':[restricted(x),restricted(y)],'M':census.obs(x)[0],
            'MI_full_bits':1,'MI_mask_bits':0,'best_full_success':'1/1','best_mask_success':'1/2',
            'lost_cross_clock_pair':[2,0],'pair_equalities':[True,False]},
        'nonuniform_D0':nonuniform,'legal_same_mask_different_partition_witness':legal,
        'tiny_information':tiny['extra_target_information_bits'],
        'elapsed_seconds':time.monotonic()-t0,'status':'PASS'})
    # Timing only: fixed first128 legal main keys, no main aggregate retained.
    clock('timing_before')
    t1=time.monotonic(); subset=list(itertools.islice(census.keys(5),128)); calls=0
    for k,e in subset:
        for text in census.sources():
            census.canon(census.path(e,text));calls+=1
    first_seconds=time.monotonic()-t1
    t2=time.monotonic()
    for text in independent_sources():
        for k,e in subset:
            restricted(encrypt(e,text));calls+=1
    second_seconds=time.monotonic()-t2
    # Unconditioned tuple support is a conservative work upper bound, no main count.
    upper=math.factorial(4)*math.perm(5,2)*math.comb(5,2)**2
    forecast=10*(first_seconds+second_seconds)*upper/128+120
    remaining=clock('pilot_checkpoint')['remaining_seconds']-1200
    assert forecast<remaining, (forecast,remaining)
    save('CAPABILITY.json',{'status':'PASS','subset_keys':128,'source_tuples':64,
        'each_implementation_calls':8192,'primary_seconds':first_seconds,'secondary_seconds':second_seconds,
        'unconditioned_key_upper_bound':upper,'forecast_multiplier':10,'setup_allowance_seconds':120,
        'forecast_enumeration_and_validation_seconds':forecast,'research_seconds_remaining':remaining,
        'auxiliary_checks':'PASS; exact joint and explicit D0 frequencies agree',
        'constructed_information_difference_bits':1,'forecast_fits':True})
    save('PILOT_CHECKPOINT.json',clock('pilot_complete'))
    print(json.dumps({'status':'PASS','N4_keys':len(ks),'N4_paths':checked,
                      'pilot_seconds':time.monotonic()-t0,'forecast_seconds':forecast}))


def verify_main():
    clock('independent_main_before'); t0=time.monotonic()
    ks,src,es,ps,cube,paths,named=raw_table(5)
    model=json.loads((ROOT/'generated/MODEL.json').read_text())
    assert [[list(x) for x in e] for e in es]==model['effective_encoders']
    assert [list(p) for p in ps]==model['plaintext_classes']
    mult=collections.Counter(e for k,e in ks)
    assert [mult[e] for e in es]==model['encoder_multiplicities']
    primary=collections.Counter()
    for line in (ROOT/'generated/JOINT.jsonl').read_text().splitlines():
        eid,pid,q,c=json.loads(line); primary[eid,pid,tuple(q)]=c
    assert primary==cube
    total=len(ks)*len(src); assert sum(cube.values())==total
    primary_summary=json.loads((ROOT/'SUMMARY.json').read_text())
    # Independently form all nested marginal and plaintext posterior counts.
    marginal={k:collections.Counter() for k in ('Q','M','R','Z')}
    posterior={k:collections.Counter() for k in marginal}
    action_posterior={k:collections.Counter() for k in marginal}
    acts=sorted({e[1:] for e in es}); aids={a:i for i,a in enumerate(acts)}
    for (eid,pid,q),c in cube.items():
        opening=0
        while opening<4 and q[opening]==q[opening+4]:opening+=1
        returns=[int(q[t]==q[t+4]) for t in range(opening+1,4)]
        vals={'Q':q,'M':(opening,*returns),'R':(opening,sum(returns)),'Z':(0,)}
        for mode,o in vals.items():
            marginal[mode][o]+=c; posterior[mode][o,pid]+=c
            action_posterior[mode][o,aids[es[eid][1:]]]+=c
    for mode in marginal:
        expected={tuple(row['observation']):row for row in primary_summary['observations'][mode]['cells']}
        assert set(expected)==set(marginal[mode])
        for o,mass in marginal[mode].items():
            row=expected[o]
            assert mass==row['mass_numerator']
            assert {str(p):v for (oo,p),v in posterior[mode].items() if oo==o}==row['plaintext_numerators']
    # Legal physical certificates, never trust exported action arrays or site paths.
    witnesses=json.loads((ROOT/'WITNESSES.json').read_text()); verified=[]
    def verify(w):
        s=tuple(w['S']);rs=tuple(w['readers']);ts=[tuple(t) for t in w['transpositions']]
        at=0;visited=set()
        while at not in visited:visited.add(at);at=s[at]
        assert len(visited)==5 and len(set(rs))==2
        assert all(sorted(t)==list(range(5)) and sum(t[i]!=i for i in range(5))==2 for t in ts)
        us=tuple(tuple(s[t[i]] for i in range(5)) for t in ts)
        assert [list(u) for u in us]==w['actions']
        assert all(us[a][rs[b]]!=rs[a] for a in (0,1) for b in (0,1))
        assert sorted(w['D0'])==list(range(5))
        assert encrypt((rs,*us),tuple(w['plaintext']),w['D0'])==tuple(w['ciphertext'])
        assert restricted(w['plaintext'])==tuple(w['plaintext_class'])
        assert tuple(w['plaintext']) in src
        return True
    for w in witnesses['full_collision']['members']:verified.append(verify(w))
    assert witnesses['full_collision']['members'][0]['ciphertext']==witnesses['full_collision']['members'][1]['ciphertext']
    assert witnesses['full_collision']['members'][0]['plaintext_class']!=witnesses['full_collision']['members'][1]['plaintext_class']
    for w in witnesses.get('full_improvement',{}).get('representatives',[]):verified.append(verify(w))
    invalid=(0,)*8
    assert invalid not in marginal['Q']
    assert marginal['Z']=={(0,):total}
    # Record exact selected posterior cells and independent table hash.
    with (ROOT/'generated/JOINT_SECOND.jsonl').open('w') as f:
        for (eid,pid,q),c in sorted(cube.items()):f.write(json.dumps([eid,pid,q,c],separators=(',',':'))+'\n')
    hashes={name:hashlib.sha256((ROOT/'generated'/name).read_bytes()).hexdigest() for name in ('JOINT.jsonl','JOINT_SECOND.jsonl')}
    assert len(set(hashes.values()))==1
    save('VALIDATION.json',{'status':'PASS','factorized_keys':len(ks),'sources':len(src),
        'source_mass_numerator':len(src),'source_mass_denominator':64,
        'joint_mass_numerator':sum(cube.values()),'joint_mass_denominator':total,
        'joint_cells_exactly_equal':len(cube),'all_plaintext_posterior_cells_exact':True,
        'all_effective_encoder_cells_exact':True,'effective_multiplicities_exact':True,
        'all_action_cells_exact_by_identical_E_cube':True,
        'explicit_witness_reencryptions':len(verified),'zero_support_mass':0,'constant_feature_mass':total,
        'joint_hashes':hashes,'selected_posterior_cells':{mode:primary_summary['observations'][mode]['cells'][:2] for mode in marginal},
        'elapsed_seconds':time.monotonic()-t0})
    save('VALIDATION_CHECKPOINT.json',clock('independent_main_checkpoint'))
    print(json.dumps({'status':'PASS','keys':len(ks),'joint_mass':total,'joint_cells':len(cube),
                      'elapsed_seconds':time.monotonic()-t0}))


if __name__=='__main__':
    {'pilot':pilot,'main':verify_main}[sys.argv[1]]()
